# Логическая модель Taskich

![Сущности и ограничения](Taskich-ER.svg)

| Дочерний ключ | Родительский ключ | При удалении родителя |
|---|---|---|
| projects.manager_id | users.id | SET NULL |
| tasks.assignee_id | users.id | SET NULL |
| tasks.project_id | projects.id | SET NULL |
| saved_filters.assignee_id | users.id | CASCADE |
| saved_filters.project_id | projects.id | CASCADE |
| task_tags.task_id | tasks.id | CASCADE |
| task_tags.tag_id | tags.id | CASCADE |

У каждой задачи может быть один исполнитель и один проект или ни одного. Один пользователь может руководить несколькими проектами. При удалении руководителя проекты остаются. Фильтр удаляется вместе с объектом, на который ссылается его условие, чтобы выборка неожиданно не расширилась. Поле assignee_id в фильтре обозначает исполнителя задачи, а не владельца фильтра.

Каждая запись task_tags обязана иметь оба внешних ключа. Составной первичный ключ запрещает повторную привязку одного тега к задаче. Удаление задачи оставляет общие теги. Список tags в saved_filters хранит поисковые строки в JSON, включая ещё не существующие теги.

Идентификаторы выдаёт PostgreSQL. Имена тегов и логины уникальны. Имя фильтра служит его ключом. CHECK ограничивает роли, статусы и приоритеты, запрещает пустые названия, имена тегов, логины и имена фильтров. Обязательные поля и длины показаны на диаграмме.

## Где искать реализацию

- migrations/versions/0001_taskich.py содержит независимые операции создания и отката схемы.
- src/taskich/database/orm_models.py описывает Mapped, mapped_column, relationship и back_populates.
- src/taskich/repositories/interfaces.py задаёт контракты четырёх репозиториев.
- src/taskich/repositories/mappers.py переводит ORM-объекты в доменные модели и обратно.
- src/taskich/repositories/sqlalchemy_repositories.py выполняет запросы и flush для получения идентификаторов.
- src/taskich/database/unit_of_work.py управляет транзакциями и временем жизни сессии.
- verify.py и tests/check_api.py проверяют схему и поведение API.
