# Users module constants
from enum import Enum

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 40
MAX_EMAIL_LENGTH = 255
MAX_FULL_NAME_LENGTH = 255

class USER_ERROR_MESSAGES(str, Enum):
    EMAIL_EXISTS: str = "The user with this email already exists in the system."
    USER_NOT_FOUND: str = "The user with this id does not exist in the system"
    INSUFFICIENT_PRIVILEGES: str = "The user doesn't have enough privileges"
    CANNOT_DELETE_SELF: str = "Super users are not allowed to delete themselves"
    INCORRECT_PASSWORD: str = "Incorrect password"
    SAME_PASSWORD: str = "New password cannot be the same as the current one"
