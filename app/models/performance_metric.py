from sqlalchemy import Column, Integer, String, Text

from app.config.database import Base


class PerformanceMetric(Base):

    __tablename__ = "performance_metrics"

    id = Column(Integer, primary_key=True)

    metric_name = Column(String(150))

    metric_value = Column(String(150))

    description = Column(Text)