from typing import Any
from sqlmodel import Session
from app.email.workflow import service

def send_email(*, email_to: str, subject: str = "", html_content: str = "") -> None:
    """Send email."""
    service.send_email(email_to=email_to, subject=subject, html_content=html_content)

def generate_reset_password_email(
    email_to: str, email: str, token: str, *, session: Session | None = None
) -> Any:
    """Generate reset password email data."""
    return service.generate_reset_password_email(email_to=email_to, email=email, token=token, session=session)

def generate_new_account_email(
    email_to: str, username: str, password: str, *, session: Session | None = None
) -> Any:
    """Generate new account email data."""
    return service.generate_new_account_email(email_to=email_to, username=username, password=password, session=session)

def migrate_file_templates_to_db(session: Session) -> None:
    """Migrate file templates."""
    service.migrate_file_templates_to_db(session)
