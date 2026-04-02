from fastapi import APIRouter
from app.api.v1 import auth, restaurants, reservations, reviews, profile, cities, menu
from app.api.v1.admin import router as admin_router

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(restaurants.router)
router.include_router(reservations.router)
router.include_router(reviews.router)
router.include_router(profile.router)
router.include_router(cities.router)
router.include_router(menu.router)
router.include_router(admin_router)

# Backwards-compatible router (same endpoints, no /api/v1 prefix)
compat_router = APIRouter()
compat_router.include_router(auth.router)
compat_router.include_router(restaurants.router)
compat_router.include_router(reservations.router)
compat_router.include_router(reviews.router)
compat_router.include_router(profile.router)
compat_router.include_router(cities.router)
compat_router.include_router(menu.router)
compat_router.include_router(admin_router)
