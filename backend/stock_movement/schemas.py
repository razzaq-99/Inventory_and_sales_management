from datetime import datetime

from pydantic import BaseModel, Field


class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: str = Field(pattern="^(IN|OUT|ADJUST)$")
    quantity: int
    note: str = Field(min_length=1)


class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    movement_type: str
    quantity: int
    note: str
    stock_after: int
    created_at: datetime

    model_config = {"from_attributes": True}
