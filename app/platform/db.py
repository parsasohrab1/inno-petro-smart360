from __future__ import annotations

import os
from threading import Lock
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

class Base(DeclarativeBase):
    pass

def database_url() -> str:
    if os.getenv("APP_ENV", "").lower() == "test":
        return os.getenv("TEST_DATABASE_URL", "sqlite:///./petromind360-platform-test.db")
    return os.getenv("DATABASE_URL", "sqlite:///./petromind360-platform.db")

def build_engine(url: str | None = None):
    target = url or database_url()
    kwargs = {"pool_pre_ping": True}
    if target.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(target, **kwargs)

engine = build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
_schema_lock = Lock()
_schema_ready = False

def get_db():
    global _schema_ready
    from app.platform import models  # noqa: F401
    environment = os.getenv("APP_ENV", "development").lower()
    if environment in {"test", "development", "dev"} and not _schema_ready:
        with _schema_lock:
            if not _schema_ready:
                Base.metadata.create_all(bind=engine)
                _schema_ready = True
    # Production/staging schemas are created only by reviewed Alembic migrations.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
