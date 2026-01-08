from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError

from app.auth.constants import ALGORITHM
from app.core.config import settings
from app.core.dependencies import SessionDep
from app.users.persistence.models import User, UserStatus
from app.users import api as users_api
from app.users.permissions import get_user_effective_permissions, Permission

from app.auth.presentation.schemas import TokenPayload

if TYPE_CHECKING:
    pass

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/login/access-token-swagger"
)

TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_current_user(session: SessionDep, token: TokenDep):
    # Check for empty or whitespace-only token
    if not token or not token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (InvalidTokenError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not token_data.sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = users_api.get_user_by_id(session=session, user_id=token_data.sub)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.status == UserStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


CurrentUser = Annotated["User", Depends(get_current_user)]


def get_current_active_superuser(current_user: CurrentUser):
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
    return current_user


def require_permission(*required_permissions: Permission):
    """
    Dependency factory that checks if user has required permissions.

    This enables flexible, Django/AWS IAM-style permission checking.
    Permissions are checked against the user's effective permissions,
    which combines role defaults with individual overrides.

    Usage:
        @router.post("/", dependencies=[Depends(require_permission(Permission.BOOKS_CREATE))])
        def create_book(...):
            ...

        # Multiple permissions (all required):
        @router.delete("/", dependencies=[Depends(require_permission(
            Permission.BOOKS_DELETE,
            Permission.BOOKS_READ
        ))])
        def delete_book(...):
            ...

    Args:
        *required_permissions: One or more Permission enums that are ALL required

    Returns:
        A dependency function that validates permissions
    """

    def permission_checker(current_user: CurrentUser):
        user_permissions = get_user_effective_permissions(current_user)

        missing_permissions = []
        for perm in required_permissions:
            if perm not in user_permissions:
                missing_permissions.append(perm.value)

        if missing_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permissions: {', '.join(missing_permissions)}",
            )
        return current_user

    return permission_checker


def require_any_permission(*required_permissions: Permission):
    """
    Dependency factory that checks if user has ANY of the required permissions.

    Usage:
        @router.get("/", dependencies=[Depends(require_any_permission(
            Permission.BORROWS_READ,
            Permission.BORROWS_READ_ALL
        ))])
        def list_borrows(...):
            ...
    """

    def permission_checker(current_user: CurrentUser):
        user_permissions = get_user_effective_permissions(current_user)

        if not any(perm in user_permissions for perm in required_permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of: {', '.join(p.value for p in required_permissions)}",
            )
        return current_user

    return permission_checker
