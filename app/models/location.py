from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func

from app.config.database import Base


class Location(Base):

    __tablename__ = "locations"

    id = Column(Integer, primary_key=True)

    country = Column(String(100), nullable=False)

    city = Column(String(100))

    office_type = Column(String(100))

    address = Column(String(255))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )