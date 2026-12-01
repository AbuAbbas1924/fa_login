from fastapi import APIRouter, HTTPException
from sqlmodel import select

from auth.security import pw_hasher, pw_verify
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


@router.post("/login")
async def login(email: str, password: str, session: session_dep):
    user = await session.get(User, email=email)
    if user is None:
        return {"error": "User not found"}
    if not await pw_verify(user.password, password):
        return {"error": "Invalid password"}
    return {"message": "Login successful"}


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
