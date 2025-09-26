from typing import Annotated

from fastapi import APIRouter, Depends, Body, Path, HTTPException

from src.auth import auth_user_wrapper, auth_admin_wrapper
from src.exceptions import OperationForYourself
from src.factories import get_user_service
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.user_schemas import UserSchema
from src.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserSchema)
async def get_user_me(payload: Annotated[PayloadSchema, Depends(auth_user_wrapper)]):
    return UserSchema.model_validate(payload)


@router.post("/change_role/{user_id}")
async def change_user_role(
        payload: Annotated[PayloadSchema, Depends(auth_admin_wrapper)],
        user_id: Annotated[int, Path()],
        admin_flag: Annotated[bool, Body(embed=True)],
        user_service: Annotated[UserService, Depends(get_user_service)]
) -> dict[str, bool]:
    try:
        await user_service.change_user_role(payload, user_id, admin_flag)
        return {"success": True}
    except OperationForYourself:
        raise HTTPException(
            status_code=403, detail="You can't make/remove admin status for yourself"
        )