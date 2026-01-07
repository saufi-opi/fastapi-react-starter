from sqlmodel import Session, select

from app.auth.workflow.security import verify_password
from app.users.persistence.models import User
from app.users import api as users_api

ALGORITHM = "HS256"

def authenticate(*, session: Session, email: str, password: str) -> User | None:
    """Authenticate a user by email and password."""
    db_user = users_api.get_user_by_email(session=session, email=email)
    if not db_user:
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user

