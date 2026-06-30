from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.sql import func

from app.config.database import Base


class Company(Base):

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    tagline = Column(Text)

    about = Column(Text)

    mission = Column(Text)

    vision = Column(Text)

    headquarters = Column(String(200))

    parent_company = Column(String(200))

    initial_investment = Column(String(100))

    website = Column(String(255))

    linkedin = Column(String(255))

    youtube = Column(String(255))

    email = Column(String(150))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    updated_at = Column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now()
    )