from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_category(self, slug: str) -> Category | None:
        query = select(Category).filter_by(slug=slug)
        category = await self.session.execute(query)
        return category.scalar()

    async def check_if_exists(self, slug: str) -> bool:
        query = select(Category.slug).filter_by(slug=slug)
        return bool(await self.session.execute(query))

    async def create_category(self, **kwargs):
        pass
