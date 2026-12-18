"""Проверка PostgreSQL. Временная схема и миграции изолированы от public."""
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
import asyncio
import os
import shutil
import sys

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path[:0] = [str(root / "src"), str(root / "tests")]
from taskich.database import connection as db
from sqlalchemy import create_engine
admin = db.engine
from check_api import check

if admin.dialect.name != "postgresql":
    raise RuntimeError("Проверка требует PostgreSQL")
schema = "taskich_test_" + uuid4().hex
with admin.begin() as conn:
    conn.exec_driver_sql(f"CREATE SCHEMA {schema}")
engine = create_engine(admin.url, connect_args={"options": f"-csearch_path={schema}"})
db.engine = engine
db.SessionFactory.configure(bind=engine)
try:
    with engine.connect() as conn:
        assert conn.exec_driver_sql("SELECT current_schema()").scalar_one() == schema
    # Отдельный каталог для воспроизведения команд из методички.
    with TemporaryDirectory() as folder:
        os.chdir(folder)
        temp = Config(str(Path(folder) / "alembic.ini"))
        command.init(temp, "migrations")
        shutil.copyfile(root / "migrations/env.py", "migrations/env.py")
        temp = Config(str(Path(folder) / "alembic.ini"))
        command.revision(temp, message="Taskich from empty schema", autogenerate=True)
        command.upgrade(temp, "head")
        command.check(temp)
        command.downgrade(temp, "base")
        os.chdir(root)
    config = Config("alembic.ini")
    command.upgrade(config, "head")
    command.check(config)
    assert len(inspect(engine).get_table_names(schema=schema)) == 7
    asyncio.run(check())
    command.downgrade(config, "base")
    assert inspect(engine).get_table_names(schema=schema) == ["alembic_version"]
    print("PostgreSQL and Alembic OK")
finally:
    os.chdir(root)
    engine.dispose()
    with admin.begin() as conn:
        conn.exec_driver_sql(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
