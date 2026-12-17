from pydantic import BaseModel,Field,field_validator
from typing import Optional
from datetime import datetime,date
import uuid
     
class AddressSchema(BaseModel):
    """Response model: what the address routes send back."""
    addr_id:uuid.UUID
    tower:str
    floor:int
    house_no:int
    contact_no:Optional[str]=None  # older rows may not have one
    name:str

class AddressUpdateSchema(BaseModel):
    tower:Optional[str]=None
    floor:Optional[int]=None
    house_no:Optional[int]=None
    contact_no:Optional[str]=None
    name:Optional[str]=None

class AddressAddSchema(BaseModel):
    tower:str=Field(min_length=1,max_length=2)
    floor:int=Field(ge=0)
    house_no:int=Field(ge=0)
    contact_no:str=Field(min_length=10)
    name:str=Field(min_length=1)
