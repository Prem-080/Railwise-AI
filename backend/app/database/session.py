"""Engine + session factory. Works with Neon Postgres or SQLite via DATABASE_URL."""

from collections.abc import Generator
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

_settings = get_settings()

# SQLite needs check_same_thread=False for FastAPI threadpool endpoints.
# Postgres gets a hard connect timeout so a suspended/offline Neon compute fails
# fast with a clear error instead of hanging every request.
_connect_args = (
    {"check_same_thread": False}
    if _settings.database_url.startswith("sqlite")
    else {"connect_timeout": 5}
)


def normalize_postgres_dsn(url: str) -> str:
    """Sanitize a Postgres/Neon DSN for psycopg (v3).

    Neon's "pooler" connection strings may carry options psycopg3 does not
    understand (e.g. ``pool=disabled``), which fail with
    ``invalid connection option "pool"``. We drop unknown query parameters and
    point the pooled host at the direct compute endpoint.
    """
    if not url.startswith("postgres"):
        return url
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if "pooler" in host:
        # Rewrite e.g. ep-abc123-pooler.us-east-1.aws.neon.tech -> ep-abc123.us-east-1...
        parsed = parsed._replace(netloc=parsed.netloc.replace("-pooler.", "."))
    # Keep only options libpq understands; drop anything else (e.g. "pool").
    keep = {k: v for k, v in parse_qsl(parsed.query) if k not in {"pool"}}
    return urlunparse(parsed._replace(query=urlencode(keep)))


engine = create_engine(
    normalize_postgres_dsn(_settings.database_url), pool_pre_ping=True, connect_args=_connect_args
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
