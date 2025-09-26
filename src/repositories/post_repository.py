from sqlalchemy.ext.asyncio import AsyncSession


class PostRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_post(self, post_id: int):
        pass

    async def create_post(self, **kwargs):
        pass
