import pytest
from sqlalchemy.exc import IntegrityError

from src.infrastructure.database.models import Category
from src.repositories.category_repository import CategoryRepository


@pytest.fixture
async def test_seed_categories(async_session) -> list[Category]:
    categories = [
        Category(slug="tech", name="Tech"),
        Category(slug="life", name="Life"),
    ]
    async_session.add_all(categories)
    await async_session.commit()
    return categories


@pytest.fixture
def category_repo(async_session) -> CategoryRepository:
    return CategoryRepository(async_session)


async def test_check_if_exists_true(category_repo, test_seed_categories):
    is_exists = await category_repo.check_if_exists("tech")
    assert is_exists is True


async def test_check_if_exists_false(category_repo, test_seed_categories):
    is_exists = await category_repo.check_if_exists("tech2")
    assert is_exists is False


async def test_create_category_success(category_repo):
    await category_repo.create_category(name="Sport", slug="sport")
    is_exists = await category_repo.check_if_exists("sport")
    assert is_exists is True


async def test_create_category_failed(category_repo, test_seed_categories):
    with pytest.raises(IntegrityError):
        await category_repo.create_category(name="Tech", slug="tech")


async def test_get_all_categories(category_repo, test_seed_categories):
    categories = await category_repo.get_all_categories()
    assert categories is not None
    assert len(list(categories)) == len(test_seed_categories)


async def test_update_category(category_repo, test_seed_categories):
    updated_category = await category_repo.update_category(
        slug="tech", category_dict={"name": "Updated category"}
    )
    assert updated_category is not None
    assert updated_category.name == "Updated category"


async def test_delete_category(category_repo, test_seed_categories):
    is_exist = await category_repo.check_if_exists("tech")
    assert is_exist is True
    await category_repo.delete_category(slug="tech")
    is_exist = await category_repo.check_if_exists("tech")
    assert is_exist is False
