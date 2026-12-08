from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task


class TaskStatisticsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_total_tasks(self, user_id: int):
        statement = select(func.count(Task.id)).where(Task.user_id == user_id)

        result = await self.db.execute(statement)

        return result.scalar_one()

    async def get_completed_tasks(self, user_id: int):
        statement = select(func.count(Task.id)).where(
            Task.user_id == user_id,
            Task.completed.is_(True),
        )

        result = await self.db.execute(statement)

        return result.scalar_one()

    async def get_pending_tasks(self, user_id: int):
        statement = select(func.count(Task.id)).where(
            Task.user_id == user_id,
            Task.completed.is_(False),
        )

        result = await self.db.execute(statement)

        return result.scalar_one()
