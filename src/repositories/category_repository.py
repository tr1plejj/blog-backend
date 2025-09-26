from sqlalchemy.ext.asyncio import AsyncSession


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_category(self, category_id: int):
        pass

    async def create_category(self, **kwargs):
        pass
