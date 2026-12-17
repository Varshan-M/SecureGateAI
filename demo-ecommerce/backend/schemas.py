from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class UserProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProductCreate(BaseModel):
    name: str
    category: str
    description: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    image_url: str


class ProductOut(BaseModel):
    id: int
    name: str
    category: str
    description: str
    price: float
    stock: int
    image_url: str

    model_config = {"from_attributes": True}


class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=50)


class CartItemOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    product: ProductOut

    model_config = {"from_attributes": True}


class CheckoutRequest(BaseModel):
    shipping_address: str = Field(min_length=5, max_length=500)
    payment_method: str = "simulated_card"


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    product: Optional[ProductOut] = None

    model_config = {"from_attributes": True}


class PaymentOut(BaseModel):
    id: int
    method: str
    amount: float
    status: str
    transaction_ref: str

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    shipping_address: str
    created_at: datetime
    items: List[OrderItemOut] = []
    payment: Optional[PaymentOut] = None

    model_config = {"from_attributes": True}
