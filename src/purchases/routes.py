from fastapi import APIRouter,Depends
from src.db.main import get_session
from sqlalchemy.ext.asyncio.session import AsyncSession
from .schemas import PurchaseCreateSchema,PurchaseUpdateSchema,PurchaseResponseSchema
from .service import PurchaseService
from sqlalchemy import Date
from src.inventory.models import Inventory
from datetime import date
pur_router = APIRouter()
pur_service = PurchaseService()

@pur_router.post('/addPurchase',response_model=PurchaseResponseSchema)
async def add_purchase(pur_item:PurchaseCreateSchema,
                       session:AsyncSession=Depends(get_session)):
    """
    Purchases Entry of Items

    Input
    - PurchaseCreateSchema
        name:str 
        quantity:int
        metric:str  
        price:float
        purchased_on:Date

    
    """
    result = await pur_service.purchase_save(pur_item,session)
    return result


@pur_router.patch('/updatePurchase/{pur_id}',response_model=PurchaseResponseSchema)
async def update_purchase(pur_id:str,pur_update_item:PurchaseUpdateSchema,
                          session:AsyncSession=Depends(get_session)):
    result = await pur_service.update_purchase(pur_id,pur_update_item,session)
    return result




@pur_router.get('/dateWisePurchases/{from_date}/{to_date}',response_model=list[PurchaseResponseSchema])
async def get_purchases_between_dates(from_date:date,
                                      to_date:date,
                                      session:AsyncSession=Depends(get_session)):
    result = await pur_service.get_purchases_between_dates(from_date,to_date,session)
    return result


@pur_router.get('/getLatestPurchases/',response_model=list[PurchaseResponseSchema])
async def get_purchases_latest(session:AsyncSession=Depends(get_session)):
    result = await pur_service.get_latest_purchases(session)
    return result

