
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "smart_reg.db"


# Create database connection
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# Create database base
Base = declarative_base()


# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Initialize database
def init_db():

    # Import models so SQLAlchemy knows the tables
    from backend import models

    # Create all database tables
    Base.metadata.create_all(bind=engine)

    print("Database connected successfully!")
    print("All tables created successfully!")


if __name__ == "__main__":
    init_db()
