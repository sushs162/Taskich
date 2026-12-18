"""Заполняем только новую пустую БД после применения миграций."""
from taskich.database.unit_of_work import SqlAlchemyUnitOfWork
from taskich.mock_data import create_demo_users, create_demo_projects, create_demo_tasks


def initialize_application():
    with SqlAlchemyUnitOfWork() as uow:
        if uow.users.list_all() or uow.projects.list_all() or uow.tasks.list_all():
            return
        users, projects = {}, {}
        for user in create_demo_users():
            key = user.id
            uow.users.add(user)
            users[key] = user.id
        for project in create_demo_projects():
            key = project.id
            project.manager_id = users.get(project.manager_id)
            uow.projects.add(project)
            projects[key] = project.id
        for task in create_demo_tasks():
            task.assignee_id = users.get(task.assignee_id)
            task.project_id = projects.get(task.project_id)
            uow.tasks.add(task)
        uow.commit()
