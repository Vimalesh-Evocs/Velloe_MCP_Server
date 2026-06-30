from sqlalchemy.orm import Session

from app.models.case_study_result import CaseStudyResult
from app.repositories.base_repository import BaseRepository


class CaseStudyResultRepository(BaseRepository[CaseStudyResult]):

    def __init__(self):
        super().__init__(CaseStudyResult)

    def get_results(self, db: Session, case_study_id: int):
        return (
            db.query(CaseStudyResult)
            .filter(
                CaseStudyResult.case_study_id == case_study_id
            )
            .all()
        )

    def get_by_case_id(self, db: Session, case_study_id: int):
        return self.get_results(db, case_study_id)


case_study_result_repository = CaseStudyResultRepository()
