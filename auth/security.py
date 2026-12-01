import asyncio
import os

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from redis.asyncio import Redis

_ph = PasswordHasher()


async def pw_hasher(pw: str) -> str:
    return await asyncio.to_thread(_ph.hash, pw)


async def pw_verify(hashed: str, pw: str) -> bool:
    try:
        return await asyncio.to_thread(_ph.verify, hashed, pw)
    except VerifyMismatchError:
        return False


SECRET = os.environ.get("JWT_SECRET")
# secrets.token_urlsafe(64)
# secrets.token_hex(64)
redis = Redis(
    host=os.getenv("REDIS_CONTAINER"),
    port=os.environ.get("REDIS_PORT"),
    decode_responses=True,
)


async def send_jwt(email: str, password: str):
    token = await asyncio.to_thread(
        jwt.encode,
        {"email": email, "password": password},
        SECRET,
        algorithm="HS256",
    )
    await redis.set("login", token)
    return token


async def check_jwt():
    token = await redis.get("login")
    return await asyncio.to_thread(
        jwt.decode,
        token,
        SECRET,
        algorithms=["HS256"],
    )
