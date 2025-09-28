from sqlalchemy import select, insert, ScalarResult, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import Post


class PostRepository:
    def __init__(self, session: AsyncSession):
        """
        Repository for handling database operations with Post models.

        :param session: AsyncSession to work with database.
        """
        self.session = session

    async def get_post(self, slug: str) -> Post | None:
        """
        Get post by slug.

        :param slug: Post's slug.
        :return: Post model or None.
        """
        query = select(Post).filter_by(slug=slug)
        post = await self.session.execute(query)
        return post.scalar()

    async def create_post(
        self, slug: str, title: str, description: str, category_slug: str
    ) -> None:
        """
        Create new post.

        :param slug: Post's slug.
        :param title: Post's title.
        :param description: Post's description.
        :param category_slug: Category slug for post.
        :return: None.
        """
        stmt = insert(Post).values(
            slug=slug, title=title, description=description, category_slug=category_slug
        )
        await self.session.execute(stmt)

    async def get_all_posts(self) -> ScalarResult[Post]:
        """
        Get all posts from database.

        :return: List of post models.
        """
        query = select(Post)
        posts = await self.session.execute(query)
        return posts.scalars()

    async def update_post(self, slug: str, post_dict: dict) -> Post:
        """
        Update post by slug and dict with values to update.

        :param slug: Post's slug.
        :param post_dict: Dict with values to update.
        :return: Updated post model.
        """
        stmt = update(Post).filter_by(slug=slug).values(**post_dict).returning(Post)
        updated_post = await self.session.execute(stmt)
        return updated_post.scalar()  # type: ignore

    async def delete_post(self, slug: str) -> None:
        """
        Delete post by slug.

        :param slug: Post's slug.
        :return: None.
        """
        stmt = delete(Post).filter_by(slug=slug)
        await self.session.execute(stmt)

    async def check_if_exists(self, slug: str) -> bool:
        """
        Check, if post with provided slug exists.

        :param slug: Post's slug.
        :return: True or False.
        """
        query = select(Post.slug).filter_by(slug=slug)
        slug = await self.session.execute(query)
        return bool(slug.scalar())

    async def get_posts_by_category(self, category_slug: str) -> ScalarResult[Post]:
        """
        Get all posts by category slug.

        :param category_slug: Category's slug.
        :return: List of post models.
        """
        query = select(Post).filter_by(category_slug=category_slug)
        posts = await self.session.execute(query)
        return posts.scalars()
