from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class CaseStudy(Base):

    __tablename__ = "case_studies"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255), nullable=False)

    industry = Column(String(150))

    customer_type = Column(String(150))

    challenge = Column(Text)

    solution = Column(Text)

    implementation = Column(Text)

    outcome = Column(Text)

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    results = relationship(
        "CaseStudyResult",
        back_populates="case_study",
        cascade="all, delete-orphan"
    )
