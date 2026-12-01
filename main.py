import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import text

from auth.router import router as auth_router
from db import engine, init_db, init_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)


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
