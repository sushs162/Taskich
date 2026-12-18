from pathlib import Path
from sqlalchemy.exc import IntegrityError, DataError
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from taskich.dtos.requests import TaskCreateRequest
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from taskich.api.dependencies import get_task_service, get_catalog_service
from taskich.api.routers import tasks, catalog
from taskich.services.task_service import TaskService
from taskich.services.catalog_service import CatalogService
from taskich.bootstrap import initialize_application

BASE_DIR = Path(__file__).resolve().parent
@asynccontextmanager
async def lifespan(application: FastAPI):
    initialize_application()
    yield


app = FastAPI(title="Taskich", description="Простой менеджер задач и проектов", lifespan=lifespan)
app.include_router(tasks.router)
app.include_router(catalog.router)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", name="home")
def home(request: Request, query: str = "", status: str = "", service: TaskService = Depends(get_task_service), catalog_service: CatalogService = Depends(get_catalog_service)):
    task_list = service.list_tasks(query=query or None, status=status or None)
    return templates.TemplateResponse(request=request, name="index.html", context={"tasks": task_list, "projects": catalog_service.list_projects(), "query": query, "status": status})


@app.post("/tasks", name="ui_create_task")
def ui_create_task(title: str = Form(...), description: str = Form(""), priority: str = Form("medium"), project_id: int | None = Form(None), service: TaskService = Depends(get_task_service)):
    try:
        data = TaskCreateRequest(title=title, description=description, priority=priority, project_id=project_id)
    except ValidationError as exc:
        raise RequestValidationError(exc.errors()) from exc
    service.create_task(**data.model_dump())
    return RedirectResponse(url="/", status_code=303)


@app.post("/tasks/{task_id}/delete", name="ui_delete_task")
def ui_delete_task(task_id: int, service: TaskService = Depends(get_task_service)):
    service.delete_task(task_id)
    return RedirectResponse(url="/", status_code=303)


@app.exception_handler(IntegrityError)
@app.exception_handler(DataError)
def database_error(request: Request, exc: Exception):
    code = getattr(exc.orig, "sqlstate", None)
    if code == "23505":
        return JSONResponse({"detail": "Запись уже существует"}, status_code=409)
    return JSONResponse({"detail": "Проверьте значения полей и связанные записи"}, status_code=422)
