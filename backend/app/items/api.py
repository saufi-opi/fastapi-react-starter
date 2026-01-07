from typing import Any
from sqlmodel import Session
from app.items.workflow import service
from app.items.persistence.models import Item

def get_item_by_id(session: Session, item_id: Any) -> Item | None:
    """Get item by ID."""
    return service.get_item_by_id(session=session, item_id=item_id)
