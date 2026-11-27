from datetime import datetime

from sqlmodel import Field, SQLModel, func, text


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
