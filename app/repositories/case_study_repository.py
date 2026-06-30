from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.case_study import CaseStudy
from app.repositories.base_repository import BaseRepository


class CaseStudyRepository(BaseRepository[CaseStudy]):

    def __init__(self):
        super().__init__(CaseStudy)

    def get_case_studies(self, db: Session):

        return db.query(CaseStudy).all()

    def get_case_study(
        self,
        db: Session,
        title: str
    ):

        return (
            db.query(CaseStudy)
            .options(
                joinedload(CaseStudy.results)
            )
            .filter(
                CaseStudy.title.ilike(title)
            )
            .first()
        )


case_study_repository = CaseStudyRepository()