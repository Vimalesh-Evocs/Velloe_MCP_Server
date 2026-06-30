from sqlalchemy.orm import Session

from app.models.operational_principle import OperationalPrinciple
from app.repositories.base_repository import BaseRepository


class OperationalPrincipleRepository(
    BaseRepository[OperationalPrinciple]
):

    def __init__(self):
        super().__init__(OperationalPrinciple)

    def get_all_principles(self, db: Session):
        return db.query(OperationalPrinciple).all()


operational_principle_repository = OperationalPrincipleRepository()