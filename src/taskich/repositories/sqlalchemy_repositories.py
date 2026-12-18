from sqlalchemy import select, func
from sqlalchemy.orm import Session
from taskich.database.orm_models import ProjectRecord, SavedFilterRecord, TaskRecord, UserRecord, TagRecord
from taskich.models import Project, SavedFilter, Task, User
from taskich.repositories.interfaces import TaskRepository, ProjectRepository, UserRepository, FilterRepository
from taskich.repositories.mappers import TaskMapper, ProjectMapper, UserMapper, FilterMapper


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, user_id: int) -> User | None:
        row = self.session.get(UserRecord, user_id)
        return UserMapper.to_domain(row) if row else None

    def list_all(self) -> list[User]:
        rows = self.session.scalars(select(UserRecord).order_by(UserRecord.id))
        return [UserMapper.to_domain(row) for row in rows]

    def delete(self, user_id: int) -> bool:
        row = self.session.get(UserRecord, user_id)
        if row is None:
            return False
        self.session.delete(row)
        return True

    def add(self, item: User) -> None:
        row = UserRecord()
        UserMapper.fill(row, item)
        self.session.add(row)
        self.session.flush()
        item.id = row.id

    def get_by_username(self, username: str) -> User | None:
        stmt = select(UserRecord).where(func.lower(UserRecord.username) == username.strip().lower())
        row = self.session.scalar(stmt)
        return UserMapper.to_domain(row) if row else None


class SqlAlchemyProjectRepository(ProjectRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, project_id: int) -> Project | None:
        row = self.session.get(ProjectRecord, project_id)
        return ProjectMapper.to_domain(row) if row else None

    def list_all(self) -> list[Project]:
        rows = self.session.scalars(select(ProjectRecord).order_by(ProjectRecord.id))
        return [ProjectMapper.to_domain(row) for row in rows]

    def delete(self, project_id: int) -> bool:
        row = self.session.get(ProjectRecord, project_id)
        if row is None:
            return False
        self.session.delete(row)
        return True

    def add(self, item: Project) -> None:
        row = ProjectRecord()
        ProjectMapper.fill(row, item)
        self.session.add(row)
        self.session.flush()
        item.id = row.id


class SqlAlchemyTaskRepository(TaskRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, task_id: int) -> Task | None:
        row = self.session.get(TaskRecord, task_id)
        return TaskMapper.to_domain(row) if row else None

    def list_all(self) -> list[Task]:
        rows = self.session.scalars(select(TaskRecord).order_by(TaskRecord.id))
        return [TaskMapper.to_domain(row) for row in rows]

    def delete(self, task_id: int) -> bool:
        row = self.session.get(TaskRecord, task_id)
        if row is None:
            return False
        self.session.delete(row)
        return True

    def add(self, item: Task) -> None:
        row = TaskRecord()
        TaskMapper.fill(row, item, self._tags(item))
        self.session.add(row)
        self.session.flush()
        item.id = row.id

    def _tags(self, item: Task) -> list[TagRecord]:
        names = sorted({s.strip() for s in item.tags if s.strip()})
        item.tags = names
        if not names:
            return []
        rows = self.session.scalars(select(TagRecord).where(TagRecord.name.in_(names)))
        known = {row.name: row for row in rows}
        return [known.get(name) or TagRecord(name=name) for name in names]

    def update(self, task: Task) -> bool:
        row = self.session.get(TaskRecord, task.id)
        if row is None:
            return False
        TaskMapper.fill(row, task, self._tags(task))
        self.session.flush()
        return True

    def list_by_project(self, project_id: int) -> list[Task]:
        rows = self.session.scalars(select(TaskRecord).filter_by(project_id=project_id))
        return [TaskMapper.to_domain(row) for row in rows]

    def list_by_assignee(self, user_id: int) -> list[Task]:
        rows = self.session.scalars(select(TaskRecord).filter_by(assignee_id=user_id))
        return [TaskMapper.to_domain(row) for row in rows]


class SqlAlchemyFilterRepository(FilterRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, name: str) -> SavedFilter | None:
        row = self.session.get(SavedFilterRecord, name)
        return FilterMapper.to_domain(row) if row else None

    def list_all(self) -> list[SavedFilter]:
        rows = self.session.scalars(select(SavedFilterRecord).order_by(SavedFilterRecord.name))
        return [FilterMapper.to_domain(row) for row in rows]

    def delete(self, name: str) -> bool:
        row = self.session.get(SavedFilterRecord, name)
        if row is None:
            return False
        self.session.delete(row)
        return True

    def save(self, item: SavedFilter) -> None:
        row = self.session.get(SavedFilterRecord, item.name) or SavedFilterRecord()
        FilterMapper.fill(row, item)
        self.session.add(row)
        self.session.flush()
