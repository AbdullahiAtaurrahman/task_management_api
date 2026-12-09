from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    task,
    category,
    tag,
    task_statistics,
    user_profile,
)

router = APIRouter()

router.include_router(auth.router)
router.include_router(task_statistics.router)
router.include_router(user_profile.router)
router.include_router(task.router)
router.include_router(tag.router)
router.include_router(category.router)
