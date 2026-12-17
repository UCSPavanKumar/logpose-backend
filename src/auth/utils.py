import re
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import HTTPException

from src.config import Config

TOWERS = ("SF", "SE", "SG", "SH")
TOKEN_DAYS = 30

# "SF-1203" -> tower SF, floor 12, house 03. Hyphen and spaces optional, case ignored.
_FLAT_RE = re.compile(r"^\s*([A-Za-z]{2})\s*-?\s*(\d{1,2})(\d{2})\s*$")


def parse_flat_no(flat_no: str) -> tuple[str, int, int]:
    m = _FLAT_RE.match(flat_no or "")
    if not m or m.group(1).upper() not in TOWERS:
        raise HTTPException(
            status_code=422,
            detail="Flat number should look like SF-1203 (tower, floor, flat)",
        )
    return m.group(1).upper(), int(m.group(2)), int(m.group(3))


def format_flat_no(tower: str, floor: int, house_no: int) -> str:
    return f"{tower}-{floor}{house_no:02d}"


def hash_pin(pin: str) -> str:
    return bcrypt.hashpw(pin.encode(), bcrypt.gensalt()).decode()


def verify_pin(pin: str, pin_hash: str) -> bool:
    try:
        return bcrypt.checkpw(pin.encode(), pin_hash.encode())
    except ValueError:
        return False


def create_access_token(addr_id: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(addr_id), "iat": now, "exp": now + timedelta(days=TOKEN_DAYS)}
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm=Config.JWT_ALGORITHM)


def decode_access_token(token: str) -> str:
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=[Config.JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload["sub"]
