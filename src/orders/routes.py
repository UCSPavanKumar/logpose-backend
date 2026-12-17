from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from .schemas import OrderAddSchema,OrderSavedSchema,OrderListSchema,OrderConfirmSchema,MyOrderSchema
from src.auth.dependencies import get_current_flat
from src.address.models import Address
from .service import OrderService
from datetime import date
order_router = APIRouter()
order_service = OrderService()


@order_router.get('/mine',response_model=list[MyOrderSchema])
async def my_orders(flat:Address=Depends(get_current_flat),session:AsyncSession=Depends(get_session)):
    """The logged-in flat's paid orders (mobile app Orders tab)."""
    return await order_service.my_orders(flat.addr_id,session)

@order_router.post("/addOrder",response_model=OrderSavedSchema,status_code=201)
async def add_order(orders:OrderAddSchema,session:AsyncSession=Depends(get_session)):
    result = await order_service.add_order(orders,session)
    return result


@order_router.get('/allOrders',response_model=list[OrderListSchema])
async def get_orders(session:AsyncSession=Depends(get_session)):
    result = await order_service.show_all_orders(session)
    return result


@order_router.get('/allOrders/{order_date}/',response_model=list[OrderListSchema])
async def get_orders(order_date:date,session:AsyncSession=Depends(get_session)):
    result = await order_service.show_orders(order_date,session)
    return result


@order_router.post('/confirmOrders/{order_id}/{order_date}/')
async def confirm_order(order_id:int,
                        order_date:date,
                        session:AsyncSession=Depends(get_session)):

    result = await order_service.confirm_orders(order_id,order_date,session)
    return result
    
    


