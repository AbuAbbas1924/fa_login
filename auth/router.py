import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlmodel import SQLModel, select

from auth.security import _ph, pw_hasher, pw_verify
from db import session_dep

from .models import CreateUser, User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User)
async def register(data: CreateUser, session: session_dep):
    # user = User.model_validate(data)
    user = User(email=data.email, password=await pw_hasher(data.password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


# @router.post("/login")
# async def login(email: str, password: str, session: session_dep):
#     user = await session.get(User, email=email)
#     if user is None:
#         return {"error": "User not found"}
#     if not await pw_verify(user.password, password):
#         return {"error": "Invalid password"}
#     return {"message": "Login successful"}


@router.get("/users")
async def get_users(session: session_dep):
    return (await session.scalars(select(User))).all()


@router.get(
    "/user/{user_email}",
)
async def get_user_by_email(user_email: str, session: session_dep):
    user = (await session.scalars(select(User).where(User.email == user_email))).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/pk/{id}")
async def get_user_by_pk(id: int, session: session_dep):
    return await session.get(User, id)


class LoginRequest(SQLModel):
    email: str
    password: str


class TokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login2", response_model=TokenResponse)
async def login2(payload: LoginRequest, db: session_dep):
    # select USER
    email = str(payload.email).strip().lower()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    # pw checkup
    stored_hash = user.password if user else None
    try:
        # argon2 signature is verify(hash, password)
        valid_password = await run_in_threadpool(
            _ph.verify, stored_hash, payload.password
        )
    except VerificationError, InvalidHashError, TypeError:
        # mismatch, malformed hash, or no user (stored_hash is None)
        valid_password = False

    secret = os.environ.get("JWT_SECRET")
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {"sub": str(user.id), "iat": now, "exp": now + timedelta(minutes=2)},
        secret,
        algorithm="HS256",
    )
    return TokenResponse(access_token=token)