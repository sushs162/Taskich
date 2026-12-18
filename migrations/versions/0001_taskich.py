"""Initial Taskich schema for PostgreSQL."""
import sqlalchemy as sa
from alembic import op

revision = "0001_taskich"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("username", sa.String(80), unique=True, nullable=False),
        sa.Column("full_name", sa.String(160), nullable=False),
        sa.Column("role", sa.String(40), nullable=False),
        sa.CheckConstraint("trim(username) <> ''", name="ck_users_username"),
        sa.CheckConstraint("role IN ('Admin','Project Manager','User')", name="ck_users_role"),
    )
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("manager_id", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.CheckConstraint("trim(name) <> ''", name="ck_projects_name"),
    )
    op.create_table(
        "tags",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("name", sa.String(80), unique=True, nullable=False),
        sa.CheckConstraint("trim(name) <> ''", name="ck_tags_name"),
    )
    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("status", sa.String(40), nullable=False),
        sa.Column("priority", sa.String(40), nullable=False),
        sa.Column("assignee_id", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("project_id", sa.Integer, sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.CheckConstraint("trim(title) <> ''", name="ck_tasks_title"),
        sa.CheckConstraint("status IN ('todo','in-progress','done')", name="ck_tasks_status"),
        sa.CheckConstraint("priority IN ('low','medium','high')", name="ck_tasks_priority"),
    )
    op.create_table(
        "saved_filters",
        sa.Column("name", sa.String(100), primary_key=True, nullable=False),
        sa.Column("query", sa.String(200), nullable=True),
        sa.Column("tags", sa.JSON, nullable=False),
        sa.Column("status", sa.String(40), nullable=True),
        sa.Column("priority", sa.String(40), nullable=True),
        sa.Column("assignee_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=True),
        sa.Column("project_id", sa.Integer, sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=True),
        sa.CheckConstraint("trim(name) <> ''", name="ck_saved_filters_name"),
        sa.CheckConstraint("status IN ('todo','in-progress','done')", name="ck_saved_filters_status"),
        sa.CheckConstraint("priority IN ('low','medium','high')", name="ck_saved_filters_priority"),
    )
    op.create_table(
        "task_tags",
        sa.Column("task_id", sa.Integer, sa.ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True, nullable=False),
        sa.Column("tag_id", sa.Integer, sa.ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True, nullable=False),
    )


def downgrade():
    op.drop_table("task_tags")
    op.drop_table("saved_filters")
    op.drop_table("tasks")
    op.drop_table("tags")
    op.drop_table("projects")
    op.drop_table("users")
