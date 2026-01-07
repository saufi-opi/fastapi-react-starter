from sqlmodel import Session, create_engine, select

from app.users import api as users_api
from app.users.permissions import UserRole
from app.core.config import settings
from app.items.persistence.models import Item  # noqa: F401
from app.users.persistence.models import User, UserStatus
from app.users.presentation.schemas import UserCreate

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))


# make sure all SQLModel models are imported (app.models) before initializing DB
# otherwise, SQLModel might fail to initialize relationships properly
# for more details: https://github.com/fastapi/full-stack-fastapi-template/issues/28


def init_db(session: Session) -> None:
    # Tables should be created with Alembic migrations
    # But if you don't want to use migrations, create
    # the tables un-commenting the next lines
    # from sqlmodel import SQLModel

    # This works because the models are already imported and registered from app.models
    # SQLModel.metadata.create_all(engine)

    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
            role=UserRole.SUPERUSER,
            status=UserStatus.ACTIVE,
        )
        user = users_api.create_user(session=session, user_create=user_in)

    # Migrate email templates to database
    from app.email import api as email_api
    email_api.migrate_file_templates_to_db(session)
