from sqlalchemy.orm import Session

from app.models.knowledge_page import KnowledgePage
from app.repositories.base_repository import BaseRepository


class KnowledgeRepository(BaseRepository[KnowledgePage]):

    def __init__(self):
        super().__init__(KnowledgePage)

    def search(
        self,
        db: Session,
        keyword: str
    ):

        return (
            db.query(KnowledgePage)
            .filter(
                KnowledgePage.content.ilike(f"%{keyword}%")
            )
            .all()
        )


knowledge_repository = KnowledgeRepository()