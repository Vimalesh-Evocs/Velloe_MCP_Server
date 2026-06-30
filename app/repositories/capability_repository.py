from sqlalchemy.orm import Session

from app.models.capability import Capability
from app.repositories.base_repository import BaseRepository


class CapabilityRepository(BaseRepository[Capability]):

    def __init__(self):
        super().__init__(Capability)

    def get_by_service_id(self, db: Session, service_id: int):
        return (
            db.query(Capability)
            .filter(Capability.service_id == service_id)
            .all()
        )


capability_repository = CapabilityRepository()