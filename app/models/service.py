from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class Service(Base):

    __tablename__ = "services"

    id = Column(Integer, primary_key=True)

    service_name = Column(String(200), unique=True)

    short_description = Column(Text)

    detailed_description = Column(Text)

    business_value = Column(Text)

    status = Column(String(50))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    updated_at = Column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now()
    )

    capabilities = relationship(
        "Capability",
        back_populates="service",
        cascade="all, delete"
    )