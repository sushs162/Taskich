from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from taskich.database.connection import Base


class UserRecord(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("trim(username) <> ''", name="ck_users_username"),
        CheckConstraint("role IN ('Admin','Project Manager','User')", name="ck_users_role"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    role: Mapped[str] = mapped_column(String(40), nullable=False)
    projects: Mapped[list["ProjectRecord"]] = relationship(back_populates="manager", passive_deletes=True)
    tasks: Mapped[list["TaskRecord"]] = relationship(back_populates="assignee", passive_deletes=True)
    filters: Mapped[list["SavedFilterRecord"]] = relationship(back_populates="assignee", passive_deletes="all")


class ProjectRecord(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("trim(name) <> ''", name="ck_projects_name"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    manager_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    manager: Mapped[UserRecord | None] = relationship(back_populates="projects")
    tasks: Mapped[list["TaskRecord"]] = relationship(back_populates="project", passive_deletes=True)
    filters: Mapped[list["SavedFilterRecord"]] = relationship(back_populates="project", passive_deletes="all")


class TagRecord(Base):
    __tablename__ = "tags"
    __table_args__ = (
        CheckConstraint("trim(name) <> ''", name="ck_tags_name"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    tasks: Mapped[list["TaskRecord"]] = relationship(secondary="task_tags", back_populates="tags", passive_deletes=True)


class TaskRecord(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint("trim(title) <> ''", name="ck_tasks_title"),
        CheckConstraint("status IN ('todo','in-progress','done')", name="ck_tasks_status"),
        CheckConstraint("priority IN ('low','medium','high')", name="ck_tasks_priority"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    priority: Mapped[str] = mapped_column(String(40), nullable=False)
    assignee_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    project_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    project: Mapped[ProjectRecord | None] = relationship(back_populates="tasks")
    assignee: Mapped[UserRecord | None] = relationship(back_populates="tasks")
    tags: Mapped[list[TagRecord]] = relationship(
        secondary="task_tags", back_populates="tasks", lazy="selectin",
        order_by=TagRecord.name, passive_deletes=True, cascade="save-update, merge",
    )


class SavedFilterRecord(Base):
    __tablename__ = "saved_filters"
    __table_args__ = (
        CheckConstraint("trim(name) <> ''", name="ck_saved_filters_name"),
        CheckConstraint("status IN ('todo','in-progress','done')", name="ck_saved_filters_status"),
        CheckConstraint("priority IN ('low','medium','high')", name="ck_saved_filters_priority"),
    )
    name: Mapped[str] = mapped_column(String(100), primary_key=True, nullable=False)
    query: Mapped[str | None] = mapped_column(String(200), nullable=True)
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    priority: Mapped[str | None] = mapped_column(String(40), nullable=True)
    assignee_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    project_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    assignee: Mapped[UserRecord | None] = relationship(back_populates="filters")
    project: Mapped[ProjectRecord | None] = relationship(back_populates="filters")


class TaskTagRecord(Base):
    __tablename__ = "task_tags"
    task_id: Mapped[int] = mapped_column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True, nullable=False)
    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True, nullable=False)
