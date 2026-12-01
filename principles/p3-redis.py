import asyncio

from redis.asyncio import Redis

redis = Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)


async def send(key: str, value: str):
    await redis.set(key, value)


async def check(key: str):
    return await redis.get(key)


async def main():
    await send("email", "user@example.com")
    print(await check("email"))
    await redis.aclose()


if __name__ == "__main__":
    asyncio.run(main())
