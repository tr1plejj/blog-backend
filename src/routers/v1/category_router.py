from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Path

from src.auth import auth_admin_wrapper
from src.exceptions import PostNotFound, CategoryAlreadyExists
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
    """
    Get all categories in list format.

    Role: public
    """
    return await category_service.get_all_categories()


@router.post("", response_model=CategorySchema)
async def create_category(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    category_data: Annotated[CreateCategorySchema, Body()],
    category_service: Annotated[CategoryService, Depends(get_category_service)],
):
    """
    Create new category with provided category data.

    Role: admin

    Parameters:
    - **category_data**: CreateCategorySchema
    """
    try:
        category = await category_service.create_category(category_data)
        return category
    except CategoryAlreadyExists:
        raise HTTPException(
            status_code=404, detail="Category with this slug already exists"
        )


@router.get("/{slug}/posts", response_model=list[PostSchema])
async def get_posts_by_category(
    slug: Annotated[str, Path()],
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    """
    Get all posts by category.

    Role: public

    Parameters:
    - **slug**: category slug
    """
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
    """
    Update category with provided category data and category slug.

    Role: admin

    Parameters:
    - **slug**: category slug in string format
    - **category_data**: UpdateCategorySchema
    """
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
    """
    Delete category by provided category slug (also deletes all posts with that category)

    Role: admin

    Parameters:
    - **slug**: category slug in string format
    """
    try:
        await category_service.delete_category(slug)
        return {"success": True}
    except PostNotFound:
        raise HTTPException(status_code=404, detail="Post with provided slug not found")
