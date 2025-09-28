from src.schemas.base import BaseSanitizeModel


class CreatePostSchema(BaseSanitizeModel):
    title: str
    description: str
    category_slug: str


class UpdatePostSchema(BaseSanitizeModel):
    title: str | None = None
    description: str | None = None
    category_slug: str | None = None


class PostSchema(BaseSanitizeModel):
    title: str
    slug: str
    category_slug: str

    class Config:
        from_attributes = True


class DetailedPostSchema(PostSchema):
    description: str
