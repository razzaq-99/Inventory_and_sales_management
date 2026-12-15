from pydantic import BaseModel, EmailStr, Field


class SupplierCreate(BaseModel):
    name: str = Field(min_length=1)
    phone: str = Field(min_length=1)
    email: EmailStr
    address: str = Field(min_length=1)


class SupplierUpdate(SupplierCreate):
    pass


class SupplierResponse(SupplierCreate):
    id: int
    model_config = {"from_attributes": True}
