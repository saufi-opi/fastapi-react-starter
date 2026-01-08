from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm

from app.auth.workflow import service
from app.auth.presentation.dependencies import CurrentUser, get_current_active_superuser
from app.auth.presentation.schemas import LoginAccessToken, NewPassword, Token
from app.auth.workflow.security import (
    create_access_token,
    generate_password_reset_token,
    get_password_hash,
    verify_password_reset_token,
)
from app.core.config import settings
from app.core.dependencies import SessionDep
from app.core.ratelimit import get_rate_limiter
from app.core.schemas import Message
from app.email import api as email_api
from app.users import api as users_api
from app.users.persistence.models import UserStatus
from app.users.presentation.schemas import UserPublic

router = APIRouter(tags=["login"])


@router.post(
    "/login/access-token", dependencies=[Depends(get_rate_limiter(times=5, seconds=60))]
)
def login_access_token(session: SessionDep, body: LoginAccessToken) -> Token:
    """
    Token login, get an access token for future requests
    """
    user = service.authenticate(
        session=session, email=body.email, password=body.password
    )
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.status == UserStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Inactive user")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return Token(
        access_token=create_access_token(
            user.id, expires_delta=access_token_expires
        )
    )


@router.post("/login/access-token-swagger")
def login_access_token_swagger(
    session: SessionDep, form_data: OAuth2PasswordRequestForm = Depends()
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = service.authenticate(
        session=session, email=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.status == UserStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Inactive user")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return Token(
        access_token=create_access_token(
            user.id, expires_delta=access_token_expires
        )
    )


@router.post(
    "/login/test-token",
    response_model=UserPublic,
    dependencies=[Depends(get_rate_limiter(times=5, seconds=60))],
)
def test_token(current_user: CurrentUser) -> Any:
    """
    Test access token
    """
    return current_user


@router.post("/password-recovery/{email}")
def recover_password(email: str, session: SessionDep) -> Message:
    """
    Password Recovery
    """
    user = users_api.get_user_by_email(session=session, email=email)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this email does not exist in the system.",
        )
    elif not user.status == UserStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Inactive user")

    password_reset_token = generate_password_reset_token(email=email)
    email_data = email_api.generate_reset_password_email(
        email_to=user.email, email=email, token=password_reset_token, session=session
    )

    # TODO: queue this function
    email_api.send_email(
        email_to=user.email,
        subject=email_data.subject,
        html_content=email_data.html_content,
    )
    return Message(message="Password recovery email sent")


@router.post("/reset-password/")
def reset_password(session: SessionDep, body: NewPassword) -> Message:
    """
    Reset password
    """
    email = verify_password_reset_token(token=body.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid token")
    user = users_api.get_user_by_email(session=session, email=email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this email does not exist in the system.",
        )
    elif not user.status == UserStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Inactive user")

    hashed_password = get_password_hash(password=body.new_password)
    user.hashed_password = hashed_password
    session.add(user)
    session.commit()
    return Message(message="Password updated successfully")


@router.post(
    "/password-recovery-html-content/{email}",
    dependencies=[Depends(get_current_active_superuser)],
    response_class=HTMLResponse,
)
def recover_password_html_content(email: str, session: SessionDep) -> Any:
    """
    HTML Content for Password Recovery
    """
    user = users_api.get_user_by_email(session=session, email=email)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this username does not exist in the system.",
        )
    password_reset_token = generate_password_reset_token(email=email)
    email_data = email_api.generate_reset_password_email(
        email_to=user.email, email=email, token=password_reset_token, session=session
    )

    return HTMLResponse(
        content=email_data.html_content, headers={"subject:": email_data.subject}
    )
