import uuid
from pydantic import BaseModel, Field


class FlatSchema(BaseModel):
    flat_no: str = Field(min_length=4, max_length=10, examples=["SF-1203"])


class PinSchema(FlatSchema):
    pin: str = Field(pattern=r"^\d{4,6}$", description="4 to 6 digits")


class FlatStatusSchema(BaseModel):
    flat_no: str
    pin_set: bool


class FlatInfoSchema(BaseModel):
    addr_id: uuid.UUID
    flat_no: str
    name: str


class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    flat: FlatInfoSchema
