from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Body

from src.exceptions import EmailHasAlreadyTaken, WrongCredentials, InvalidRefreshToken
from src.factories import get_user_service
from src.schemas.user_schemas import UserAuthSchema
from src.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
async def register_user(
    user: UserAuthSchema,
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> dict[str, bool]:
    """
    Register a new user (email + password)

    Role: public

    Parameters
    - **user**: UserAuthSchema
    """
    try:
        await user_service.register_user(user)
        return {"success": True}
    except EmailHasAlreadyTaken:
        raise HTTPException(
            status_code=403, detail="Email already is in use, choose another one"
        )


@router.post("/login")
async def login_user(
    user_credentials: UserAuthSchema,
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> dict[str, str]:
    """
    Login user with provided email and password. Get **access_token** and **refresh_token** after login.

    Role: public

    Parameters:
    - **user_credentials**: UserAuthSchema with provided data
    """
    try:
        access_token, refresh_token = await user_service.login_user(user_credentials)
        return {"access_token": access_token, "refresh_token": refresh_token}
    except WrongCredentials:
        raise HTTPException(status_code=403, detail="Wrong credentials")


@router.post("/refresh")
async def refresh_access_token(
    refresh_token: Annotated[str, Body(embed=True)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> dict[str, str]:
    """
    Get new **access_token** by **refresh_token**

    Role: public

    Parameters:
    - **refresh_token**: Refresh token in string format
    """
    try:
        new_access_token = await user_service.refresh_user_access_token(refresh_token)
        return {"access_token": new_access_token}
    except InvalidRefreshToken:
        raise HTTPException(status_code=403, detail="Invalid refresh token")
