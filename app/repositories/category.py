from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models.category import Category


class CategoryRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_category(self, name: str, user_id: int):
        category = Category(
            name=name,
            user_id=user_id,
        )

        self.db.add(category)
        try:
            await self.db.flush()
            await self.db.refresh(category)

            return category

        except IntegrityError:
            await self.db.rollback()
            raise

    async def get_categories(self, user_id: int):
        statement = select(Category).where(Category.user_id == user_id)

        result = await self.db.execute(statement)
        return result.scalars().all()

    async def get_category_by_id(self, categpry_id: int, user_id: int):
        statement = select(Category).where(
            Category.id == categpry_id, Category.user_id == user_id
        )

        result = await self.db.execute(statement)

        return result.scalar_one_or_none()
