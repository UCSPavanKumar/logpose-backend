from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from src.address.models import Address
from src.auth.dependencies import get_current_flat
from src.db.main import get_session

from .schemas import CreatePaymentResponse, CreatePaymentSchema, VerifyPaymentResponse, VerifyPaymentSchema
from .service import PaymentService

pay_router = APIRouter()
pay_service = PaymentService()


@pay_router.post("/create-order", response_model=CreatePaymentResponse)
async def create_order(
    body: CreatePaymentSchema,
    flat: Address = Depends(get_current_flat),
    session: AsyncSession = Depends(get_session),
):
    """Save the cart as an unpaid order and open a Razorpay order for it."""
    return await pay_service.create(body, flat, session)


@pay_router.post("/verify", response_model=VerifyPaymentResponse)
async def verify(
    body: VerifyPaymentSchema,
    flat: Address = Depends(get_current_flat),
    session: AsyncSession = Depends(get_session),
):
    """Check Razorpay's signature, mark the order paid and save the payment to the JSON file."""
    return await pay_service.verify(body, flat, session)
