from slugify import slugify

from src.exceptions import CategoryDoesNotExist, PostNotFound
from src.schemas.post_schema import (
    CreatePostSchema,
    PostSchema,
    DetailedPostSchema,
    UpdatePostSchema,
)
from src.uow import AbstractUnitOfWork


class PostService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    async def create_post(self, post_data: CreatePostSchema) -> DetailedPostSchema:
        if not await self.uow.category_repository.check_if_exists(
            post_data.category_slug
        ):
            raise CategoryDoesNotExist
        slug = slugify(post_data.title)
        await self.uow.post_repository.create_post(
            slug=slug,
            title=post_data.title,
            description=post_data.description,
            category_slug=post_data.category_slug,
        )
        await self.uow.commit()
        return DetailedPostSchema(
            slug=slug,
            title=post_data.title,
            description=post_data.description,
            category_slug=post_data.category_slug,
        )

    async def get_all_posts(self) -> list[PostSchema]:
        posts = await self.uow.post_repository.get_all_posts()
        return [PostSchema.model_validate(post) for post in posts]

    async def get_post_by_slug(self, slug: str) -> DetailedPostSchema:
        post = await self.uow.post_repository.get_post(slug)
        if not post:
            raise PostNotFound
        return DetailedPostSchema.model_validate(post)

    async def update_post(
        self, slug: str, post_data: UpdatePostSchema
    ) -> DetailedPostSchema:
        post = await self.uow.post_repository.get_post(slug)
        if not post:
            raise PostNotFound
        post_dict = post_data.model_dump(exclude_unset=True)
        updated_post = await self.uow.post_repository.update_post(slug, post_dict)
        await self.uow.commit()
        return DetailedPostSchema.model_validate(updated_post)

    async def delete_post_by_slug(self, slug: str) -> None:
        if not self.uow.post_repository.check_if_exists(slug):
            raise PostNotFound
        await self.uow.post_repository.delete_post(slug)
        await self.uow.commit()

    async def get_posts_by_category(self, category_slug: str) -> list[PostSchema]:
        if not self.uow.category_repository.check_if_exists(category_slug):
            raise CategoryDoesNotExist
        posts = await self.uow.post_repository.get_posts_by_category(category_slug)
        return [PostSchema.model_validate(post) for post in posts]
