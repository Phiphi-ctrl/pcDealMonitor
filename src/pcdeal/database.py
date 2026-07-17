from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_database_path
from .models import Base


def database_url(db_path: str | Path | None = None) -> str:
    path = get_database_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{path}"


def create_database_engine(db_path: str | Path | None = None) -> Engine:
    return create_engine(database_url(db_path), future=True)


def initialize_database(db_path: str | Path | None = None) -> Engine:
    engine = create_database_engine(db_path)
    Base.metadata.create_all(engine)
    return engine


@contextmanager
def session_scope(db_path: str | Path | None = None) -> Iterator[Session]:
    engine = initialize_database(db_path)
    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
        future=True,
    )
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()
