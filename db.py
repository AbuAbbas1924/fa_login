import asyncio
import os
from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

from auth.models import *
from auth2.models import *

engine = create_async_engine(os.getenv("DB_URL"))


async def init_db(retries: int = 5, delay: float = 2.0):
    for i in range(1, retries + 1):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(SQLModel.metadata.create_all)
            break
        except Exception as e:
            print(f">>> Failed to connect to the database: {e}")
            if i < retries - 1:
                print(f">>> Retrying in {delay} seconds...")


session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncSession:
    async with session() as sess:
        yield sess


session_dep = Annotated[AsyncSession, Depends(get_session)]

redis = Redis.from_url(os.environ.get("REDIS_URL"), decode_responses=True)


async def init_redis(retries: int = 5, delay: float = 2.0):
    for i in range(1, retries + 1):
        try:
            await redis.ping()
            break
        except (RedisConnectionError, RedisTimeoutError) as e:
            print(f">>> Failed to connect to the Redis: {e}")
            if i < retries - 1:
                print(f">>> Retrying in {delay} seconds...")
        await asyncio.sleep(delay)