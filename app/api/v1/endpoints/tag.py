from fastapi import APIRouter, Depends, status, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.tag import TagCreate, TagResponse
from app.services.tag import TagService
from app.api.dependencies import get_current_user

router = APIRouter(
    prefix="/tags",
    tags=["Tags"],
)


def get_tag_service(session: AsyncSession = Depends(get_db)):
    return TagService(session)


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    tag_data: TagCreate,
    service: TagService = Depends(get_tag_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create_tag(
        tag_data.name,
        current_user.id,
    )


@router.get(
    "",
    response_model=list[TagResponse],
)
async def get_tags(
    service: TagService = Depends(get_tag_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_tags(current_user.id)


@router.get(
    "/{tag_id}",
    response_model=TagResponse,
)
async def get_tag(
    tag_id: int,
    service: TagService = Depends(get_tag_service),
    current_user: User = Depends(get_current_user),
):
    tag = await service.get_tag_by_id(
        tag_id,
        current_user.id,
    )

    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tag with ID {tag_id} not found",
        )

    return tag
