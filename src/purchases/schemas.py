from pydantic import BaseModel,Field,field_validator
from typing import Optional
from datetime import datetime,date
import uuid

class PurchaseCreateSchema(BaseModel):
    name:str = Field(min_length=2,max_length=50)
    quantity:int
    metric:str  
    price:float
    purchased_on:datetime
    # Optional: the inventory item this purchase restocks. When given, its stock goes up
    # and its name/metric are used. When left out, the item is matched by name+metric
    # or created as a new inventory item.
    inv_id:Optional[uuid.UUID] = None


class PurchaseUpdateSchema(BaseModel):
    name:Optional[str]= None
    quantity:Optional[int] = None
    metric:Optional[str]=None  
    price:Optional[float]=None
    purchased_on:Optional[datetime]=None


class PurchaseResponseSchema(BaseModel):
    """What the purchase routes send back: the stored row, including its id."""
    u_id:uuid.UUID
    name:str
    quantity:int
    metric:str
    price:float
    purchased_on:date

    @field_validator('purchased_on', mode='before')
    @classmethod
    def _to_date(cls, v):
        # Right after saving, the object still holds the datetime that was sent in.
        return v.date() if isinstance(v, datetime) else v
