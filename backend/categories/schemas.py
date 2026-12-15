from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1)
    description: str = ""


class CategoryUpdate(CategoryCreate):
    pass


class CategoryResponse(CategoryCreate):
    id: int
    model_config = {"from_attributes": True}
