from fastapi import HTTPException, status
from app.repositories.category import CategoryRepository

from app.repositories.task import TaskRepository
from app.repositories.tag import TagRepository


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository
        self.category_repository = CategoryRepository(repository.db)
        self.tag_repository = TagRepository(repository.db)

    async def get_all_tasks(
        self,
        user_id: int,
        completed: bool | None = None,
        priority: str | None = None,
        sort_order: str = "newest",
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

        tag_ids = task_data.pop("tag_ids", [])

        tags = await self.tag_repository.get_tags_by_ids(
            tag_ids,
            user_id,
        )

        if len(tags) != len(set(tag_ids)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more tags were not found",
            )

        return await self.repository.create_task(user_id, task_data, tags)

    async def update_task(self, task_id: int, task_data: dict, user_id: int):
        if "category_id" in task_data:
            await self.validate_category(
                task_data.get("category_id"),
                user_id,
            )

        tags = None

        if "tag_ids" in task_data:
            tag_ids = task_data.pop("tag_ids")

            tags = await self.tag_repository.get_tags_by_ids(tag_ids, user_id)
            if len(tags) != len(set(tag_ids)):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="one or more tags were not found",
                )

        return await self.repository.update_task(task_id, task_data, user_id, tags)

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
