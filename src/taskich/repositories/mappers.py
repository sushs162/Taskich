"""Преобразования между dataclass и ORM без управления транзакциями."""
from taskich.models import Project, SavedFilter, Task, User, UserRole
from taskich.database.orm_models import ProjectRecord, SavedFilterRecord, TaskRecord, UserRecord, TagRecord


class UserMapper:
    @staticmethod
    def to_domain(row: UserRecord) -> User:
        return User(
            id=row.id,
            username=row.username,
            full_name=row.full_name,
            role=UserRole(row.role),
        )

    @staticmethod
    def fill(row: UserRecord, item: User) -> None:
        row.username = item.username
        row.full_name = item.full_name
        row.role = item.role.value


class ProjectMapper:
    @staticmethod
    def to_domain(row: ProjectRecord) -> Project:
        return Project(
            id=row.id,
            name=row.name,
            description=row.description,
            manager_id=row.manager_id,
        )

    @staticmethod
    def fill(row: ProjectRecord, item: Project) -> None:
        row.name = item.name
        row.description = item.description
        row.manager_id = item.manager_id


class TaskMapper:
    @staticmethod
    def to_domain(row: TaskRecord) -> Task:
        return Task(
            id=row.id,
            title=row.title,
            description=row.description,
            status=row.status,
            priority=row.priority,
            assignee_id=row.assignee_id,
            project_id=row.project_id,
            tags=[tag.name for tag in row.tags],
        )

    @staticmethod
    def fill(row: TaskRecord, item: Task, tags: list[TagRecord]) -> None:
        row.title = item.title
        row.description = item.description
        row.status = item.status
        row.priority = item.priority
        row.assignee_id = item.assignee_id
        row.project_id = item.project_id
        row.tags = tags


class FilterMapper:
    @staticmethod
    def to_domain(row: SavedFilterRecord) -> SavedFilter:
        return SavedFilter(
            name=row.name,
            query=row.query,
            tags=list(row.tags),
            status=row.status,
            priority=row.priority,
            assignee_id=row.assignee_id,
            project_id=row.project_id,
        )

    @staticmethod
    def fill(row: SavedFilterRecord, item: SavedFilter) -> None:
        row.name = item.name
        row.query = item.query
        row.tags = item.tags
        row.status = item.status
        row.priority = item.priority
        row.assignee_id = item.assignee_id
        row.project_id = item.project_id
