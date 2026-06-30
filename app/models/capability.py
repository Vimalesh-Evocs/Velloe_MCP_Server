from sqlalchemy import Column, Integer, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class Capability(Base):

    __tablename__ = "capabilities"

    id = Column(Integer, primary_key=True)

    service_id = Column(
        Integer,
        ForeignKey("services.id")
    )

    capability_name = Column(String(200))

    description = Column(Text)

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    service = relationship(
        "Service",
        back_populates="capabilities"
    )