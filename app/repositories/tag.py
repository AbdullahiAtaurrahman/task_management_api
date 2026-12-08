from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy.exc import IntegrityError

from app.models.tag import Tag


class TagRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_tag(self, name: str, user_id: int):
        tag = Tag(
            name=name,
            user_id=user_id,
        )

        self.db.add(tag)

        try:
            await self.db.flush()
            await self.db.refresh(tag)

            return tag

        except IntegrityError:
            await self.db.rollback()
            raise

    async def get_tags(self, user_id: int):
        statement = select(Tag).where(Tag.user_id == user_id)

        result = await self.db.execute(statement)

        return result.scalars().all()

    async def get_tag_by_id(self, tag_id: int, user_id: int):
        statement = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id,
        )

        result = await self.db.execute(statement)

        return result.scalar_one_or_none()

    async def get_tags_by_ids(self, tag_ids: list[int], user_id: int):
        statement = select(Tag).where(Tag.id.in_(tag_ids), Tag.user_id == user_id)

        result = await self.db.execute(statement)

        return result.scalars().all()
