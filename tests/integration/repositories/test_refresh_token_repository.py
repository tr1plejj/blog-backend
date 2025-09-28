import pytest
from sqlalchemy.exc import IntegrityError

from src.infrastructure.database.models import RefreshToken, User
from src.repositories.refresh_token_repository import RefreshTokenRepository


@pytest.fixture
async def test_seed_users(async_session) -> list[User]:
    users = [
        User(id=1, email="user1@example.com", hashed_password="hashed_password_1"),
        User(id=2, email="user2@example.com", hashed_password="hashed_password_2"),
        User(id=3, email="user3@example.com", hashed_password="hashed_password_3"),
    ]
    async_session.add_all(users)
    await async_session.commit()
    return users


@pytest.fixture
async def test_seed_tokens(async_session, test_seed_users) -> list[RefreshToken]:
    tokens = [
        RefreshToken(user_id=1, refresh_token="token1"),
        RefreshToken(user_id=2, refresh_token="token2"),
    ]
    async_session.add_all(tokens)
    await async_session.commit()
    return tokens


@pytest.fixture
def refresh_token_repo(async_session) -> RefreshTokenRepository:
    return RefreshTokenRepository(async_session)


async def test_get_token_by_user_id_success(refresh_token_repo, test_seed_tokens):
    token = await refresh_token_repo.get_token_by_user_id(1)
    assert token == "token1"


async def test_get_token_by_user_id_not_found(refresh_token_repo, test_seed_tokens):
    token = await refresh_token_repo.get_token_by_user_id(999)
    assert token is None


async def test_write_token_for_user_success(refresh_token_repo, test_seed_users):
    await refresh_token_repo.write_token_for_user(3, "new_token")

    exists = await refresh_token_repo.check_if_user_exists(3)
    assert exists is True

    token = await refresh_token_repo.get_token_by_user_id(3)
    assert token == "new_token"


async def test_write_token_for_user_duplicate(refresh_token_repo, test_seed_tokens):
    with pytest.raises(IntegrityError):
        await refresh_token_repo.write_token_for_user(1, "duplicate_token")


async def test_check_if_user_exists_true(refresh_token_repo, test_seed_tokens):
    exists = await refresh_token_repo.check_if_user_exists(1)
    assert exists is True


async def test_check_if_user_exists_false(refresh_token_repo, test_seed_tokens):
    exists = await refresh_token_repo.check_if_user_exists(999)
    assert exists is False


async def test_update_token_for_user_success(refresh_token_repo, test_seed_tokens):
    await refresh_token_repo.update_token_for_user(1, "updated_token")

    token = await refresh_token_repo.get_token_by_user_id(1)
    assert token == "updated_token"


async def test_update_token_for_user_not_found(refresh_token_repo, test_seed_tokens):
    await refresh_token_repo.update_token_for_user(999, "new_token")

    token = await refresh_token_repo.get_token_by_user_id(999)
    assert token is None
