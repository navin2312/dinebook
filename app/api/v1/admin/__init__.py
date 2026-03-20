from fastapi import APIRouter
from app.api.v1.admin import dashboard, restaurants, users, analytics, pricing

router = APIRouter()
router.include_router(dashboard.router)
router.include_router(restaurants.router)
router.include_router(users.router)
router.include_router(analytics.router)
router.include_router(pricing.router)
