import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from jinja2 import Template
from sqlmodel import asc, col, desc, func, select

from app.auth.presentation.dependencies import get_current_active_superuser
from app.core.dependencies import SessionDep
from app.core.ratelimit import get_rate_limiter
from app.core.schemas import Message
from app.email.workflow import service
from app.email.persistence.models import EmailTemplate
from app.email.presentation.schemas import (
    EmailTemplateCreate,
    EmailTemplatePublic,
    EmailTemplateQueryParams,
    EmailTemplatesPublic,
    EmailTemplateTestSend,
    EmailTemplateUpdate,
)

router = APIRouter(
    prefix="/templates",
    tags=["templates"],
    dependencies=[
        Depends(get_current_active_superuser),
        Depends(get_rate_limiter(times=60, seconds=60)),
    ],
)


@router.get("/", response_model=EmailTemplatesPublic)
def read_templates(
    session: SessionDep,
    params: EmailTemplateQueryParams = Depends(),
) -> Any:
    """List all email templates with pagination and search"""
    query = select(EmailTemplate)

    # Search filter
    if params.search:
        search_term = f"%{params.search}%"
        query = query.where(
            col(EmailTemplate.name).ilike(search_term)
            | col(EmailTemplate.slug).ilike(search_term)
        )

    # Count total
    count_statement = select(func.count()).select_from(query.subquery())
    count = session.exec(count_statement).one()

    # Sort
    sort_column = {
        "name": EmailTemplate.name,
        "slug": EmailTemplate.slug,
        "created_at": EmailTemplate.created_at,
        "updated_at": EmailTemplate.updated_at,
    }.get(params.sort_field, EmailTemplate.name)

    if params.is_descending:
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Paginate
    query = query.offset(params.skip).limit(params.limit)
    templates = session.exec(query).all()

    return EmailTemplatesPublic(data=templates, count=count)


@router.post("/", response_model=EmailTemplatePublic)
def create_template(*, session: SessionDep, template_in: EmailTemplateCreate) -> Any:
    """Create new email template"""
    # Check if slug already exists
    existing = service.get_template_by_slug(session=session, slug=template_in.slug)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Template with slug '{template_in.slug}' already exists",
        )

    template = EmailTemplate.model_validate(template_in)
    session.add(template)
    session.commit()
    session.refresh(template)
    return template


@router.get("/{template_id}", response_model=EmailTemplatePublic)
def read_template(template_id: uuid.UUID, session: SessionDep) -> Any:
    """Get single template by ID"""
    template = session.get(EmailTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.patch("/{template_id}", response_model=EmailTemplatePublic)
def update_template(
    *,
    session: SessionDep,
    template_id: uuid.UUID,
    template_in: EmailTemplateUpdate,
) -> Any:
    """Update email template"""
    template = session.get(EmailTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Check slug uniqueness if being updated
    if template_in.slug and template_in.slug != template.slug:
        existing = service.get_template_by_slug(session=session, slug=template_in.slug)
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Template with slug '{template_in.slug}' already exists",
            )

    template_data = template_in.model_dump(exclude_unset=True)
    template_data["updated_at"] = datetime.now(timezone.utc)
    template.sqlmodel_update(template_data)
    session.add(template)
    session.commit()
    session.refresh(template)
    return template


@router.delete("/{template_id}")
def delete_template(template_id: uuid.UUID, session: SessionDep) -> Message:
    """Delete email template"""
    template = session.get(EmailTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Check if template is protected
    protected_slugs = ["reset_password", "new_account"]
    if template.slug in protected_slugs:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete protected template '{template.slug}'",
        )

    session.delete(template)
    session.commit()
    return Message(message="Template deleted successfully")


@router.post("/test-send")
def test_send_template(
    *, session: SessionDep, test_send: EmailTemplateTestSend
) -> Message:
    """Send test email with template"""
    template = session.get(EmailTemplate, test_send.template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Validate context has required variables
    missing = service.validate_template_context(template, test_send.context)
    if missing:
        raise HTTPException(
            status_code=400, detail=f"Missing required variables: {', '.join(missing)}"
        )

    # Render template
    try:
        html_content = service.render_email_template_from_db(
            template=template, context=test_send.context
        )
        subject = Template(template.subject).render(test_send.context)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Template rendering failed: {str(e)}"
        )

    # Send email
    try:
        service.send_email(
            email_to=test_send.recipient_email,
            subject=subject,
            html_content=html_content,
        )

        # Log to history (optional - won't fail if it errors)
        try:
            from app.email.persistence.models import EmailHistoryStatus

            service.create_email_history_record(
                session=session,
                template_id=template.id,
                to=test_send.recipient_email,
                context=test_send.context,
                status=EmailHistoryStatus.SENT,
            )
        except Exception:
            pass  # Don't fail test send if history logging fails

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

    return Message(message=f"Test email sent to {test_send.recipient_email}")
