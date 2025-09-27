from sqlalchemy import select, insert, ScalarResult, update, delete

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def check_if_exists(self, slug: str) -> bool:
        query = select(Category.slug).filter_by(slug=slug)
        return bool(await self.session.execute(query))

    async def create_category(self, name: str, slug: str) -> None:
        stmt = insert(Category).values(slug=slug, name=name)
        await self.session.execute(stmt)

    async def get_all_categories(self) -> ScalarResult[Category]:
        query = select(Category)
        categories = await self.session.execute(query)
        return categories.scalars()

    async def update_category(self, slug: str, category_dict: dict) -> Category:
        stmt = (
            update(Category)
            .filter_by(slug=slug)
            .values(**category_dict)
            .returning(Category)
        )
        updated_category = await self.session.execute(stmt)
        return updated_category.scalar()  # type: ignore

    async def delete_category(self, slug: str) -> None:
        stmt = delete(Category).filter_by(slug=slug)
        await self.session.execute(stmt)
