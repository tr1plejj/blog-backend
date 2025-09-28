import pytest
from unittest.mock import AsyncMock, MagicMock

from src.exceptions import CategoryDoesNotExist, CategoryAlreadyExists
from src.infrastructure.database.models import Category
from src.schemas.category_schema import CreateCategorySchema, UpdateCategorySchema
from src.services.category_service import CategoryService


@pytest.fixture
def category_service(mock_uow):
    service = CategoryService(mock_uow)
    return service


@pytest.fixture
async def mock_uow():
    class FakeUnitOfWork:
        def __init__(self):
            self.user_repository = MagicMock()
            self.refresh_token_repository = MagicMock()
            self.post_repository = MagicMock()
            self.category_repository = MagicMock()
            self.commit = AsyncMock()
            self.rollback = AsyncMock()

            self.category_repository.check_if_exists = AsyncMock()
            self.category_repository.create_category = AsyncMock()
            self.category_repository.get_all_categories = AsyncMock()
            self.category_repository.update_category = AsyncMock()
            self.category_repository.delete_category = AsyncMock()

    return FakeUnitOfWork()


async def test_create_category_success(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = False

    category_data = CreateCategorySchema(name="Technology")

    result = await category_service.create_category(category_data)

    assert result.slug == "technology"
    assert result.name == "Technology"
    mock_uow.category_repository.check_if_exists.assert_called_once_with("technology")
    mock_uow.category_repository.create_category.assert_called_once_with(
        "Technology", "technology"
    )
    mock_uow.commit.assert_called_once()


async def test_create_category_already_exists(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True

    category_data = CreateCategorySchema(name="Technology")

    with pytest.raises(CategoryAlreadyExists):
        await category_service.create_category(category_data)

    mock_uow.category_repository.check_if_exists.assert_called_once_with("technology")
    assert not mock_uow.category_repository.create_category.called
    assert not mock_uow.commit.called


async def test_get_all_categories(category_service, mock_uow):
    mock_categories = [
        Category(slug="tech", name="Tech"),
        Category(slug="life", name="Life"),
    ]
    mock_uow.category_repository.get_all_categories.return_value = mock_categories

    result = await category_service.get_all_categories()

    assert len(result) == 2
    assert result[0].slug == "tech"
    assert result[0].name == "Tech"
    assert result[1].slug == "life"
    assert result[1].name == "Life"
    mock_uow.category_repository.get_all_categories.assert_called_once()


async def test_update_category_success(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True

    updated_category = Category(slug="tech", name="Updated Tech")
    mock_uow.category_repository.update_category.return_value = updated_category

    category_data = UpdateCategorySchema(name="Updated Tech")

    result = await category_service.update_category("tech", category_data)

    assert result.slug == "tech"
    assert result.name == "Updated Tech"
    mock_uow.category_repository.check_if_exists.assert_called_once_with("tech")
    mock_uow.category_repository.update_category.assert_called_once()
    mock_uow.commit.assert_called_once()


async def test_update_category_not_found(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = False

    category_data = UpdateCategorySchema(name="Updated Tech")

    with pytest.raises(CategoryDoesNotExist):
        await category_service.update_category("non-existent", category_data)

    mock_uow.category_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.category_repository.update_category.called
    assert not mock_uow.commit.called


async def test_delete_category_success(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = True

    await category_service.delete_category("tech")

    mock_uow.category_repository.check_if_exists.assert_called_once_with("tech")
    mock_uow.category_repository.delete_category.assert_called_once_with("tech")
    mock_uow.commit.assert_called_once()


async def test_delete_category_not_found(category_service, mock_uow):
    mock_uow.category_repository.check_if_exists.return_value = False

    with pytest.raises(CategoryDoesNotExist):
        await category_service.delete_category("non-existent")

    mock_uow.category_repository.check_if_exists.assert_called_once_with("non-existent")
    assert not mock_uow.category_repository.delete_category.called
    assert not mock_uow.commit.called
