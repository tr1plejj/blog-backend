from sqlalchemy import select, insert, ScalarResult, update, delete

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        """
        Repository for handling database operations with Category models.

        :param session: AsyncSession to work with database.
        """
        self.session = session

    async def check_if_exists(self, slug: str) -> bool:
        """
        Check, if category with provided slug exists.

        :param slug: Category's slug.
        :return: True or False.
        """
        query = select(Category.slug).filter_by(slug=slug)
        slug = await self.session.execute(query)
        return bool(slug.scalar())

    async def create_category(self, name: str, slug: str) -> None:
        """
        Create new category.

        :param name: Name for category.
        :param slug: Slug for category.
        :return: None.
        """
        stmt = insert(Category).values(slug=slug, name=name)
        await self.session.execute(stmt)

    async def get_all_categories(self) -> ScalarResult[Category]:
        """
        Get all categories from database.

        :return: List models of all categories.
        """
        query = select(Category)
        categories = await self.session.execute(query)
        return categories.scalars()

    async def update_category(self, slug: str, category_dict: dict) -> Category:
        """
        Update category with provided slug and dict with values to update.

        :param slug: Category's slug.
        :param category_dict: Category's data to update.
        :return: Updated category model.
        """
        stmt = (
            update(Category)
            .filter_by(slug=slug)
            .values(**category_dict)
            .returning(Category)
        )
        updated_category = await self.session.execute(stmt)
        return updated_category.scalar()  # type: ignore

    async def delete_category(self, slug: str) -> None:
        """
        Delete category by provided slug.

        :param slug: Category's slug.
        :return: None.
        """
        stmt = delete(Category).filter_by(slug=slug)
        await self.session.execute(stmt)
