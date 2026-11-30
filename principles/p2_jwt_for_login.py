import asyncio
from datetime import UTC, datetime, timedelta
from pprint import pprint

import jwt

JWT_KEY = "demo-only-secret-key-at-least-32-bytes-long"


async def create_token(user_id: int, expires_in: timedelta = timedelta(minutes=2)):
    payload = {
        "user_id": user_id,
        "exp": datetime.now(UTC) + expires_in,
    }
    return await asyncio.to_thread(jwt.encode, payload, JWT_KEY, algorithm="HS256")


async def verify_token(token: str):
    # return await asyncio.to_thread(jwt.decode, token, JWT_KEY, algorithms=["HS256"])
    payload = await asyncio.to_thread(jwt.decode, token, JWT_KEY, algorithms=["HS256"])
    payload["exp"] = datetime.fromtimestamp(payload["exp"])
    payload["retrieve_time"] = payload["exp"] - datetime.now(UTC)
    return payload


if __name__ == "__main__":
    token = asyncio.run(create_token(1))
    print(token)
    print(asyncio.run(verify_token(token)))
