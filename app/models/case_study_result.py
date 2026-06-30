from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.config.database import Base


class CaseStudyResult(Base):

    __tablename__ = "case_study_results"

    id = Column(Integer, primary_key=True)

    case_study_id = Column(
        Integer,
        ForeignKey("case_studies.id"),
        nullable=False
    )

    metric_name = Column(String(150))

    metric_value = Column(String(150))

    case_study = relationship(
        "CaseStudy",
        back_populates="results"
    )