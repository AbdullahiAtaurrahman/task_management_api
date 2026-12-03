from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.category import User
from app.services.category import CategoryService
from app.schemas.category import CategoryCreate, CategoryResponse
from app.api.dependencies import get_current_user

router = APIRouter()


def get_category_service(session: AsyncSession = Depends(get_db)):
    return CategoryService(session)


@router.post(
    "",
    response_model=list[CategoryResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    category_data: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create_category(category_data.name, current_user.id)


@router.get("", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def get_categories(
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_categories(current_user.id)


@router.get("", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def get_category_by_id(
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_category_by_id(current_user.id)
