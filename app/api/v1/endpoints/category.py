from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

from app.models.category import Category
from app.models.user import User
from app.services.category import CategoryService
from app.schemas.category import CategoryCreate, CategoryResponse
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_category_service(session: AsyncSession = Depends(get_db)):
    return CategoryService(session)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    category_data: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create_category(category_data.name, current_user.id)


@router.get("", response_model=list[CategoryResponse], status_code=status.HTTP_200_OK)
async def get_categories(
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_categories(current_user.id)


@router.get(
    "/{category_id}", response_model=CategoryResponse, status_code=status.HTTP_200_OK
)
async def get_category_by_id(
    category_id: int,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(get_current_user),
):
    category = await service.get_category_by_id(category_id, current_user.id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )

    return category
