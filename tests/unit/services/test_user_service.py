import pytest
from unittest.mock import AsyncMock, MagicMock

from src.exceptions import (
    EmailHasAlreadyTaken,
    WrongCredentials,
    InvalidRefreshToken,
    OperationForYourself,
)
from src.infrastructure.database.models import User
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.user_schemas import UserAuthSchema
from src.services.user_service import UserService


@pytest.fixture
def mock_auth_service():
    auth_service = MagicMock()
    auth_service.hash_password = MagicMock(return_value="hashed_password")
    auth_service.authenticate_user = MagicMock(return_value=True)
    auth_service.encode_jwt_tokens = MagicMock(
        return_value=("access_token", "refresh_token")
    )
    auth_service.decode_refresh_token = MagicMock(return_value={"user_id": 1})
    auth_service.encode_access_token = MagicMock(return_value="new_access_token")
    return auth_service


@pytest.fixture
def user_service(mock_uow, mock_auth_service):
    service = UserService(mock_uow, mock_auth_service)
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

            self.user_repository.check_if_email_in_db = AsyncMock()
            self.user_repository.create_user = AsyncMock()
            self.user_repository.get_by_email = AsyncMock()
            self.user_repository.check_if_user_is_admin = AsyncMock()
            self.user_repository.get_by_id = AsyncMock()
            self.user_repository.change_user_role = AsyncMock()

            self.refresh_token_repository.check_if_user_exists = AsyncMock()
            self.refresh_token_repository.write_token_for_user = AsyncMock()
            self.refresh_token_repository.update_token_for_user = AsyncMock()
            self.refresh_token_repository.get_token_by_user_id = AsyncMock()

    return FakeUnitOfWork()


async def test_register_user_success(user_service, mock_uow):
    mock_uow.user_repository.check_if_email_in_db.return_value = False

    user_data = UserAuthSchema(email="test@example.com", password="password123")

    await user_service.register_user(user_data)

    mock_uow.user_repository.check_if_email_in_db.assert_called_once_with(
        "test@example.com"
    )
    user_service.auth_service.hash_password.assert_called_once_with("password123")
    mock_uow.user_repository.create_user.assert_called_once_with(
        "test@example.com", "hashed_password"
    )
    mock_uow.commit.assert_called_once()


async def test_register_user_email_already_taken(user_service, mock_uow):
    mock_uow.user_repository.check_if_email_in_db.return_value = True

    user_data = UserAuthSchema(email="existing@example.com", password="password123")

    with pytest.raises(EmailHasAlreadyTaken):
        await user_service.register_user(user_data)

    mock_uow.user_repository.check_if_email_in_db.assert_called_once_with(
        "existing@example.com"
    )
    assert not user_service.auth_service.hash_password.called
    assert not mock_uow.user_repository.create_user.called
    assert not mock_uow.commit.called


async def test_login_user_success_new_token(user_service, mock_uow, mock_auth_service):
    user = User(id=1, email="test@example.com", hashed_password="hashed_password")
    mock_uow.user_repository.get_by_email.return_value = user
    mock_uow.user_repository.check_if_user_is_admin.return_value = False
    mock_uow.refresh_token_repository.check_if_user_exists.return_value = False

    user_credentials = UserAuthSchema(email="test@example.com", password="password123")

    access_token, refresh_token = await user_service.login_user(user_credentials)

    assert access_token == "access_token"
    assert refresh_token == "refresh_token"
    mock_uow.user_repository.get_by_email.assert_called_once_with("test@example.com")
    mock_auth_service.authenticate_user.assert_called_once_with(
        "password123", "hashed_password"
    )
    mock_auth_service.encode_jwt_tokens.assert_called_once_with(
        1, "test@example.com", "user"
    )
    mock_uow.refresh_token_repository.check_if_user_exists.assert_called_once_with(1)
    mock_uow.refresh_token_repository.write_token_for_user.assert_called_once_with(
        1, "refresh_token"
    )
    mock_uow.commit.assert_called_once()


async def test_login_user_success_update_token(
    user_service, mock_uow, mock_auth_service
):
    user = User(id=1, email="test@example.com", hashed_password="hashed_password")
    mock_uow.user_repository.get_by_email.return_value = user
    mock_uow.user_repository.check_if_user_is_admin.return_value = True
    mock_uow.refresh_token_repository.check_if_user_exists.return_value = True

    user_credentials = UserAuthSchema(email="test@example.com", password="password123")

    access_token, refresh_token = await user_service.login_user(user_credentials)

    assert access_token == "access_token"
    assert refresh_token == "refresh_token"
    mock_uow.user_repository.get_by_email.assert_called_once_with("test@example.com")
    mock_auth_service.authenticate_user.assert_called_once_with(
        "password123", "hashed_password"
    )
    mock_auth_service.encode_jwt_tokens.assert_called_once_with(
        1, "test@example.com", "admin"
    )
    mock_uow.refresh_token_repository.check_if_user_exists.assert_called_once_with(1)
    mock_uow.refresh_token_repository.update_token_for_user.assert_called_once_with(
        1, "refresh_token"
    )
    mock_uow.commit.assert_called_once()


async def test_login_user_wrong_email(user_service, mock_uow):
    mock_uow.user_repository.get_by_email.return_value = None

    user_credentials = UserAuthSchema(email="wrong@example.com", password="password123")

    with pytest.raises(WrongCredentials):
        await user_service.login_user(user_credentials)

    mock_uow.user_repository.get_by_email.assert_called_once_with("wrong@example.com")
    assert not mock_uow.commit.called


async def test_login_user_wrong_password(user_service, mock_uow, mock_auth_service):
    user = User(id=1, email="test@example.com", hashed_password="hashed_password")
    mock_uow.user_repository.get_by_email.return_value = user
    mock_auth_service.authenticate_user.return_value = False

    user_credentials = UserAuthSchema(
        email="test@example.com", password="wrong_password"
    )

    with pytest.raises(WrongCredentials):
        await user_service.login_user(user_credentials)

    mock_uow.user_repository.get_by_email.assert_called_once_with("test@example.com")
    mock_auth_service.authenticate_user.assert_called_once_with(
        "wrong_password", "hashed_password"
    )
    assert not mock_uow.commit.called


async def test_refresh_user_access_token_success(
    user_service, mock_uow, mock_auth_service
):
    mock_uow.refresh_token_repository.get_token_by_user_id.return_value = (
        "refresh_token"
    )
    user = User(id=1, email="test@example.com", is_admin=False)
    mock_uow.user_repository.get_by_id.return_value = user

    result = await user_service.refresh_user_access_token("refresh_token")

    assert result == "new_access_token"
    mock_auth_service.decode_refresh_token.assert_called_once_with("refresh_token")
    mock_uow.refresh_token_repository.get_token_by_user_id.assert_called_once_with(1)
    mock_uow.user_repository.get_by_id.assert_called_once_with(1)
    mock_auth_service.encode_access_token.assert_called_once_with(
        1, "test@example.com", "user"
    )


async def test_refresh_user_access_token_invalid(
    user_service, mock_uow, mock_auth_service
):
    mock_uow.refresh_token_repository.get_token_by_user_id.return_value = (
        "different_token"
    )

    with pytest.raises(InvalidRefreshToken):
        await user_service.refresh_user_access_token("refresh_token")

    mock_auth_service.decode_refresh_token.assert_called_once_with("refresh_token")
    mock_uow.refresh_token_repository.get_token_by_user_id.assert_called_once_with(1)
    assert not mock_uow.user_repository.get_by_id.called
    assert not mock_auth_service.encode_access_token.called


async def test_change_user_role_success(user_service, mock_uow):
    payload = PayloadSchema(user_id=1, type="admin", email="admin@example.com")

    await user_service.change_user_role(payload, 2, True)

    mock_uow.user_repository.change_user_role.assert_called_once_with(2, True)
    mock_uow.commit.assert_called_once()


async def test_change_user_role_for_yourself(user_service, mock_uow):
    payload = PayloadSchema(user_id=1, type="admin", email="admin@example.com")

    with pytest.raises(OperationForYourself):
        await user_service.change_user_role(payload, 1, False)

    assert not mock_uow.user_repository.change_user_role.called
    assert not mock_uow.commit.called
