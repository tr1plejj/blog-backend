from sqlalchemy import select, insert, ScalarResult, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import Post


class PostRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_post(self, slug: str) -> Post | None:
        query = select(Post).filter_by(slug=slug)
        post = await self.session.execute(query)
        return post.scalar()

    async def create_post(
        self, slug: str, title: str, description: str, category_slug: str
    ) -> None:
        stmt = insert(Post).values(
            slug=slug, title=title, description=description, category_slug=category_slug
        )
        await self.session.execute(stmt)

    async def get_all_posts(self) -> ScalarResult[Post]:
        query = select(Post)
        posts = await self.session.execute(query)
        return posts.scalars()

    async def update_post(self, slug: str, post_dict: dict) -> Post:
        stmt = update(Post).filter_by(slug=slug).values(**post_dict).returning(Post)
        updated_post = await self.session.execute(stmt)
        return updated_post.scalar()  # type: ignore

    async def delete_post(self, slug: str):
        stmt = delete(Post).filter_by(slug=slug)
        await self.session.execute(stmt)

    async def check_if_exists(self, slug: str) -> bool:
        query = select(Post.slug).filter_by(slug=slug)
        return bool(await self.session.execute(query))

    async def get_posts_by_category(self, category_slug: str) -> ScalarResult[Post]:
        query = select(Post).filter_by(category_slug=category_slug)
        posts = await self.session.execute(query)
        return posts.scalars()
