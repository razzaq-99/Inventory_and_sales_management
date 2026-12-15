from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    selling_price: float = Field(ge=0)
    cost_price: float = Field(ge=0)
    reorder_level: int = Field(default=0, ge=0)
    category_id: int
    supplier_id: int

    model_config = {"extra": "forbid"}


class ProductUpdate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    selling_price: float = Field(ge=0)
    cost_price: float = Field(ge=0)
    reorder_level: int = Field(default=0, ge=0)
    category_id: int
    supplier_id: int


class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    selling_price: float
    cost_price: float
    quantity: int
    reorder_level: int
    category_id: int
    supplier_id: int

    model_config = {"from_attributes": True}
