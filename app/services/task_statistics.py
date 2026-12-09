from app.repositories.task_statistics import TaskStatisticsRepository


class TaskStatisticsService:
    def __init__(self, db):
        self.repository = TaskStatisticsRepository(db)

    async def get_statistics(self, user_id: int):
        statistics = await self.repository.get_statistics(user_id)

        total = statistics["total_tasks"]
        completed = statistics["completed_tasks"]

        completion_percentage = (completed / total) * 100 if total > 0 else 0

        statistics["completion_percentage"] = round(completion_percentage, 2)

        return statistics
