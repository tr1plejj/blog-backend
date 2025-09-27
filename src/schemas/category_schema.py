from pydantic import BaseModel


class CreateCategorySchema(BaseModel):
    name: str


class UpdateCategorySchema(BaseModel):
    name: str | None = None


class CategorySchema(BaseModel):
    slug: str
    name: str

    class Config:
        from_attributes = True
