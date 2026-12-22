import asyncio
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.address.models import Address
from src.auth.utils import format_flat_no
from src.config import Config
from src.menu.models import Menu
from src.orders.models import OrderItems, Orders

from .schemas import CreatePaymentSchema, VerifyPaymentSchema

RAZORPAY_ORDERS_URL = "https://api.razorpay.com/v1/orders"
IST = timezone(timedelta(hours=5, minutes=30))
_json_lock = asyncio.Lock()


def _now_ist() -> datetime:
    return datetime.now(IST)


async def append_payment_record(record: dict) -> None:
    """Append one payment record to the JSON file (a list of objects)."""
    path = Path(Config.PAYMENTS_JSON_PATH)
    async with _json_lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        records = json.loads(path.read_text()) if path.exists() and path.stat().st_size else []
        records.append(record)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(records, indent=2, default=str))
        tmp.replace(path)


def signature_ok(razorpay_order_id: str, razorpay_payment_id: str, signature: str) -> bool:
    expected = hmac.new(
        Config.RAZR_TEST_KEY_SECRET.encode(),
        f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


class PaymentService:
    async def create(self, body: CreatePaymentSchema, flat: Address, session: AsyncSession):
        # Merge duplicate lines and price everything from the database, never from the phone.
        qty: dict = {}
        for line in body.items:
            qty[line.menu_id] = qty.get(line.menu_id, 0) + line.quantity
        dishes = (await session.exec(select(Menu).where(Menu.id.in_(list(qty))))).all()
        by_id = {d.id: d for d in dishes}
        missing = [str(m) for m in qty if m not in by_id or not by_id[m].is_available]
        if missing:
            raise HTTPException(status_code=409, detail="Some dishes are no longer available. Please refresh the menu.")
        amount_paise = round(sum(by_id[m].price * q for m, q in qty.items()) * 100)
        if amount_paise < 100:
            raise HTTPException(status_code=422, detail="Order total must be at least ₹1")

        order = Orders(flat=flat.addr_id, order_dt=_now_ist().date(), payment_status="N")
        session.add(order)
        await session.flush()  # get order_id

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                res = await client.post(
                    RAZORPAY_ORDERS_URL,
                    auth=(Config.RAZR_TEST_KEY_ID, Config.RAZR_TEST_KEY_SECRET),
                    json={
                        "amount": amount_paise,
                        "currency": "INR",
                        "receipt": f"logpose-{order.order_id}",
                        "notes": {"order_id": str(order.order_id), "flat": format_flat_no(flat.tower, flat.floor, flat.house_no)},
                    },
                )
        except httpx.HTTPError:
            await session.rollback()
            raise HTTPException(status_code=502, detail="Could not reach Razorpay. Please try again.")
        if res.status_code != 200:
            await session.rollback()
            raise HTTPException(status_code=502, detail=f"Razorpay refused the order: {res.text[:200]}")
        rz = res.json()

        order.payment_ref_id = rz["id"]  # Razorpay order id until the payment is verified
        session.add(order)
        for m, q in qty.items():
            session.add(OrderItems(order_id=order.order_id, menu_id=m, quantity=q))
        await session.commit()

        return {
            "order_id": order.order_id,
            "razorpay_order_id": rz["id"],
            "amount": amount_paise,
            "currency": "INR",
            "key_id": Config.RAZR_TEST_KEY_ID,
            "flat_no": format_flat_no(flat.tower, flat.floor, flat.house_no),
            "name": flat.name,
        }

    async def verify(self, body: VerifyPaymentSchema, flat: Address, session: AsyncSession):
        order = await session.get(Orders, body.order_id)
        if order is None or order.flat != flat.addr_id:
            raise HTTPException(status_code=404, detail="Order not found")
        if order.payment_status == "Y":
            return {"order_id": order.order_id, "payment_status": "Y", "razorpay_payment_id": order.payment_ref_id}
        if order.payment_ref_id != body.razorpay_order_id:
            raise HTTPException(status_code=400, detail="Payment does not belong to this order")
        if not signature_ok(body.razorpay_order_id, body.razorpay_payment_id, body.razorpay_signature):
            raise HTTPException(status_code=400, detail="Payment signature check failed")

        lines = (
            await session.exec(
                select(OrderItems.menu_id, Menu.name, Menu.price, OrderItems.quantity)
                .join(Menu, Menu.id == OrderItems.menu_id)
                .where(OrderItems.order_id == order.order_id)
            )
        ).all()
        paid_at = _now_ist()
        await append_payment_record(
            {
                "order_id": order.order_id,
                "flat_no": format_flat_no(flat.tower, flat.floor, flat.house_no),
                "addr_id": str(flat.addr_id),
                "razorpay_order_id": body.razorpay_order_id,
                "razorpay_payment_id": body.razorpay_payment_id,
                "razorpay_signature": body.razorpay_signature,
                "amount": round(sum(l.price * l.quantity for l in lines), 2),
                "currency": "INR",
                "items": [
                    {"menu_id": str(l.menu_id), "name": l.name, "price": l.price, "quantity": l.quantity} for l in lines
                ],
                "paid_at": paid_at.isoformat(),
            }
        )

        order.payment_status = "Y"
        order.payment_ref_id = body.razorpay_payment_id
        order.payment_date = paid_at.date()
        session.add(order)
        await session.commit()
        return {"order_id": order.order_id, "payment_status": "Y", "razorpay_payment_id": body.razorpay_payment_id}
