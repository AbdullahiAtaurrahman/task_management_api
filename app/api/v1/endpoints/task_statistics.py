from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.api.dependencies import get_current_user
from app.services.task_statistics import TaskStatisticsService
from app.schemas.task_statistics import TaskStatisticsResponse

router = APIRouter(
    prefix="/tasks/statistics",
    tags=["Task Statistics"],
)


def get_task_statistics_service(
    db: AsyncSession = Depends(get_db),
):
    return TaskStatisticsService(db)


@router.get(
    "",
    response_model=TaskStatisticsResponse,
    status_code=status.HTTP_200_OK,
)
async def get_task_statistics(
    service: TaskStatisticsService = Depends(get_task_statistics_service),
    user: User = Depends(get_current_user),
):
    return await service.get_statistics(user.id)
