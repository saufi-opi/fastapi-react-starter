import uuid

from sqlmodel import Session, select

from app.core.query_builder import QueryBuilder
from app.core.schemas import PaginationParams, SortParams
from app.items.persistence.models import Item
from app.items.presentation.schemas import ItemCreate, ItemUpdate


def get_item_by_id(session: Session, item_id: uuid.UUID) -> Item | None:
    """Get the first item with the given ID."""
    statement = select(Item).where(Item.id == item_id)
    return session.exec(statement).first()


def create_item(session: Session, item_create: ItemCreate, user_id: uuid.UUID) -> Item:
    """
    Create a new item.
    """
    item_data = item_create.model_dump()
    item = Item.model_validate({**item_data, "owner_id": user_id})
    session.add(item)
    session.flush()
    session.refresh(item)
    return item


def update_item(session: Session, db_item: Item, item_update: ItemUpdate) -> Item:
    """Update an existing item."""
    update_data = item_update.model_dump(exclude_unset=True)

    db_item.sqlmodel_update(update_data)
    session.add(db_item)
    session.flush()
    session.refresh(db_item)
    return db_item



def list_items(
    *,
    session: Session,
    pagination: PaginationParams,
    sorting: SortParams,
    search: str | None = None,
) -> dict:
    """List all items with pagination and search"""
    builder = QueryBuilder(Item, session)
    builder.paginate(pagination)
    builder.sort(
        sorting,
        sort_columns=[Item.name, Item.description, Item.created_at],
        default_sort_column=Item.name,
    )

    # Search filter
    if search:
        builder.search(search, [Item.name, Item.description])

    return builder.execute()
