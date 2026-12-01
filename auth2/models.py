import uuid

from sqlmodel import Field, SQLModel


class User2(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True)
    password: str
