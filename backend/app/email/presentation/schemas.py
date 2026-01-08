import uuid
from datetime import datetime
from typing import Any

from sqlmodel import Field, SQLModel


# Base schema
class EmailTemplateBase(SQLModel):
    name: str = Field(max_length=255)
    slug: str = Field(max_length=100)
    subject: str = Field(max_length=500)
    description: str | None = Field(default=None, max_length=1000)
    required_variables: list[str] = Field(default_factory=list)


# Create schema
class EmailTemplateCreate(EmailTemplateBase):
    json_content: str
    html_content: str


# Update schema (all optional)
class EmailTemplateUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=255)
    slug: str | None = Field(default=None, max_length=100)
    subject: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=1000)
    json_content: str | None = None
    html_content: str | None = None
    required_variables: list[str] | None = None


# Public schema
class EmailTemplatePublic(EmailTemplateBase):
    id: uuid.UUID
    json_content: str
    html_content: str
    created_at: datetime
    updated_at: datetime


# List response
class EmailTemplatesPublic(SQLModel):
    data: list[EmailTemplatePublic]
    count: int


# Test send schema
class EmailTemplateTestSend(SQLModel):
    template_id: uuid.UUID
    recipient_email: str = Field(regex=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    context: dict[str, Any] = Field(default_factory=dict)

