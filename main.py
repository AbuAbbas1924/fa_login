import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import Field, SQLModel

engine = create_async_engine(os.getenv("DB_URL"), echo=True)


class CreateUser(SQLModel):
    email: str = Field(sa_column_kwargs={"unique": True})
    password: str
    created_at: datetime | None = Field(
        default=None, sa_column_kwargs={"default": "now()"}
    )


class User(CreateUser, table=True):
    id: int = Field(default=None, primary_key=True)
    modified_at: datetime | None = Field(
        default=None, sa_column_kwargs={"default": "now()"}
    )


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


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/env")
def env():
    return {"database url2": os.getenv("DB_URL")}


@app.get("/db")
async def test_db():
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            return {"db": "working"}
    except Exception as e:
        return {"db": f"error: {e}"}
