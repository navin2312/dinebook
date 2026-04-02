from fastapi import APIRouter
from app.api.v1.admin import dashboard, restaurants, users

router = APIRouter()
router.include_router(dashboard.router)
router.include_router(restaurants.router)
router.include_router(users.router)
