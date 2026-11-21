import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Resolve DATABASE_URL from env at import time
_database_url = os.getenv("DATABASE_URL", "sqlite:///./data/clipforge.db")

# Ensure data directory exists for SQLite
if _database_url.startswith("sqlite"):
    _db_path = _database_url.replace("sqlite:///", "")
    os.makedirs(os.path.dirname(os.path.abspath(_db_path)), exist_ok=True)

engine = create_engine(
    _database_url,
    connect_args={"check_same_thread": False} if "sqlite" in _database_url else {},
    echo=os.getenv("APP_ENV", "development") == "development",
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
