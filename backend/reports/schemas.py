from pydantic import BaseModel


class TimePoint(BaseModel):
    date: str
    revenue: float
    units_sold: int


class TopProduct(BaseModel):
    product_id: int
    name: str
    quantity_sold: int
    revenue: float


class TopCategory(BaseModel):
    name: str
    units_sold: int
    revenue: float


class InventoryValue(BaseModel):
    status: str
    value: float


class DashboardResponse(BaseModel):
    revenue: float
    profit: float
    sales_count: int
    low_stock_count: int
    stock_health_percent: float
    sales_over_time: list[TimePoint]
    top_products: list[TopProduct]
    top_categories: list[TopCategory]
    inventory_valuation: list[InventoryValue]
