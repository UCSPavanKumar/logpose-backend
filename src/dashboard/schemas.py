
from pydantic import BaseModel
from datetime import date

class DayWiseOrderSchema(BaseModel):
    order_date:date
    no_of_orders:int
    total_amount:float


class FlatWiseOrderSchema(BaseModel):
    flat:str
    no_of_orders:int
    total_amount:float

class RecipeWiseOrderSchema(BaseModel):
    menu:str
    no_of_orders:int

class DayWiseRevenueSchema(BaseModel):
    sale_date:date
    no_of_orders:int
    total_amount:float


class ItemWiseCountSchema(BaseModel):
    recipe_name:str
    no_of_orders:int
    amount:float
