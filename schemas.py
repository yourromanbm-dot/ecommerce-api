from pydantic import BaseModel, Field, validator
from typing import Optional


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0, description="Cena musi być > 0")
    category: str = Field(..., min_length=1)
    stock: int = Field(default=0, ge=0, description="Stan magazynowy >= 0")

    @validator("name")
    def name_not_blank(cls, v):
        if not v.strip():
            raise ValueError("Nazwa nie może być pusta")
        return v.strip()


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    category: Optional[str] = Field(None, min_length=1)
    stock: Optional[int] = Field(None, ge=0)


class OrderCreate(BaseModel):
    product_id: int = Field(..., ge=0)
    quantity: int = Field(..., gt=0, description="Ilość musi być > 0")
    customer: str = Field(..., min_length=2, max_length=100)


class OrderStatusUpdate(BaseModel):
    status: str

    @validator("status")
    def validate_status(cls, v):
        allowed = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if v not in allowed:
            raise ValueError(f"Niedozwolony status. Dopuszczalne: {allowed}")
        return v
