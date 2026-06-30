from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.sql import func

from app.config.database import Base


class Leadership(Base):

    __tablename__ = "leadership"

    id = Column(Integer, primary_key=True)

    full_name = Column(String(150), nullable=False)

    designation = Column(String(150))

    department = Column(String(150))

    biography = Column(Text)

    linkedin_url = Column(String(255))

    email = Column(String(150))

    profile_image = Column(String(255))

    display_order = Column(Integer)

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )