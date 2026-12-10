from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserProfileReposiroty:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_profile(self, user_id: int):
        statement = select(User).where(User.id == user_id)

        result = await self.db.execute(statement)

        return result.scalar_one_or_none()

    async def update_profile(self, user_id: int, update_data: dict):

        user = await self.get_profile(user_id)

        if user is None:
            return None

        for key, value in update_data.items():
            setattr(user, key, value)

        await self.db.commit()
        await self.db.refresh(user)

        return user
