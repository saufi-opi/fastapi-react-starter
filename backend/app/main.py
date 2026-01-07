import logging

import sentry_sdk
from fastapi import FastAPI
from fastapi.concurrency import asynccontextmanager
from fastapi.routing import APIRoute
from fastapi_limiter import FastAPILimiter
from starlette.middleware.cors import CORSMiddleware

from app.auth.presentation.router import router as auth_router
from app.core.config import settings
from app.core.ratelimit import init_rate_limiter
from app.email.presentation.router import router as email_router
from app.items.presentation.router import router as items_router
from app.users.presentation.router import router as users_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def custom_generate_unique_id(route: APIRoute) -> str:
    return f"{route.tags[0]}-{route.name}"

if settings.SENTRY_DSN and settings.ENVIRONMENT != "local":
    sentry_sdk.init(dsn=str(settings.SENTRY_DSN), enable_tracing=True)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Startup
    logger.info("Application startup")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"API Version: {settings.API_V1_STR}")

    # Init Rate Limiter (skip in testing environment)
    if settings.RATE_LIMIT_ENABLED:
        try:
            await init_rate_limiter()
            logger.info("Rate limiter initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize rate limiter: {e}")
    else:
        logger.info("Rate limiting disabled (testing environment)")

    yield
    # Shutdown: Clean up resources
    logger.info("Application shutdown")
    if settings.RATE_LIMIT_ENABLED:
        await FastAPILimiter.close()

    from app.core.db import engine

    engine.dispose()

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)

# Set all CORS enabled origins
if settings.all_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.all_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(users_router, prefix=settings.API_V1_STR)
app.include_router(items_router, prefix=settings.API_V1_STR)
app.include_router(email_router, prefix=settings.API_V1_STR)
