import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# SQLite by default; Postgres when DATABASE_URL is set (see docker-compose.yml)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tracelite.db")

# SQLite needs check_same_thread=False because FastAPI handles requests across threads
args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=args)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def get_db():
    """Yield a database session per request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
