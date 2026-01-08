import json
import logging
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import emails  # type: ignore
from jinja2 import Template
from sqlmodel import Session, func, select

from app.core.config import settings
from app.core.query_builder import QueryBuilder
from app.core.schemas import PaginationParams, SortParams
from app.email.persistence.models import EmailHistory, EmailHistoryStatus, EmailTemplate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EmailData:
    html_content: str
    subject: str


def render_email_template(*, template_name: str, context: dict[str, Any]) -> str:
    template_str = (
        Path(__file__).parent.parent / "email-templates" / "build" / template_name
    ).read_text()
    html_content = Template(template_str).render(context)
    return html_content

# TODO: queue this function
def send_email(
    *,
    email_to: str,
    subject: str = "",
    html_content: str = "",
) -> None:
    assert settings.emails_enabled, "no provided configuration for email variables"
    message = emails.Message(
        subject=subject,
        html=html_content,
        mail_from=(settings.EMAILS_FROM_NAME, settings.EMAILS_FROM_EMAIL),
    )
    smtp_options = {"host": settings.SMTP_HOST, "port": settings.SMTP_PORT}
    if settings.SMTP_TLS:
        smtp_options["tls"] = True
    elif settings.SMTP_SSL:
        smtp_options["ssl"] = True
    if settings.SMTP_USER:
        smtp_options["user"] = settings.SMTP_USER
    if settings.SMTP_PASSWORD:
        smtp_options["password"] = settings.SMTP_PASSWORD
    response = message.send(to=email_to, smtp=smtp_options)
    logger.info(f"send email result: {response}")


def generate_test_email(email_to: str, *, session: Session | None = None) -> EmailData:
    project_name = settings.PROJECT_NAME
    context = {"project_name": settings.PROJECT_NAME, "email": email_to}

    # Try to get from database if session provided
    if session:
        template = get_template_by_slug(session=session, slug="test_email")
        if template:
            html_content = render_email_template_from_db(
                template=template, context=context
            )
            subject = Template(template.subject).render(context)
            return EmailData(html_content=html_content, subject=subject)

    # Fallback to file-based template
    subject = f"{project_name} - Test email"
    html_content = render_email_template(
        template_name="test_email.html",
        context=context,
    )
    return EmailData(html_content=html_content, subject=subject)


def generate_reset_password_email(
    email_to: str, email: str, token: str, *, session: Session | None = None
) -> EmailData:
    project_name = settings.PROJECT_NAME
    link = f"{settings.FRONTEND_HOST}/reset-password?token={token}"
    context = {
        "project_name": settings.PROJECT_NAME,
        "username": email,
        "email": email_to,
        "valid_hours": settings.EMAIL_RESET_TOKEN_EXPIRE_HOURS,
        "link": link,
    }

    # Try to get from database if session provided
    if session:
        template = get_template_by_slug(session=session, slug="reset_password")
        if template:
            html_content = render_email_template_from_db(
                template=template, context=context
            )
            subject = Template(template.subject).render(context)
            return EmailData(html_content=html_content, subject=subject)

    # Fallback to file-based template
    subject = f"{project_name} - Password recovery for user {email}"
    html_content = render_email_template(
        template_name="reset_password.html",
        context=context,
    )
    return EmailData(html_content=html_content, subject=subject)


def generate_new_account_email(
    email_to: str, username: str, password: str, *, session: Session | None = None
) -> EmailData:
    project_name = settings.PROJECT_NAME
    context = {
        "project_name": settings.PROJECT_NAME,
        "username": username,
        "password": password,
        "email": email_to,
        "link": settings.FRONTEND_HOST,
    }

    # Try to get from database if session provided
    if session:
        template = get_template_by_slug(session=session, slug="new_account")
        if template:
            html_content = render_email_template_from_db(
                template=template, context=context
            )
            subject = Template(template.subject).render(context)
            return EmailData(html_content=html_content, subject=subject)

    # Fallback to file-based template
    subject = f"{project_name} - New account for user {username}"
    html_content = render_email_template(
        template_name="new_account.html",
        context=context,
    )
    return EmailData(html_content=html_content, subject=subject)


# Database template functions


def get_template_by_slug(*, session: Session, slug: str) -> EmailTemplate | None:
    """Get template by slug from database"""
    statement = select(EmailTemplate).where(EmailTemplate.slug == slug)
    statement = select(EmailTemplate).where(EmailTemplate.slug == slug)
    return session.exec(statement).first()


def list_templates(
    *,
    session: Session,
    pagination: PaginationParams,
    sorting: SortParams,
    search: str | None = None,
) -> dict:
    """List all email templates with pagination and search"""
    builder = QueryBuilder(EmailTemplate, session)
    builder.paginate(pagination)
    builder.sort(
        sorting,
        sort_columns={
            "name": EmailTemplate.name,
            "slug": EmailTemplate.slug,
            "created_at": EmailTemplate.created_at,
            "updated_at": EmailTemplate.updated_at,
        },
        default_sort_column=EmailTemplate.name,
    )
    builder.search(search, [EmailTemplate.name, EmailTemplate.slug])

    return builder.execute()


def render_email_template_from_db(
    *, template: EmailTemplate, context: dict[str, Any]
) -> str:
    """Render template from database using Jinja2"""
    html_content = Template(template.html_content).render(context)
    return html_content


def validate_template_context(template: EmailTemplate, context: dict) -> list[str]:
    """Returns list of missing required variables"""
    if not template.required_variables:
        return []

    required = (
        set(json.loads(template.required_variables))
        if isinstance(template.required_variables, str)
        else set(template.required_variables)
    )
    provided = set(context.keys())
    missing = required - provided
    return list(missing)


def create_email_history_record(
    *,
    session: Session,
    template_id: uuid.UUID,
    to: str,
    context: dict,
    status: EmailHistoryStatus = EmailHistoryStatus.PENDING,
) -> EmailHistory:
    """Create email history record"""
    history = EmailHistory(
        template_id=template_id, to=to, context=context, status=status
    )
    session.add(history)
    session.commit()
    session.refresh(history)
    return history


def migrate_file_templates_to_db(session: Session) -> None:
    """Migrate MJML templates to database if EmailTemplate table is empty"""
    # Check if templates already exist
    existing_count = session.exec(select(func.count(EmailTemplate.id))).one()
    if existing_count > 0:
        logger.info("Email templates already exist in database, skipping migration")
        return

    # Define template mappings (slug -> filename -> subject)
    templates = [
        {
            "slug": "reset_password",
            "name": "Password Reset",
            "subject": "{{ project_name }} - Password recovery for user {{ username }}",
            "filename": "reset_password.html",
        },
        {
            "slug": "new_account",
            "name": "New Account Welcome",
            "subject": "{{ project_name }} - New account for user {{ username }}",
            "filename": "new_account.html",
        },
        {
            "slug": "test_email",
            "name": "Test Email",
            "subject": "{{ project_name }} - Test email",
            "filename": "test_email.html",
        },
    ]

    # Read HTML from file and create templates
    for template_def in templates:
        html_path = (
            Path(__file__).parent.parent
            / "email-templates"
            / "build"
            / template_def["filename"]
        )
        html_content = html_path.read_text()

        # Create template (without JSON since we don't have Unlayer design)
        template = EmailTemplate(
            name=template_def["name"],
            slug=template_def["slug"],
            subject=template_def["subject"],
            html_content=html_content,
            json_content="{}",  # Empty JSON - these are legacy templates
        )
        session.add(template)

    session.commit()
    logger.info(f"Migrated {len(templates)} file-based templates to database")
