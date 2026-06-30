from app.repositories.location_repository import location_repository
from app.repositories.contact_repository import contact_repository
from app.repositories.performance_repository import performance_repository


class CoreService:

    def get_locations(self, db):
        return location_repository.get_all(db)

    def get_contacts(self, db):
        return contact_repository.get_all(db)

    def get_performance_metrics(self, db):
        return performance_repository.get_all(db)


core_service = CoreService()