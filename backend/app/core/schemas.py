
from fastapi import Query
from sqlmodel import SQLModel


# Generic message
class Message(SQLModel):
    message: str

# Pagination parameters
class PaginationParams:
    """
    Pagination parameters for list endpoints.

    Attributes:
        skip: Number of records to skip (offset)
        limit: Maximum number of records to return
    """

    def __init__(
        self,
        skip: int = Query(default=0, ge=0, description="Number of records to skip"),
        limit: int = Query(
            default=100, ge=0, le=1000, description="Maximum records to return"
        ),
    ):
        self.skip = skip
        self.limit = limit

# Sorting parameters
class SortParams:
    """
    Sorting parameters for list endpoints.

    Supports a sort string with optional "-" prefix for descending order.
    Example: "name" (ascending), "-created_at" (descending)

    Attributes:
        sort: Raw sort string from query
        field: The field name (without prefix)
        descending: True if sort should be descending
    """

    def __init__(
        self,
        sort: str = Query(
            default="created_at",
            description="Sort field. Prefix with - for descending (e.g., '-created_at')",
        ),
    ):
        self.sort = sort
        self.descending = sort.startswith("-")
        self.field = sort.lstrip("+-")

# Search parameters
class SearchParams:
    """
    Search parameter for list endpoints.

    Attributes:
        q: Search query string (None if not provided)
    """

    def __init__(
        self,
        q: str | None = Query(
            default=None, description="Search query for text fields"
        ),
    ):
        self.q = q


