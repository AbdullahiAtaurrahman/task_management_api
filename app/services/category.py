from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.category import CategoryRepository


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.repository = CategoryRepository(db)

    async def create_category(self, name: str, user_id: int):
        return await self.repository.create_category(name, user_id)

    async def get_categories(self, user_id: int):
        return await self.repository.get_categories(user_id)

    async def get_category_by_id(self, category_id: int, user_id: int):
        return await self.repository.get_category_by_id(category_id, user_id)
