from sqlalchemy.orm import Session

from app.models.faq import FAQ
from app.repositories.base_repository import BaseRepository


class FAQRepository(BaseRepository[FAQ]):

    def __init__(self):
        super().__init__(FAQ)

    def search(
        self,
        db: Session,
        keyword: str
    ):

        return (
            db.query(FAQ)
            .filter(
                FAQ.question.ilike(f"%{keyword}%")
            )
            .all()
        )


faq_repository = FAQRepository()