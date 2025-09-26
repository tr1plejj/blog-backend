from pydantic import BaseModel


class CreatePostSchema(BaseModel):
    title: str
    description: str
    category_slug: str


class UpdatePostSchema(BaseModel):
    title: str | None = None
    description: str | None = None
    category_slug: str | None = None


class PostSchema(BaseModel):
    title: str
    slug: str
    category_slug: str

    class Config:
        from_attributes = True


class DetailedPostSchema(PostSchema):
    description: str
