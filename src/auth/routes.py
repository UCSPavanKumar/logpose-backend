from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.address.models import Address
from src.db.main import get_session

from .dependencies import get_current_flat
from .schemas import FlatInfoSchema, FlatSchema, FlatStatusSchema, PinSchema, TokenSchema
from .utils import create_access_token, format_flat_no, hash_pin, parse_flat_no, verify_pin

auth_router = APIRouter()


async def _find_flat(flat_no: str, session: AsyncSession) -> Address:
    tower, floor, house_no = parse_flat_no(flat_no)
    stmt = select(Address).where(
        Address.tower == tower, Address.floor == floor, Address.house_no == house_no
    )
    flat = (await session.exec(stmt)).first()
    if flat is None:
        raise HTTPException(status_code=404, detail="Flat not found")
    return flat


def _info(flat: Address) -> FlatInfoSchema:
    return FlatInfoSchema(
        addr_id=flat.addr_id,
        flat_no=format_flat_no(flat.tower, flat.floor, flat.house_no),
        name=flat.name,
    )


def _token(flat: Address) -> TokenSchema:
    return TokenSchema(access_token=create_access_token(flat.addr_id), flat=_info(flat))


@auth_router.post("/flat-status", response_model=FlatStatusSchema)
async def flat_status(body: FlatSchema, session: AsyncSession = Depends(get_session)):
    """Does this flat exist, and has it set a PIN yet? The app uses this to show login or set-PIN."""
    flat = await _find_flat(body.flat_no, session)
    return FlatStatusSchema(
        flat_no=format_flat_no(flat.tower, flat.floor, flat.house_no),
        pin_set=bool(flat.pin_hash),
    )


@auth_router.post("/set-pin", response_model=TokenSchema)
async def set_pin(body: PinSchema, session: AsyncSession = Depends(get_session)):
    """First login: set the flat's PIN. Refused once a PIN exists."""
    flat = await _find_flat(body.flat_no, session)
    if flat.pin_hash:
        raise HTTPException(status_code=409, detail="PIN already set for this flat")
    flat.pin_hash = hash_pin(body.pin)
    session.add(flat)
    await session.commit()
    await session.refresh(flat)
    return _token(flat)


@auth_router.post("/login", response_model=TokenSchema)
async def login(body: PinSchema, session: AsyncSession = Depends(get_session)):
    flat = await _find_flat(body.flat_no, session)
    if not flat.pin_hash or not verify_pin(body.pin, flat.pin_hash):
        raise HTTPException(status_code=401, detail="Wrong flat number or PIN")
    return _token(flat)


@auth_router.get("/me", response_model=FlatInfoSchema)
async def me(flat: Address = Depends(get_current_flat)):
    return _info(flat)
