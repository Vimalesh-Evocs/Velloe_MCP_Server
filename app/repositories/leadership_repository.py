from sqlalchemy.orm import Session

from app.models.leadership import Leadership
from app.repositories.base_repository import BaseRepository


class LeadershipRepository(BaseRepository[Leadership]):

    def __init__(self):
        super().__init__(Leadership)

    def get_all_leaders(self, db: Session):
        return (
            db.query(Leadership)
            .order_by(Leadership.display_order)
            .all()
        )

    def get_ceo(self, db: Session):
        return (
            db.query(Leadership)
            .filter(
                Leadership.designation.ilike("%CEO%")
            )
            .first()
        )


leadership_repository = LeadershipRepository()