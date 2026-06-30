from contextlib import contextmanager

from app.config.database import Base, SessionLocal, engine


@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
