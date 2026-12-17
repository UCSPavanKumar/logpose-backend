import uuid
from typing import List

from pydantic import BaseModel, Field


class CartLineSchema(BaseModel):
    menu_id: uuid.UUID
    quantity: int = Field(gt=0, le=50)


class CreatePaymentSchema(BaseModel):
    items: List[CartLineSchema] = Field(min_length=1)


class CreatePaymentResponse(BaseModel):
    order_id: int
    razorpay_order_id: str
    amount: int  # in paise
    currency: str
    key_id: str  # public key id only; the secret never leaves the server
    flat_no: str
    name: str


class VerifyPaymentSchema(BaseModel):
    order_id: int
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class VerifyPaymentResponse(BaseModel):
    order_id: int
    payment_status: str
    razorpay_payment_id: str
