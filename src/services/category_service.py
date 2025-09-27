from slugify import slugify

from src.exceptions import CategoryDoesNotExist
from src.schemas.category_schema import (
    CreateCategorySchema,
    CategorySchema,
    UpdateCategorySchema,
)
from src.uow import AbstractUnitOfWork


class CategoryService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    async def create_category(
        self, category_data: CreateCategorySchema
    ) -> CategorySchema:
        slug = slugify(category_data.name)
        await self.uow.category_repository.create_category(category_data.name, slug)
        await self.uow.commit()
        return CategorySchema(slug=slug, name=category_data.name)

    async def get_all_categories(self) -> list[CategorySchema]:
        categories = await self.uow.category_repository.get_all_categories()
        return [CategorySchema.model_validate(category) for category in categories]

    async def update_category(
        self, slug: str, category_data: UpdateCategorySchema
    ) -> CategorySchema:
        if not self.uow.category_repository.check_if_exists(slug):
            raise CategoryDoesNotExist
        category_dict = category_data.model_dump(exclude_unset=True)
        updated_post = await self.uow.category_repository.update_category(
            slug, category_dict
        )
        await self.uow.commit()
        return CategorySchema.model_validate(updated_post)

    async def delete_category(self, slug: str) -> None:
        if not self.uow.category_repository.check_if_exists(slug):
            raise CategoryDoesNotExist
        await self.uow.category_repository.delete_category(slug)
        await self.uow.commit()
