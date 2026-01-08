from typing import Any

from sqlmodel import Session, select

from app.auth import api as auth_api
from app.core.query_builder import QueryBuilder
from app.core.schemas import PaginationParams, SortParams
from app.users.permissions import UserRole
from app.users.persistence.models import User, UserStatus
from app.users.presentation.schemas import UserCreate, UserUpdate


def create_user(*, session: Session, user_create: UserCreate) -> User:
    """Create a new user."""
    db_obj = User.model_validate(
        user_create, update={"hashed_password": auth_api.get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    """Update an existing user."""
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = auth_api.get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    """Get a user by email address."""
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user


def list_users(
    *,
    session: Session,
    pagination: PaginationParams,
    sorting: SortParams,
    search: str | None = None,
    role: str | None = None,
    is_active: bool | None = None,
) -> dict:
    """List users with pagination, sorting, search, and filters"""
    builder = QueryBuilder(User, session)
    builder.paginate(pagination)
    builder.sort(
        sorting,
        sort_columns={
            "email": User.email,
            "role": User.role,
            "is_active": User.status,
        },
        default_sort_column=User.email,
    )

    # Apply search filter
    if search:
        builder.search(search, [User.email])

    # Apply role filter
    if role:
        try:
            user_role = UserRole(role)
            builder.filter(User.role == user_role)
        except ValueError:
            raise ValueError(f"Invalid role. Valid roles: {[r.value for r in UserRole]}")

    # Apply is_active filter
    if is_active is not None:
        if is_active:
            builder.filter(User.status == UserStatus.ACTIVE)
        else:
            builder.filter(User.status != UserStatus.ACTIVE)

    return builder.execute()
