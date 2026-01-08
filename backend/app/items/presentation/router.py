import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import asc, col, desc, func, select

from app.auth.presentation.dependencies import CurrentUser, require_permission
from app.users.permissions import Permission
from app.core.dependencies import SessionDep
from app.core.ratelimit import get_rate_limiter
from app.core.schemas import Message
from app.items.workflow import service
from app.items.persistence.models import Item
from app.items.presentation.schemas import (
    ItemCreate,
    ItemPublic,
    ItemQueryParams,
    ItemsPublic,
    ItemUpdate,
)

router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(get_rate_limiter(times=60, seconds=60))],
)


@router.post(
    "/",
    response_model=ItemPublic,
    dependencies=[Depends(require_permission(Permission.ITEMS_CREATE))],
)
def create_item(
    *,
    session: SessionDep,
    _current_user: CurrentUser,
    item_in: ItemCreate,
) -> Any:
    """
    Register a new item to the library.

    Requires: items:create permission (librarian role by default)

    Note: If a book with the same ISBN already exists, the title and author
    must match. Multiple copies of the same book (same ISBN) are allowed
    and will have different IDs.
    """
    try:
        item = service.create_item(session=session, item_create=item_in, user_id=_current_user.id)
        return item
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/",
    response_model=ItemsPublic,
    dependencies=[Depends(require_permission(Permission.ITEMS_READ))],
)
def list_items(
    session: SessionDep,
    _current_user: CurrentUser,
    params: ItemQueryParams = Depends(),
) -> Any:
    """
    Get a list of all books in the library.

    Requires: books:read permission (all authenticated users by default)

    Query parameters:
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return (max 1000)
    - search: Search term for title or author (case-insensitive partial match)
    - isbn: Filter by exact ISBN
    - available_only: If true, only return books available for borrowing
    - sort: Sort field with optional - prefix for descending (e.g., 'title', '-created_at', '-author')
    """
    # Build query
    query = select(Item)

    # Apply search filter
    if params.search:
        search_term = f"%{params.search}%"
        query = query.where(
            (col(Item.name).ilike(search_term)) | (col(Item.description).ilike(search_term))
        )

    # Count total matching records
    count_query = select(func.count()).select_from(query.subquery())
    count = session.exec(count_query).one()

    # Apply sorting
    sort_column = {
        "name": Item.name,
        "description": Item.description,
        "created_at": Item.created_at,
    }.get(params.sort_field, Item.name)

    if params.is_descending:
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Apply pagination
    query = query.offset(params.skip).limit(params.limit)
    books = session.exec(query).all()

    return ItemsPublic(data=books, count=count)


@router.get(
    "/{item_id}",
    response_model=ItemPublic,
    dependencies=[Depends(require_permission(Permission.ITEMS_READ))],
)
def get_item(
    item_id: uuid.UUID,
    session: SessionDep,
    _current_user: CurrentUser,
) -> Any:
    """
    Get a specific item by ID.

    Requires: items:read permission
    """
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.patch(
    "/{item_id}",
    response_model=ItemPublic,
    dependencies=[Depends(require_permission(Permission.ITEMS_UPDATE))],
)
def update_item(
    item_id: uuid.UUID,
    session: SessionDep,
    _current_user: CurrentUser,
    item_in: ItemUpdate,
) -> Any:
    """
    Update a item's information.

    Requires: items:update permission (librarian role by default)
    """
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    try:
        item = service.update_item(session=session, db_item=item, item_update=item_in)
        return item
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete(
    "/{item_id}",
    dependencies=[Depends(require_permission(Permission.ITEMS_DELETE))],
)
def delete_item(
    item_id: uuid.UUID,
    session: SessionDep,
    _current_user: CurrentUser,
) -> Message:
    """
    Delete a item from the library.

    Requires: items:delete permission (librarian role by default)

    Note: Cannot delete a item that is currently borrowed.
    """
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    session.delete(item)
    return Message(message="Item deleted successfully")
