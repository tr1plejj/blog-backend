from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Path

from src.auth import auth_admin_wrapper
from src.exceptions import CategoryDoesNotExist, PostNotFound, PostAlreadyExists
from src.factories import get_post_service
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.post_schema import (
    CreatePostSchema,
    PostSchema,
    DetailedPostSchema,
    UpdatePostSchema,
)
from src.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("", response_model=list[PostSchema])
async def get_posts(
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    """
    Get all posts in list format.

    Role: public
    """
    return await post_service.get_all_posts()


@router.post("", response_model=DetailedPostSchema)
async def create_post(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    post_data: Annotated[CreatePostSchema, Body()],
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    """
    Create new post with provided data.

    Role: admin

    Parameters:
    - **post_data**: CreatePostSchema
    """
    try:
        post = await post_service.create_post(post_data)
        return post
    except CategoryDoesNotExist:
        raise HTTPException(status_code=404, detail="Category not found")
    except PostAlreadyExists:
        raise HTTPException(
            status_code=403, detail="Post with this slug already exists"
        )


@router.get("/{slug}", response_model=DetailedPostSchema)
async def get_post_by_slug(
    slug: Annotated[str, Path()],
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    """
    Get post by provided post slug.

    Role: public
    """
    try:
        post = await post_service.get_post_by_slug(slug)
        return post
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")


@router.patch("/{slug}", response_model=DetailedPostSchema)
async def update_post_by_slug(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    slug: Annotated[str, Path()],
    post_data: Annotated[UpdatePostSchema, Body()],
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    """
    Update post with post data by provided post slug.

    Role: admin

    Parameters:
    - **slug**: post slug
    - **post_data**: UpdatePostSchema
    """
    try:
        updated_post = await post_service.update_post(slug=slug, post_data=post_data)
        return updated_post
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")
    except CategoryDoesNotExist:
        raise HTTPException(status_code=404, detail="Category not found")


@router.delete("/{slug}")
async def delete_post_by_slug(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    slug: Annotated[str, Path()],
    post_service: Annotated[PostService, Depends(get_post_service)],
) -> dict[str, bool]:
    """
    Delete post by provided post slug.

    Role: admin

    Parameters:
    - **slug**: post slug
    """
    try:
        await post_service.delete_post_by_slug(slug)
        return {"success": True}
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")
