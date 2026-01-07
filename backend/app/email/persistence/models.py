import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from sqlmodel import JSON, Column, Field, Relationship, SQLModel


class EmailTemplate(SQLModel, table=True):
    __tablename__ = "emailtemplate"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=255)
    slug: str = Field(max_length=100, unique=True, index=True)
    subject: str = Field(max_length=500)
    description: str | None = Field(default=None, max_length=1000)
    json_content: str  # Unlayer JSON design
    html_content: str  # Rendered HTML
    required_variables: list[str] = Field(default=[], sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationship
    histories: list["EmailHistory"] = Relationship(back_populates="template")

class EmailHistoryStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class EmailHistory(SQLModel, table=True):
    __tablename__ = "emailhistory"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    to: str
    template_id: uuid.UUID = Field(foreign_key="emailtemplate.id")
    template: EmailTemplate = Relationship(back_populates="histories")

    context: dict[str, Any] = Field(sa_column=Column(JSON))

    status: EmailHistoryStatus = Field(default=EmailHistoryStatus.PENDING)
    error: str | None = None

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    sent_at: datetime | None = None
