from app.repositories.case_study_repository import case_study_repository
from app.repositories.case_study_result_repository import case_study_result_repository


class CaseStudyService:

    def get_all_case_studies(self, db):
        return case_study_repository.get_all(db)

    def get_case_study_details(self, db, title: str):

        case = case_study_repository.get_by_title(db, title)

        if not case:
            return None

        results = case_study_result_repository.get_by_case_id(db, case.id)

        return {
            "case_study": case,
            "results": results
        }


case_study_service = CaseStudyService()