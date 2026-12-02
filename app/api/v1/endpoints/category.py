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
