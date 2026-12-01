import asyncio
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

hasher = PasswordHasher()


async def hash_password(password: str) -> str:
    return await asyncio.to_thread(hasher.hash, password)


async def verify_password(hashed_password: str, password: str) -> bool:
    try:
        return await asyncio.to_thread(hasher.verify, hashed_password, password)
    except VerifyMismatchError, VerificationError, InvalidHashError:
        return False


JWT_SECRET_KEY = "06a2bd15db214b9047d5740c047e3970ca510b7e78d43380c451e007d45638d0a8b624d6531575f3ea61ab18cacf8cbf5a32257b1354c8e9f6d6a8135d935d84"


async def create_jwt_token(id: str) -> str:
    payload = {
        "id": id,
        "exp": datetime.now(tz=UTC) + timedelta(minutes=1),
        "iat": datetime.now(tz=UTC),
    }
    token = await asyncio.to_thread(
        jwt.encode, payload, JWT_SECRET_KEY, algorithm="HS256"
    )
    return token


async def verify_jwt_token(token: str) -> str:
    try:
        payload = await asyncio.to_thread(
            jwt.decode, token, JWT_SECRET_KEY, algorithms=["HS256"]
        )
        # return payload.get("id")
        payload["exp"] = datetime.fromtimestamp(payload["exp"], tz=UTC)
        payload["iat"] = datetime.fromtimestamp(payload["iat"], tz=UTC)
        payload["my_time"] = datetime.now(tz=UTC)
        payload["countdown"] = payload["exp"] - datetime.now(tz=UTC)
        return payload
    except jwt.ExpiredSignatureError:
        return {"error": "Token has expired"}
    except jwt.InvalidTokenError:
        return {"error": "Invalid token"}
