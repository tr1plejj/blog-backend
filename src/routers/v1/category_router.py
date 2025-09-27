from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Path

from src.auth import auth_admin_wrapper
from src.exceptions import CategoryDoesNotExist, PostNotFound
from src.factories import get_category_service, get_post_service
from src.schemas.category_schema import (
    CategorySchema,
    CreateCategorySchema,
    UpdateCategorySchema,
)
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.post_schema import PostSchema
from src.services.category_service import CategoryService
from src.services.post_service import PostService

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategorySchema])
async def get_categories(
    category_service: Annotated[CategoryService, Depends(get_category_service)],
):
    return await category_service.get_all_categories()


@router.post("", response_model=CategorySchema)
async def create_category(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    category_data: Annotated[CreateCategorySchema, Body()],
    category_service: Annotated[CategoryService, Depends(get_category_service)],
):
    try:
        category = await category_service.create_category(category_data)
        return category
    except CategoryDoesNotExist:
        raise HTTPException(status_code=404, detail="Category not found")


@router.get("/{slug}/posts", response_model=list[PostSchema])
async def get_posts_by_category(
    slug: Annotated[str, Path()],
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    try:
        posts = await post_service.get_posts_by_category(slug)
        return posts
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")


@router.patch("/{slug}", response_model=CategorySchema)
async def update_category_by_slug(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    slug: Annotated[str, Path()],
    category_data: Annotated[UpdateCategorySchema, Body()],
    category_service: Annotated[CategoryService, Depends(get_category_service)],
):
    try:
        updated_category = await category_service.update_category(
            slug=slug, category_data=category_data
        )
        return updated_category
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")


@router.delete("/{slug}")
async def delete_category_by_slug(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    slug: Annotated[str, Path()],
    category_service: Annotated[CategoryService, Depends(get_category_service)],
) -> dict[str, bool]:
    try:
        await category_service.delete_category(slug)
        return {"success": True}
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")
