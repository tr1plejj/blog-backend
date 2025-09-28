from slugify import slugify

from src.exceptions import CategoryDoesNotExist, PostNotFound, PostAlreadyExists
from src.schemas.post_schema import (
    CreatePostSchema,
    PostSchema,
    DetailedPostSchema,
    UpdatePostSchema,
)
from src.uow import AbstractUnitOfWork


class PostService:
    def __init__(self, uow: AbstractUnitOfWork):
        """
        Service for handling operations related to posts.

        Provides methods for creating, retrieving, updating, and deleting posts,
        as well as fetching posts by category.

        :param uow: Unit of Work instance managing repositories and transactions.
        """
        self.uow = uow

    async def create_post(self, post_data: CreatePostSchema) -> DetailedPostSchema:
        """
        Create a new post.

        Generates a slug from the post title, validates category existence,
        saves the post in the repository, and returns the created post.

        :param post_data: Schema containing post details (title, description, category_slug).
        :return: Created post as a detailed schema object.
        :raises CategoryDoesNotExist: If the provided category does not exist.
        """
        if not await self.uow.category_repository.check_if_exists(
            post_data.category_slug
        ):
            raise CategoryDoesNotExist
        slug = slugify(post_data.title)
        if await self.uow.post_repository.check_if_exists(slug):
            raise PostAlreadyExists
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
        """
        Retrieve all posts.

        :return: A list of post schema objects.
        """
        posts = await self.uow.post_repository.get_all_posts()
        return [PostSchema.model_validate(post) for post in posts]

    async def get_post_by_slug(self, slug: str) -> DetailedPostSchema:
        """
        Retrieve a single post by its slug.

        :param slug: Unique identifier of the post.
        :return: Post as a detailed schema object.
        :raises PostNotFound: If no post with the given slug exists.
        """
        post = await self.uow.post_repository.get_post(slug)
        if not post:
            raise PostNotFound
        return DetailedPostSchema.model_validate(post)

    async def update_post(
        self, slug: str, post_data: UpdatePostSchema
    ) -> DetailedPostSchema:
        """
        Update an existing post.

        Validates post existence and category existence, applies updates,
        and returns the updated post.

        :param slug: Unique identifier of the post to update.
        :param post_data: Schema containing fields to update (partial allowed).
        :return: Updated post as a detailed schema object.
        :raises PostNotFound: If the post does not exist.
        :raises CategoryDoesNotExist: If the provided category does not exist.
        """
        if not await self.uow.post_repository.check_if_exists(slug):
            raise PostNotFound
        if (
            post_data.category_slug
            and not await self.uow.category_repository.check_if_exists(
                post_data.category_slug
            )
        ):
            raise CategoryDoesNotExist
        post_dict = post_data.model_dump(exclude_unset=True)
        updated_post = await self.uow.post_repository.update_post(slug, post_dict)
        post = DetailedPostSchema.model_validate(updated_post)
        await self.uow.commit()
        return post

    async def delete_post_by_slug(self, slug: str) -> None:
        """
        Delete a post by its slug.

        :param slug: Unique identifier of the post to delete.
        :raises PostNotFound: If no post with the given slug exists.
        """
        if not await self.uow.post_repository.check_if_exists(slug):
            raise PostNotFound
        await self.uow.post_repository.delete_post(slug)
        await self.uow.commit()

    async def get_posts_by_category(self, category_slug: str) -> list[PostSchema]:
        """
        Retrieve all posts belonging to a specific category.

        :param category_slug: Unique identifier of the category.
        :return: A list of post schema objects for the given category.
        :raises CategoryDoesNotExist: If the category does not exist.
        """
        if not await self.uow.category_repository.check_if_exists(category_slug):
            raise CategoryDoesNotExist
        posts = await self.uow.post_repository.get_posts_by_category(category_slug)
        return [PostSchema.model_validate(post) for post in posts]
