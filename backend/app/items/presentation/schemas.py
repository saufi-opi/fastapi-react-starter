import uuid
from datetime import datetime

from fastapi import Query
from sqlmodel import Field, SQLModel


# Shared properties
class ItemBase(SQLModel):
    name: str = Field(max_length=255)
    description: str | None = Field(max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    """
    Schema for registering a new book.

    Note: If a book with the same ISBN already exists,
    the title and author must match the existing book.
    """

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


class ItemQueryParams:
    """Query parameters for listing items."""

    def __init__(
        self,
        skip: int = Query(default=0, ge=0, description="Number of records to skip"),
        limit: int = Query(
            default=100, ge=0, le=1000, description="Maximum records to return"
        ),
        search: str | None = Query(
            default=None, description="Search in title and author"
        ),
        sort: str = Query(
            default="name",
            description="Sort by field. Prefix with - for descending. Examples: name, -created_at",
        ),
    ):
        self.skip = skip
        self.limit = limit
        self.search = search
        self.sort = sort

        # Parse sorting
        self.is_descending = sort.startswith("-")
        self.sort_field = sort.lstrip("+-")
