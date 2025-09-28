import pytest
from unittest.mock import AsyncMock

from src.exceptions import CategoryDoesNotExist, PostNotFound, PostAlreadyExists
from src.infrastructure.database.models import Post
from src.schemas.post_schema import CreatePostSchema, UpdatePostSchema
from src.services.post_service import PostService


@pytest.fixture
def post_service(mock_uow):
    service = PostService(mock_uow)
    return service


async def test_get_all_posts(post_service, mock_uow):
    mock_uow.post_repository.get_all_posts.return_value = [
        Post(
            slug="tech-1",
            title="Tech 1",
            description="hello tech",
            category_slug="tech",
        ),
        Post(
            slug="tech-2",
            title="Tech 2",
            description="hello tech",
            category_slug="tech",
        ),
    ]
    posts = await post_service.get_all_posts()
    assert len(posts) == 2
    assert posts[0].slug == "tech-1"
    assert posts[1].slug == "tech-2"
    mock_uow.post_repository.get_all_posts.assert_called_once()


async def test_create_post_success(post_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True
    mock_uow.post_repository.check_if_exists.return_value = False

    post_data = CreatePostSchema(
        title="New Post",
        description="New description",
        category_slug="tech"
    )

    result = await post_service.create_post(post_data)

    assert result.slug == "new-post"
    assert result.title == "New Post"
    assert result.description == "New description"
    assert result.category_slug == "tech"
    mock_uow.category_repository.check_if_exists.assert_called_once_with("tech")
    mock_uow.post_repository.check_if_exists.assert_called_once_with("new-post")
    mock_uow.post_repository.create_post.assert_called_once()
    mock_uow.commit.assert_called_once()


async def test_create_post_category_not_found(post_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = False

    post_data = CreatePostSchema(
        title="New Post",
        description="New description",
        category_slug="non-existent"
    )

    with pytest.raises(CategoryDoesNotExist):
        await post_service.create_post(post_data)

    mock_uow.category_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.post_repository.check_if_exists.called
    assert not mock_uow.post_repository.create_post.called
    assert not mock_uow.commit.called


async def test_create_post_already_exists(post_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True
    mock_uow.post_repository.check_if_exists.return_value = True

    post_data = CreatePostSchema(
        title="Existing Post",
        description="Existing description",
        category_slug="tech"
    )

    with pytest.raises(PostAlreadyExists):
        await post_service.create_post(post_data)

    mock_uow.category_repository.check_if_exists.assert_called_once_with("tech")
    mock_uow.post_repository.check_if_exists.assert_called_once_with("existing-post")
    assert not mock_uow.post_repository.create_post.called
    assert not mock_uow.commit.called


async def test_get_post_by_slug_success(post_service, mock_uow):
    mock_post = Post(
        slug="test-post",
        title="Test Post",
        description="Test description",
        category_slug="tech"
    )
    mock_uow.post_repository.get_post.return_value = mock_post

    result = await post_service.get_post_by_slug("test-post")

    assert result.slug == "test-post"
    assert result.title == "Test Post"
    assert result.description == "Test description"
    mock_uow.post_repository.get_post.assert_called_once_with("test-post")


async def test_get_post_by_slug_not_found(post_service, mock_uow):
    mock_uow.post_repository.get_post.return_value = None

    with pytest.raises(PostNotFound):
        await post_service.get_post_by_slug("non-existent")

    mock_uow.post_repository.get_post.assert_called_once_with("non-existent")


async def test_update_post_success(post_service, mock_uow):
    mock_uow.post_repository.check_if_exists.return_value = True
    mock_uow.category_repository.check_if_exists.return_value = True

    updated_post = Post(
        slug="test-post",
        title="Updated Title",
        description="Updated description",
        category_slug="tech"
    )
    mock_uow.post_repository.update_post.return_value = updated_post

    post_data = UpdatePostSchema(
        title="Updated Title",
        description="Updated description"
    )

    result = await post_service.update_post("test-post", post_data)

    assert result.title == "Updated Title"
    assert result.description == "Updated description"
    mock_uow.post_repository.check_if_exists.assert_called_once_with("test-post")
    mock_uow.category_repository.check_if_exists.assert_called_once_with(None)
    mock_uow.post_repository.update_post.assert_called_once()
    mock_uow.commit.assert_called_once()


async def test_update_post_not_found(post_service, mock_uow):
    mock_uow.post_repository.check_if_exists.return_value = False

    post_data = UpdatePostSchema(title="Updated Title")

    with pytest.raises(PostNotFound):
        await post_service.update_post("non-existent", post_data)

    mock_uow.post_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.category_repository.check_if_exists.called
    assert not mock_uow.post_repository.update_post.called
    assert not mock_uow.commit.called


async def test_update_post_category_not_found(post_service, mock_uow):
    mock_uow.post_repository.check_if_exists.return_value = True
    mock_uow.category_repository.check_if_exists.return_value = False

    post_data = UpdatePostSchema(category_slug="non-existent")

    with pytest.raises(CategoryDoesNotExist):
        await post_service.update_post("test-post", post_data)

    mock_uow.post_repository.check_if_exists.assert_called_once_with("test-post")
    mock_uow.category_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.post_repository.update_post.called
    assert not mock_uow.commit.called


async def test_delete_post_by_slug_success(post_service, mock_uow):
    mock_uow.post_repository.check_if_exists.return_value = True

    await post_service.delete_post_by_slug("test-post")

    mock_uow.post_repository.check_if_exists.assert_called_once_with("test-post")
    mock_uow.post_repository.delete_post.assert_called_once_with("test-post")
    mock_uow.commit.assert_called_once()


async def test_delete_post_by_slug_not_found(post_service, mock_uow):
    mock_uow.post_repository.check_if_exists.return_value = False

    with pytest.raises(PostNotFound):
        await post_service.delete_post_by_slug("non-existent")

    mock_uow.post_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.post_repository.delete_post.called
    assert not mock_uow.commit.called


async def test_get_posts_by_category_success(post_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True
    mock_uow.post_repository.get_posts_by_category.return_value = [
        Post(
            slug="tech-1",
            title="Tech 1",
            description="hello tech",
            category_slug="tech",
        ),
        Post(
            slug="tech-2",
            title="Tech 2",
            description="hello tech",
            category_slug="tech",
        ),
    ]

    result = await post_service.get_posts_by_category("tech")

    assert len(result) == 2
    assert result[0].slug == "tech-1"
    assert result[1].slug == "tech-2"
    mock_uow.category_repository.check_if_exists.assert_called_once_with("tech")
    mock_uow.post_repository.get_posts_by_category.assert_called_once_with("tech")


async def test_get_posts_by_category_not_found(post_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = False

    with pytest.raises(CategoryDoesNotExist):
        await post_service.get_posts_by_category("non-existent")

    mock_uow.category_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.post_repository.get_posts_by_category.called