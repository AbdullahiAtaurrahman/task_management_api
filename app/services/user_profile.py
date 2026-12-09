from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_profile import UserProfileReposiroty


class UserProfileService:
    def __init__(self, db):
        self.repository = UserProfileReposiroty(db)

    async def get_profile(self, user_id: int):
        return await self.repository.get_profile(user_id)

    async def update_profile(self, user_id: int, update_data: dict):
        return await self.repository.update_profile(user_id, update_data)
