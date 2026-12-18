"""Запускать только через verify.py в изолированной схеме."""
import asyncio
import json


async def request(app, method, path, expected, data=None):
    messages = []

    async def receive():
        return {"type": "http.request", "body": json.dumps(data).encode(), "more_body": False}

    async def send(message):
        messages.append(message)

    await app({
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": method, "path": path, "scheme": "http", "query_string": b"",
        "server": ("localhost", 80), "client": ("localhost", 1234),
        "headers": [(b"content-type", b"application/json")],
    }, receive, send)
    assert messages[0]["status"] == expected, (method, path, messages)
    print(method, path, expected)
    if path != "/":
        return json.loads(b"".join(m.get("body", b"") for m in messages))


async def check():
    from taskich.web import app
    from taskich.database.unit_of_work import SqlAlchemyUnitOfWork
    from taskich.database.orm_models import TagRecord, TaskTagRecord
    from sqlalchemy import select
    async with app.router.lifespan_context(app):
        await request(app, "GET", "/", 200)
        tasks = await request(app, "GET", "/api/tasks", 200)
        assert len(tasks) == 5
        await request(app, "POST", "/api/tasks", 422, {"title": "Bad", "project_id": -1})
        await request(app, "POST", "/api/tasks", 422, {"title": "   "})
        user = await request(app, "POST", "/api/users", 201, {"username":"test","full_name":"Test"})
        project = await request(app, "POST", "/api/projects", 201, {"name":"Lab","manager_id":user["id"]})
        data = {"title":"Check", "tags":["demo","demo"], "project_id":project["id"], "assignee_id":user["id"]}
        task = await request(app, "POST", "/api/tasks", 201, data)
        assert task["tags"] == ["demo"]
        path = f"/api/tasks/{task['id']}"
        for field in ("tags", "status", "title", "description", "priority"):
            await request(app, "PATCH", path, 422, {field:None})
        updated = await request(app, "PATCH", path, 200, {"status":"done"})
        assert updated["tags"] == ["demo"] and updated["status"] == "done"
        await request(app, "POST", "/api/filters", 201, {"name":"demo","project_id":project["id"],"tags":["demo"]})
        assert await request(app, "GET", "/api/filters/demo/tasks", 200) == [updated]
        with SqlAlchemyUnitOfWork() as work:
            work.users.delete(user["id"])
            work.projects.delete(project["id"])
            work.commit()
        current = await request(app, "GET", path, 200)
        assert current["project_id"] is None and current["assignee_id"] is None
        await request(app, "GET", "/api/filters/demo/tasks", 404)
        await request(app, "DELETE", path, 200)
        await request(app, "GET", path, 404)
        with SqlAlchemyUnitOfWork() as work:
            assert work.session.scalar(select(TagRecord).filter_by(name="demo")) is not None
            assert work.session.scalar(select(TaskTagRecord).filter_by(task_id=task["id"])) is None
    print("API and cascade tests OK")
