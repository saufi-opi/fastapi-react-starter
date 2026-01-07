# Users module exceptions

from fastapi import HTTPException, status

from app.users.constants import USER_ERROR_MESSAGES


class UserAlreadyExistsError(HTTPException):
    """Raised when a user with the same email already exists."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=USER_ERROR_MESSAGES.EMAIL_EXISTS,
        )


class UserNotFoundError(HTTPException):
    """Raised when a user is not found."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=USER_ERROR_MESSAGES.USER_NOT_FOUND,
        )


class InsufficientPrivilegesError(HTTPException):
    """Raised when user doesn't have sufficient privileges."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=USER_ERROR_MESSAGES.INSUFFICIENT_PRIVILEGES,
        )


class CannotDeleteSelfError(HTTPException):
    """Raised when superuser tries to delete themselves."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=USER_ERROR_MESSAGES.CANNOT_DELETE_SELF,
        )


class IncorrectPasswordError(HTTPException):
    """Raised when password is incorrect."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=USER_ERROR_MESSAGES.INCORRECT_PASSWORD,
        )


class SamePasswordError(HTTPException):
    """Raised when new password is the same as current password."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=USER_ERROR_MESSAGES.SAME_PASSWORD,
        )
