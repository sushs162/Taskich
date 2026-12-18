from typing import Literal, Annotated
from pydantic import ConfigDict, model_validator
from pydantic import BaseModel, Field
from taskich.models import UserRole


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


Status = Literal["todo", "in-progress", "done"]
Priority = Literal["low", "medium", "high"]
Tag = Annotated[str, Field(min_length=1, max_length=80)]


class TaskCreateRequest(InputModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    tags: list[Tag] = Field(default_factory=list)
    status: Status = "todo"
    priority: Priority = "medium"
    assignee_id: int | None = None
    project_id: int | None = None


class TaskUpdateRequest(InputModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    tags: list[Tag] | None = None
    status: Status | None = None
    priority: Priority | None = None
    assignee_id: int | None = None
    project_id: int | None = None


    @model_validator(mode="after")
    def check_explicit_nulls(self):
        for key in self.model_fields_set - {"project_id", "assignee_id"}:
            if getattr(self, key) is None:
                raise ValueError(f"{key} не может быть null")
        return self


class ProjectCreateRequest(InputModel):
    name: str = Field(min_length=1, max_length=160)
    description: str = ""
    manager_id: int | None = None


class UserCreateRequest(InputModel):
    username: str = Field(min_length=1, max_length=80)
    full_name: str = Field(min_length=1, max_length=160)
    role: UserRole = UserRole.USER


class FilterCreateRequest(InputModel):
    name: str = Field(min_length=1, max_length=100)
    query: str | None = Field(None, max_length=200)
    tags: list[Tag] = Field(default_factory=list)
    status: Status | None = None
    priority: Priority | None = None
    assignee_id: int | None = None
    project_id: int | None = None
