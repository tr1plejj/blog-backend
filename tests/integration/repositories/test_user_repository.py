import pytest
from sqlalchemy.exc import IntegrityError

from src.infrastructure.database.models import User
from src.repositories.user_repository import UserRepository


@pytest.fixture
async def test_seed_users(async_session) -> list[User]:
    users = [
        User(
            email="user1@example.com",
            hashed_password="hashed_password_1",
            is_admin=False,
        ),
        User(
            email="admin@example.com",
            hashed_password="hashed_password_2",
            is_admin=True,
        ),
    ]
    async_session.add_all(users)
    await async_session.commit()
    return users


@pytest.fixture
def user_repo(async_session) -> UserRepository:
    return UserRepository(async_session)


async def test_get_by_id_success(user_repo, test_seed_users):
    user = await user_repo.get_by_id(1)
    assert user is not None
    assert user.email == "user1@example.com"


async def test_get_by_id_not_found(user_repo, test_seed_users):
    user = await user_repo.get_by_id(999)
    assert user is None


async def test_create_user_success(user_repo):
    await user_repo.create_user(
        email="newuser@example.com", hashed_password="new_hashed_password"
    )

    exists = await user_repo.check_if_email_in_db("newuser@example.com")
    assert exists is True


async def test_create_user_duplicate_email(user_repo, test_seed_users):
    with pytest.raises(IntegrityError):
        await user_repo.create_user(
            email="user1@example.com", hashed_password="another_password"
        )


async def test_check_if_email_in_db_true(user_repo, test_seed_users):
    exists = await user_repo.check_if_email_in_db("user1@example.com")
    assert exists is True


async def test_check_if_email_in_db_false(user_repo, test_seed_users):
    exists = await user_repo.check_if_email_in_db("nonexistent@example.com")
    assert exists is False


async def test_get_by_email_success(user_repo, test_seed_users):
    user = await user_repo.get_by_email("user1@example.com")
    assert user is not None
    assert user.email == "user1@example.com"


async def test_get_by_email_not_found(user_repo, test_seed_users):
    user = await user_repo.get_by_email("nonexistent@example.com")
    assert user is None


async def test_check_if_user_is_admin_true(user_repo, test_seed_users):
    admin_user = next(user for user in test_seed_users if user.is_admin)
    is_admin = await user_repo.check_if_user_is_admin(admin_user.id)
    assert is_admin is True


async def test_check_if_user_is_admin_false(user_repo, test_seed_users):
    regular_user = next(user for user in test_seed_users if not user.is_admin)
    is_admin = await user_repo.check_if_user_is_admin(regular_user.id)
    assert is_admin is False


async def test_change_user_role_to_admin(user_repo, test_seed_users):
    regular_user = next(user for user in test_seed_users if not user.is_admin)

    await user_repo.change_user_role(regular_user.id, True)

    is_admin = await user_repo.check_if_user_is_admin(regular_user.id)
    assert is_admin is True


async def test_change_user_role_to_regular(user_repo, test_seed_users):
    admin_user = next(user for user in test_seed_users if user.is_admin)

    await user_repo.change_user_role(admin_user.id, False)

    is_admin = await user_repo.check_if_user_is_admin(admin_user.id)
    assert is_admin is False
