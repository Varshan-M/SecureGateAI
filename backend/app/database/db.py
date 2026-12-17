from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from securegate_engine.config.settings import get_settings

settings = get_settings()
engine = create_engine(
    settings.securegate_db_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
