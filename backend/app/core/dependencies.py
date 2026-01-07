from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Query
from sqlmodel import Session

from app.core.db import engine


def get_db() -> Generator[Session]:
    """
    Database session dependency with automatic transaction management.

    - Automatically commits on successful request completion
    - Automatically rolls back on exceptions
    - Closes session after request

    Usage:
        @router.post("/items/")
        def create_item(session: SessionDep, item: ItemCreate):
            new_item = Item(**item.dict())
            session.add(new_item)
            # No need to call session.commit() - it's automatic!
            return new_item
    """
    with Session(engine) as session:
        try:
            yield session
            session.commit()  # Auto-commit on success
        except Exception:
            session.rollback()  # Auto-rollback on error
            raise


SessionDep = Annotated[Session, Depends(get_db)]


class PaginationParams:
    """
    Common pagination parameters for list endpoints.

    Usage:
        @router.get("/items/")
        def list_items(pagination: PaginationDep):
            query = select(Item).offset(pagination.skip).limit(pagination.limit)
            ...
    """

    def __init__(
        self,
        skip: int = Query(default=0, ge=0, description="Number of records to skip"),
        limit: int = Query(
            default=100,
            ge=0,
            le=1000,
            description="Maximum number of records to return",
        ),
    ):
        self.skip = skip
        self.limit = limit


PaginationDep = Annotated[PaginationParams, Depends()]

