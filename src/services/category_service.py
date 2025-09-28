from slugify import slugify

from src.exceptions import CategoryDoesNotExist, CategoryAlreadyExists
from src.schemas.category_schema import (
    CreateCategorySchema,
    CategorySchema,
    UpdateCategorySchema,
)
from src.uow import AbstractUnitOfWork


class CategoryService:
    def __init__(self, uow: AbstractUnitOfWork):
        """
        Service for handling operations related to post categories.

        Provides methods for creating, retrieving, updating, and deleting categories.

        :param uow: Unit of Work instance managing repositories and transactions.
        """
        self.uow = uow

    async def create_category(
        self, category_data: CreateCategorySchema
    ) -> CategorySchema:
        """
        Create a new category.

        Generates a slug from the category name, saves it in the repository,
        and returns the created category.

        :param category_data: Schema containing the category name.
        :return: Created category as a schema object.
        """
        slug = slugify(category_data.name)
        if await self.uow.category_repository.check_if_exists(slug):
            raise CategoryAlreadyExists
        await self.uow.category_repository.create_category(category_data.name, slug)
        await self.uow.commit()
        return CategorySchema(slug=slug, name=category_data.name)

    async def get_all_categories(self) -> list[CategorySchema]:
        """
        Retrieve all categories.

        :return: A list of category schema objects.
        """
        categories = await self.uow.category_repository.get_all_categories()
        return [CategorySchema.model_validate(category) for category in categories]

    async def update_category(
        self, slug: str, category_data: UpdateCategorySchema
    ) -> CategorySchema:
        """
        Update an existing category.

        :param slug: Unique identifier of the category to update.
        :param category_data: Schema containing fields to update (partial allowed).
        :return: Updated category as a schema object.
        :raises CategoryDoesNotExist: If the category with the given slug does not exist.
        """
        if not await self.uow.category_repository.check_if_exists(slug):
            raise CategoryDoesNotExist
        category_dict = category_data.model_dump(exclude_unset=True)
        updated_category = await self.uow.category_repository.update_category(
            slug, category_dict
        )
        category = CategorySchema.model_validate(updated_category)
        await self.uow.commit()
        return category

    async def delete_category(self, slug: str) -> None:
        """
        Delete a category by slug.

        :param slug: Unique identifier of the category to delete.
        :raises CategoryDoesNotExist: If the category with the given slug does not exist.
        """
        if not await self.uow.category_repository.check_if_exists(slug):
            raise CategoryDoesNotExist
        await self.uow.category_repository.delete_category(slug)
        await self.uow.commit()
