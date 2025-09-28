# type: ignore

import asyncio

from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine

from src.infrastructure.database.models import Base, User, Category, Post
from src.settings import settings

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def create_tables(engine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def seed_data(engine):
    async_session = async_sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )
    async with async_session() as session:
        user1 = User(
            email="user@example.com",
            hashed_password=pwd_ctx.hash("password123"),
            is_admin=False,
        )
        user2 = User(
            email="admin@example.com",
            hashed_password=pwd_ctx.hash("admin123"),
            is_admin=True,
        )
        cat1 = Category(slug="tech", name="Tech")
        cat2 = Category(slug="life", name="Life")
        post1 = Post(
            slug="tech-post-1",
            title="Tech Post 1",
            description="<p>Первый пост в категории Tech</p>",
            category_slug="tech",
        )
        post2 = Post(
            slug="tech-post-2",
            title="Tech Post 2",
            description="<p>Второй пост в категории Tech</p>",
            category_slug="tech",
        )
        post3 = Post(
            slug="life-post-1",
            title="Life Post 1",
            description="<p>Первый пост в категории Life</p>",
            category_slug="life",
        )
        post4 = Post(
            slug="life-post-2",
            title="Life Post 2",
            description="<p>Второй пост в категории Life</p>",
            category_slug="life",
        )
        session.add_all([user1, user2, cat1, cat2, post1, post2, post3, post4])
        await session.commit()


async def main():
    engine = create_async_engine(settings.database_url, echo=False)
    await create_tables(engine)
    await seed_data(engine)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
