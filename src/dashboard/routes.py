from fastapi import APIRouter,Depends
from .schemas import DayWiseOrderSchema,FlatWiseOrderSchema
from sqlalchemy.ext.asyncio.session import AsyncSession
from .service import DashboardService
from src.db.main import get_session
dash_router = APIRouter()
dash_service = DashboardService()

@dash_router.get('/dayWiseOrders',response_model=list[DayWiseOrderSchema])
async def day_wise_orders(session:AsyncSession=Depends(get_session)):
    result = await dash_service.day_wise_orders(session)
    return result

@dash_router.get('/flatWiseOrders',response_model=list[FlatWiseOrderSchema])
async def flat_wise_orders(session:AsyncSession=Depends(get_session)):
    result = await dash_service.flat_wise_orders(session)
    return result