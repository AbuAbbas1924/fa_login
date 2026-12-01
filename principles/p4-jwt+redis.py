import asyncio

import jwt
from redis.asyncio import Redis

SECRET = "7a9974eed1a77c184b32ed487700dcf8c347453b8ed0d10682e45b7193b5e7358e5053f9c6123e48158da59f3d06f32f304bddc19406e27bcc8a9914878146c2"
# secrets.token_urlsafe(64)
# secrets.token_hex(64)
redis = Redis(host="127.0.0.1", port=6379, decode_responses=True)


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


async def main():
    await send_jwt("user@example.com", "demo-password")
    print(await check_jwt())
    await redis.aclose()


if __name__ == "__main__":
    asyncio.run(main())
