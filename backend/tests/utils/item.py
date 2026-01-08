from sqlmodel import Session

from app.items.workflow import service
from app.items.persistence.models import Item
from app.items.presentation.schemas import ItemCreate
from tests.utils.user import create_random_user
from tests.utils.utils import random_lower_string


def create_random_item(db: Session) -> Item:
    user = create_random_user(db)
    owner_id = user.id
    assert owner_id is not None
    name = random_lower_string()
    description = random_lower_string()
    item_in = ItemCreate(name=name, description=description)
    return service.create_item(session=db, item_create=item_in, user_id=owner_id)
