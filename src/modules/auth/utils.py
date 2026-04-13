import logging
import uuid
from datetime import datetime, timezone, timedelta

import jwt
from jwt import PyJWTError
from passlib.context import CryptContext
from src.config import Settings

JWT_SECRET = Settings.JWT_SECRET
JWT_ALGORITHM = Settings.JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

password_context = CryptContext(
    schemes=["bcrypt"]
)

def generate_password_hash(password: str) -> str:
    return password_context.hash(password)

def verify_password(password: str, hash: str) -> bool:
    return password_context.verify(password, hash)

def create_access_token(user_data: dict, refresh: bool = False) -> str:
    now = datetime.now(timezone.utc)

    expire = (
        now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        if refresh
        else now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": str(user_data.pop('user_id')),
        "user": user_data,
        "iat": now,
        "jti": str(uuid.uuid4()),
        "exp": expire,
        "refresh": refresh
    }

    return jwt.encode(
        payload=payload,
        key=JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )

def decode_token(token: str) -> dict | None:
    try:
        token_data = jwt.decode(
            jwt=token,
            key=JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )
        return token_data
    except PyJWTError as e:
        logging.exception(e)
        return None

def create_email_verification_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "type": "email_verification",
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
    }
    return jwt.encode(payload, Settings.JWT_SECRET, algorithm=Settings.JWT_ALGORITHM)


def create_password_reset_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "type": "password_reset",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    return jwt.encode(payload, Settings.JWT_SECRET, algorithm=Settings.JWT_ALGORITHM)


def decode_action_token(token: str) -> dict:
    return jwt.decode(token, Settings.JWT_SECRET, algorithms=[Settings.JWT_ALGORITHM])