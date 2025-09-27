from fastapi import APIRouter
from .auth_router import router as auth_router
from .post_router import router as blog_router
from .user_router import router as user_router
from .category_router import router as category_router

router = APIRouter(prefix="/api/v1")

router.include_router(auth_router)
router.include_router(blog_router)
router.include_router(user_router)
router.include_router(category_router)
