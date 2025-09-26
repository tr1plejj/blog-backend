from pydantic import BaseModel, EmailStr


class UserSchema(BaseModel):
    user_id: int
    email: EmailStr
    type: str

    class Config:
        from_attributes = True


class UserAuthSchema(BaseModel):
    email: EmailStr
    password: str
