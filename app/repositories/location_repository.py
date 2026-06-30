from sqlalchemy.orm import Session

from app.models.location import Location
from app.repositories.base_repository import BaseRepository


class LocationRepository(BaseRepository[Location]):

    def __init__(self):
        super().__init__(Location)

    def get_all_locations(self, db: Session):
        return db.query(Location).all()

    def get_by_country(self, db: Session, country: str):
        return (
            db.query(Location)
            .filter(Location.country.ilike(country))
            .all()
        )


location_repository = LocationRepository()