from fastapi import HTTPException, status
from app.repositories.category import CategoryRepository

from app.repositories.task import TaskRepository


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository
        self.category_repository = CategoryRepository(repository.db)

    async def get_all_tasks(
        self,
        user_id: int,
        completed: bool | None = None,
        priority: str | None = None,
        sort_order: str = "newset",
        search: str | None = None,
        skip: int = 0,
        limit: int = 10,
    ):
        return await self.repository.get_all_tasks(
            user_id,
            completed,
            priority,
            sort_order,
            search,
            skip,
            limit,
        )

    async def get_task_statistics(self, user_id: int):
        return await self.repository.get_task_statistics(user_id)

    async def get_task_by_id(self, task_id: int, user_id: int):
        return await self.repository.get_task_by_id(task_id, user_id)

    async def create_task(self, user_id: int, task_data: dict):
        await self.validate_category(
            task_data.get("category_id"),
            user_id,
        )

        return await self.repository.create_task(user_id, task_data)

    async def update_task(self, task_id: int, task_data: dict, user_id: int):
        if "category_id" in task_data:
            await self.validate_category(
                task_data.get("category_id"),
                user_id,
            )

        return await self.repository.update_task(task_id, task_data, user_id)

    async def delete_task(self, task_id: int, user_id: int):
        return await self.repository.delete_task(task_id, user_id)

    async def validate_category(self, category_id: int | None, user_id: int):
        if category_id is None:
            return

        category = await self.category_repository.get_category_by_id(
            category_id,
            user_id,
        )

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
