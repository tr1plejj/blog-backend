from src.schemas.base import BaseSanitizeModel


class CreateCategorySchema(BaseSanitizeModel):
    name: str


class UpdateCategorySchema(BaseSanitizeModel):
    name: str | None = None


class CategorySchema(BaseSanitizeModel):
    slug: str
    name: str

    class Config:
        from_attributes = True
