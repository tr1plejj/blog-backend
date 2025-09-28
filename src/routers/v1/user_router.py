from typing import Annotated

from fastapi import APIRouter, Depends, Body, Path, HTTPException

from src.auth import auth_admin_wrapper, auth_any_wrapper
from src.exceptions import OperationForYourself
from src.factories import get_user_service
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.user_schemas import UserSchema
from src.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserSchema)
async def get_user_me(payload: Annotated[PayloadSchema, Depends(auth_any_wrapper)]):
    """
    Get information about current user.

    Role: user/admin
    """
    return UserSchema.model_validate(payload)


@router.patch("/change_role/{user_id}")
async def change_user_role(
    payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
    user_id: Annotated[int, Path()],
    admin_flag: Annotated[bool, Body(embed=True)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> dict[str, bool]:
    """
    Change user role from user to admin or from admin to user. Can't change role of yourself.

    Role: admin

    Parameters:
    - **user_id**: id of user which you want to change role
    - **admin_flag**: flag, give an admin role to user or not
    """
    try:
        await user_service.change_user_role(payload, user_id, admin_flag)
        return {"success": True}
    except OperationForYourself:
        raise HTTPException(
            status_code=403, detail="You can't make/remove admin status for yourself"
        )
