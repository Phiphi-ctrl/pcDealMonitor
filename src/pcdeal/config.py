from pathlib import Path
import os


DEFAULT_DATABASE_PATH = Path("data/pcdeal.db")


def get_database_path(db_path: str | Path | None = None) -> Path:
    if db_path is not None:
        return Path(db_path)

    configured_path = os.environ.get("PCDEAL_DB_PATH")
    if configured_path:
        return Path(configured_path)

    return DEFAULT_DATABASE_PATH
