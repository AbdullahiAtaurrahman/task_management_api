from fastapi import APIRouter, status, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.api.dependencies import get_current_user

from app.schemas.user_profile import UserProfileResponse, UserProfileUpdate
from app.services.user_profile import UserProfileService


def get_user_profile_service(db: AsyncSession = Depends(get_db)):
    return UserProfileService(db)


router = APIRouter(prefix="user_profile", tags=["User_profiles"])


@router.get("", response_model=UserProfileResponse)
async def get_user_profile(
    service: UserProfileService = Depends(get_user_profile_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_profile(current_user.id)


@router.patch("", response_model=UserProfileResponse)
async def update_user_profile(
    profile_data: UserProfileUpdate,
    service: UserProfileService = Depends(get_user_profile_service),
    current_user: User = Depends(get_current_user),
):

    update_data = profile_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    return await service.update_profile(current_user.id, update_data)
