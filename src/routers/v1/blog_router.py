from fastapi import APIRouter


router = APIRouter(tags=["posts"])


@router.get("/posts")
async def get_posts():
    pass
