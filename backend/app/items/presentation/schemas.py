import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel


# Shared properties
class ItemBase(SQLModel):
    name: str = Field(max_length=255)
    description: str | None = Field(max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    pass


# Properties to receive on item update
class ItemUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Properties to return via API
class ItemPublic(ItemBase):
    id: uuid.UUID
    created_at: datetime


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int
