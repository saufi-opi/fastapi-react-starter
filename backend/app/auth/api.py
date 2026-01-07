from app.auth.workflow import security

def get_password_hash(password: str) -> str:
    """Get password hash."""
    return security.get_password_hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password."""
    return security.verify_password(plain_password, hashed_password)
