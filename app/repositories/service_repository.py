from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.service import Service
from app.repositories.base_repository import BaseRepository


class ServiceRepository(BaseRepository[Service]):

    def __init__(self):
        super().__init__(Service)

    def get_all_services(self, db: Session):
        return db.query(Service).all()

    def get_service_by_name(self, db: Session, service_name: str):
        return (
            db.query(Service)
            .options(joinedload(Service.capabilities))
            .filter(Service.service_name.ilike(f"%{service_name}%"))
            .first()
        )


service_repository = ServiceRepository()