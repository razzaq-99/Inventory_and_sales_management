from datetime import datetime

from pydantic import BaseModel, Field


class SaleCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class SaleResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    cost_price: float
    total: float
    created_at: datetime

    model_config = {"from_attributes": True}
