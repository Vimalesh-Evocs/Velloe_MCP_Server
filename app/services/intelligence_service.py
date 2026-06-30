from app.repositories.faq_repository import faq_repository
from app.repositories.knowledge_repository import knowledge_repository
from app.repositories.case_study_repository import case_study_repository


class IntelligenceService:

    def search_faq(self, db, query: str):
        return faq_repository.search(db, query)

    def search_knowledge(self, db, query: str):
        return knowledge_repository.search(db, query)

    def get_case_studies(self, db):
        return case_study_repository.get_all(db)


intelligence_service = IntelligenceService()