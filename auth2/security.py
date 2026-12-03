import asyncio
import logging
import os
import time
import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis

from db import session_dep

hasher = PasswordHasher()
logger = logging.getLogger(__name__)

async def hash_password(password: str) -> str:
    return await asyncio.to_thread(hasher.hash, password)


async def verify_password(hashed_password: str, password: str) -> bool:
    try:
        return await asyncio.to_thread(hasher.verify, hashed_password, password)
    # every exception need their own LOG
    except VerifyMismatchError:
        logger.warning("Password verification mismatch")
        return False
    except VerificationError:
        logger.error("Error occurred while verifying password")
        return False
    except InvalidHashError:
        logger.error("Invalid hash provided")
        return False



async def create_jwt_token(id: str) -> str:
    payload = {
        "id": id,
        "exp": datetime.now(tz=UTC) + timedelta(minutes=1),
        "iat": datetime.now(tz=UTC),
    }
    token = await asyncio.to_thread(
        jwt.encode,
        payload,
        os.getenv("JWT_SECRET"),
        algorithm=os.getenv("JWT_ALGORITHM"),
    )
    return token


async def verify_jwt_token(token: str) -> str:
    try:
        payload = await asyncio.to_thread(
            jwt.decode,
            token,
            os.getenv("JWT_SECRET"),
            algorithms=[os.getenv("JWT_ALGORITHM")],
        )
        # return payload.get("id")
        payload["exp"] = datetime.fromtimestamp(payload["exp"], tz=UTC)
        payload["iat"] = datetime.fromtimestamp(payload["iat"], tz=UTC)
        payload["my_time"] = datetime.now(tz=UTC)
        payload["expiration_time"] = payload["exp"] - datetime.now(tz=UTC)
        return payload
    except jwt.ExpiredSignatureError:
        return {"error": "Token has expired"}
    except jwt.InvalidTokenError:
        return {"error": "Invalid token"}

# rds = Redis(
#     host=os.getenv("REDIS_CONTAINER"),
#     port=os.getenv("REDIS_PORT"),
#     db=os.getenv("REDIS_DB"),
#     decode_responses=True,
# )

rds = Redis.from_url(os.getenv("REDIS_URL"), decode_responses=True)


async def set_to_redis(id: str, value: str, ex: int = 30):
    key = f"auth2:{id}"
    await rds.set(key=key, value=value, ex=ex, id=id)


async def get_from_redis(key: str):
    return await rds.get(key)


credential_dep = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


# async def create_auth_token(credentials: credential_dep):
#     user_id = credentials.credentials
#     token = await create_jwt_token(user_id)
#     await set_to_redis(user_id, token, ex=60)
#     return token


async def get_auth_user(credential: credentials_dep):
