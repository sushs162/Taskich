"""Контракты Repository (Fowler). Реализации могут работать с разными хранилищами."""
from abc import ABC, abstractmethod
from taskich.models import Project, SavedFilter, Task, User

class TaskRepository(ABC):
    @abstractmethod
    def add(self, task: Task) -> None: ...

    @abstractmethod
    def get(self, task_id: int) -> Task | None: ...

    @abstractmethod
    def update(self, task: Task) -> bool: ...

    @abstractmethod
    def delete(self, task_id: int) -> bool: ...

    @abstractmethod
    def list_all(self) -> list[Task]: ...

    @abstractmethod
    def list_by_project(self, project_id: int) -> list[Task]: ...

    @abstractmethod
    def list_by_assignee(self, user_id: int) -> list[Task]: ...

class UserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> None: ...

    @abstractmethod
    def get(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_username(self, username: str) -> User | None: ...

    @abstractmethod
    def delete(self, user_id: int) -> bool: ...

    @abstractmethod
    def list_all(self) -> list[User]: ...

class ProjectRepository(ABC):
    @abstractmethod
    def add(self, project: Project) -> None: ...

    @abstractmethod
    def get(self, project_id: int) -> Project | None: ...

    @abstractmethod
    def delete(self, project_id: int) -> bool: ...

    @abstractmethod
    def list_all(self) -> list[Project]: ...

class FilterRepository(ABC):
    @abstractmethod
    def save(self, saved_filter: SavedFilter) -> None: ...

    @abstractmethod
    def get(self, name: str) -> SavedFilter | None: ...

    @abstractmethod
    def delete(self, name: str) -> bool: ...

    @abstractmethod
    def list_all(self) -> list[SavedFilter]: ...