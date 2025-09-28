import pytest
from sqlalchemy.exc import IntegrityError

from src.infrastructure.database.models import Post
from src.repositories.post_repository import PostRepository


@pytest.fixture
async def test_seed_categories(async_session) -> list:
    from src.infrastructure.database.models import Category

    categories = [
        Category(slug="tech", name="Tech"),
        Category(slug="life", name="Life"),
    ]
    async_session.add_all(categories)
    await async_session.commit()
    return categories


@pytest.fixture
async def test_seed_posts(async_session, test_seed_categories) -> list[Post]:
    posts = [
        Post(
            slug="first-post",
            title="First Post",
            description="First post description",
            category_slug="tech",
        ),
        Post(
            slug="second-post",
            title="Second Post",
            description="Second post description",
            category_slug="life",
        ),
    ]
    async_session.add_all(posts)
    await async_session.commit()
    return posts


@pytest.fixture
def post_repo(async_session) -> PostRepository:
    return PostRepository(async_session)


async def test_get_post_success(post_repo, test_seed_posts):
    post = await post_repo.get_post("first-post")
    assert post is not None
    assert post.slug == "first-post"
    assert post.title == "First Post"


async def test_get_post_not_found(post_repo, test_seed_posts):
    post = await post_repo.get_post("non-existent")
    assert post is None


async def test_create_post_success(post_repo, test_seed_categories):
    await post_repo.create_post(
        slug="new-post",
        title="New Post",
        description="New description",
        category_slug="tech",
    )

    is_exists = await post_repo.check_if_exists("new-post")
    assert is_exists is True


async def test_create_post_failed_duplicate_slug(post_repo, test_seed_posts):
    with pytest.raises(IntegrityError):
        await post_repo.create_post(
            slug="first-post",
            title="Duplicate Post",
            description="Duplicate description",
            category_slug="tech",
        )


async def test_create_post_failed_invalid_category(post_repo, test_seed_categories):
    with pytest.raises(IntegrityError):
        await post_repo.create_post(
            slug="new-post",
            title="New Post",
            description="New description",
            category_slug="invalid-category",
        )


async def test_get_all_posts(post_repo, test_seed_posts):
    posts = await post_repo.get_all_posts()
    assert posts is not None
    assert len(list(posts)) == len(test_seed_posts)


async def test_update_post_success(post_repo, test_seed_posts):
    updated_post = await post_repo.update_post(
        slug="first-post",
        post_dict={"title": "Updated Title", "description": "Updated description"},
    )

    assert updated_post is not None
    assert updated_post.title == "Updated Title"
    assert updated_post.description == "Updated description"


async def test_update_post_not_found(post_repo, test_seed_posts):
    updated_post = await post_repo.update_post(
        slug="non-existent", post_dict={"title": "Updated Title"}
    )

    assert updated_post is None


async def test_delete_post_success(post_repo, test_seed_posts):
    is_exists = await post_repo.check_if_exists("first-post")
    assert is_exists is True

    await post_repo.delete_post(slug="first-post")

    is_exists = await post_repo.check_if_exists("first-post")
    assert is_exists is False


async def test_check_if_exists_true(post_repo, test_seed_posts):
    is_exists = await post_repo.check_if_exists("first-post")
    assert is_exists is True


async def test_check_if_exists_false(post_repo, test_seed_posts):
    is_exists = await post_repo.check_if_exists("non-existent")
    assert is_exists is False


async def test_get_posts_by_category(post_repo, test_seed_posts):
    tech_posts = await post_repo.get_posts_by_category("tech")
    tech_posts_list = list(tech_posts)

    assert len(tech_posts_list) == 1
    assert tech_posts_list[0].slug == "first-post"
    assert tech_posts_list[0].category_slug == "tech"


async def test_get_posts_by_category_empty(post_repo, test_seed_posts):
    posts = await post_repo.get_posts_by_category("non-existent-category")
    assert len(list(posts)) == 0
