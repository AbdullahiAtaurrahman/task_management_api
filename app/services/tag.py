from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.tag import TagRepository


class TagService:
    def __init__(self, db: AsyncSession):
        self.repository = TagRepository(db)

    async def create_tag(self, name: str, user_id: int):
        try:
            return await self.repository.create_tag(name, user_id)
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A tag with this name already exists",
            )

    async def get_tags(self, user_id: int):
        return await self.repository.get_tags(user_id)

    async def get_tag_by_id(self, tag_id: int, user_id: int):
        return await self.repository.get_tag_by_id(tag_id, user_id)
