from fastapi import APIRouter
from pydantic import BaseModel, EmailStr
from sqlmodel import Field, SQLModel

from db import session_dep

router = APIRouter(prefix="/auth2", tags=["auth2"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


# class RegisterResponse(BaseModel):
#     message: str
#     email: EmailStr


@router.post("/register")
async def register(payload: RegisterRequest, session=session_dep):
    return {"message": f"your email {payload.email} registered successfully"}
