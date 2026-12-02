from fastapi import APIRouter

from app.api.v1.endpoints import auth, task, category

router = APIRouter()

router.include_router(auth.router)
router.include_router(task.router)
router.include_router(category.router)
