import os
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


DATABASE_URL = os.getenv("DATABASE_URL") or URL.create(
    "postgresql+psycopg", username="taskich",
    password=os.getenv("POSTGRES_PASSWORD", "taskich_local"),
    host=os.getenv("PGHOST", "127.0.0.1"),
    port=int(os.getenv("PGPORT", os.getenv("PG_PORT", "5433"))),
    database="taskich",
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionFactory = sessionmaker(bind=engine, expire_on_commit=False)
