from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func

from app.config.database import Base


class Contact(Base):

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True)

    contact_type = Column(String(100))

    email = Column(String(150))

    phone = Column(String(50))

    website = Column(String(255))

    linkedin = Column(String(255))

    youtube = Column(String(255))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )
