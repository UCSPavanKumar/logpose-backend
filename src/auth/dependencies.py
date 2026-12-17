from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel.ext.asyncio.session import AsyncSession

from src.address.models import Address
from src.db.main import get_session

from .utils import decode_access_token

bearer = HTTPBearer(auto_error=False)


async def get_current_flat(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_session),
) -> Address:
    """Use as Depends(get_current_flat) on any route that needs a logged-in flat."""
    if creds is None:
        raise HTTPException(status_code=401, detail="Not logged in")
    addr_id = decode_access_token(creds.credentials)
    flat = await session.get(Address, addr_id)
    if flat is None or not flat.pin_hash:
        raise HTTPException(status_code=401, detail="Flat not found")
    return flat
