import uuid
from datetime import UTC, datetime
from enum import Enum
from typing import TYPE_CHECKING

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel

from app.users.permissions import PermissionEffect, UserRole

if TYPE_CHECKING:
    from app.items.persistence.models import Item
    pass


class UserPermissionOverride(SQLModel, table=True):
    """
    Individual permission overrides for a user.

    Allows granting or denying specific permissions beyond role defaults.
    Similar to AWS IAM inline policies.
    """

    __tablename__ = "user_permission_override"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    permission: str = Field(max_length=100)  # e.g., "books:create"
    effect: PermissionEffect = Field(default=PermissionEffect.ALLOW)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # Relationship back to user
    user: "User" = Relationship(back_populates="permission_overrides")


# Database model, database table inferred from class name
class UserStatus(str, Enum):
    ACTIVE = "active"
    PENDING = "pending"
    SUSPENDED = "suspended"


class User(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    status: UserStatus = UserStatus.PENDING
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)
    hashed_password: str

    # Role for default permissions
    role: UserRole = Field(default=UserRole.MEMBER)

    # Relationships
    permission_overrides: list[UserPermissionOverride] = Relationship(
        back_populates="user", cascade_delete=True
    )
    items: list["Item"] = Relationship(back_populates="owner")
