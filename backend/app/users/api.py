from typing import Any
from sqlmodel import Session
from app.users.workflow import service
from app.users.persistence.models import User
from app.users import permissions

def get_user_by_email(*, session: Session, email: str) -> User | None:
    """Get user by email."""
    return service.get_user_by_email(session=session, email=email)

def get_user_by_id(*, session: Session, user_id: Any) -> User | None:
    """Get user by ID."""
    return session.get(User, user_id)

def create_user(*, session: Session, user_create: Any) -> User:
    """Create a new user."""
    return service.create_user(session=session, user_create=user_create)

def has_permission(user: User, permission: str) -> bool:
    """Check if user has permission."""
    try:
        from app.users.permissions import Permission
        perm = Permission(permission)
        return permissions.has_permission(user, perm)
    except ValueError:
        return False
