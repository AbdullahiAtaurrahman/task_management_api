from sqlalchemy import select, desc, asc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task


class TaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_tasks(
        self,
        user_id: int,
        completed: bool | None,
        priority: str | None = None,
        sort_order: str = "newest",
        search: str | None = None,
        skip: int = 0,
        limit: int = 10,
    ):
        statement = select(Task).where(Task.user_id == user_id)

        if completed is not None:
            statement = statement.where(Task.completed == completed)

        if priority is not None:
            statement = statement.where(Task.priority == priority)

        if search is not None:
            statement = statement.where(Task.title.ilike(f"%{search}%"))

        if sort_order == "oldest":
            statement = statement.order_by(asc(Task.created_at))
        else:
            statement = statement.order_by(desc(Task.created_at))

        statement = statement.offset(skip).limit(limit)

        result = await self.db.execute(statement)
        tasks = result.scalars().all()
        return tasks

    async def get_task_by_id(self, task_id: int, user_id: int):

        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)

        result = await self.db.execute(statement)

        task = result.scalar_one_or_none()
        return task

    async def create_task(self, user_id: int, task_data: dict, tags: list):
        task = Task(
            **task_data,
            user_id=user_id,
            tags=tags,
        )

        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)

        return task

    async def update_task(
        self, task_id: int, task_data: dict, user_id: int, tags: list | None = None
    ):
        task = await self.get_task_by_id(task_id, user_id)
        if task is None:
            return None

        for key, value in task_data.items():
            setattr(task, key, value)

        if tags is not None:
            task.tags = tags

        await self.db.commit()
        await self.db.refresh(task)

        return task

    async def delete_task(self, task_id: int, user_id: int):
        task = await self.get_task_by_id(task_id, user_id)

        if task is None:
            return False

        await self.db.delete(task)
        await self.db.commit()

        return True

    async def get_task_statistics(self, user_id: int):
        statement = select(
            func.count(Task.id).label("total_tasks"),
            func.count(Task.id)
            .filter(Task.completed.is_(True))
            .label("completed_tasks"),
            func.count(Task.id)
            .filter(Task.completed.is_(False))
            .label("pending_tasks"),
        ).where(Task.user_id == user_id)

        result = await self.db.execute(statement)

        row = result.one()

        return {
            "total_tasks": row.total_tasks,
            "completed_tasks": row.completed_tasks,
            "pending_tasks": row.pending_tasks,
        }
