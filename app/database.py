
import os
import shutil
import sys
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent


def get_database_path() -> Path:
    """
    Development:
        Use the existing project database.

    Installed desktop application:
        Use a persistent database in Windows LocalAppData.
    """

    if not getattr(sys, "frozen", False):
        return BASE_DIR / "deutschpath.db"

    local_app_data = Path(
        os.environ.get(
            "LOCALAPPDATA",
            str(Path.home() / "AppData" / "Local"),
        )
    )

    data_dir = local_app_data / "DeutschPathMini"
    data_dir.mkdir(parents=True, exist_ok=True)

    destination = data_dir / "deutschpath.db"

    # Copy the packaged database only on first launch.
    # Never overwrite existing learning progress.
    if not destination.exists():
        bundled_database = (
            Path(sys._MEIPASS) / "deutschpath.db"
        )

        if bundled_database.is_file():
            shutil.copy2(bundled_database, destination)

    return destination


# SQLite database file
DATABASE_PATH = get_database_path()

# Database connection URL
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


# Create SQLAlchemy database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


# Create database session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Database session dependency
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
