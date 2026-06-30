from sqlalchemy.orm import Session

from app.models.performance_metric import PerformanceMetric
from app.repositories.base_repository import BaseRepository


class PerformanceRepository(
    BaseRepository[PerformanceMetric]
):

    def __init__(self):
        super().__init__(PerformanceMetric)

    def get_all_metrics(self, db: Session):
        return db.query(PerformanceMetric).all()


performance_repository = PerformanceRepository()