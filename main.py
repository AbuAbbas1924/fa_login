import asyncio
import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, FastAPI
from sqlalchemy import func, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import Field, SQLModel

engine = create_async_engine(os.getenv("DB_URL"))


class CreateUser(SQLModel):
    email: str = Field(sa_column_kwargs={"unique": True})
    password: str


class User(CreateUser, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(
        default=None, sa_column_kwargs={"server_default": text("now()")}
    )
    modified_at: datetime | None = Field(
        default=None,
        sa_column_kwargs={"server_default": text("now()"), "onupdate": func.now()},
    )


# class UserPublic(SQLModel):
#     id: int
#     email: str
#     created_at: datetime | None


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

session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncSession:
    async with session() as sess:
        yield sess


session_dep = Annotated[AsyncSession, Depends(get_session)]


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


_ph = PasswordHasher()  # one shared instance


async def pw_hasher(pw: str) -> str:
    return await asyncio.to_thread(_ph.hash, pw)


async def pw_verify(hashed: str, pw: str) -> bool:
    try:
        return await asyncio.to_thread(_ph.verify, hashed, pw)
    except VerifyMismatchError:
        return False


@app.post("/user", response_model=User)
async def create_user(data: CreateUser, session: session_dep):
    # user = User.model_validate(data)
    user = User(email=data.email, password=await pw_hasher(data.password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user
