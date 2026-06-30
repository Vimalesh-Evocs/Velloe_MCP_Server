from app.repositories.service_repository import service_repository
from app.repositories.capability_repository import capability_repository


class ServiceService:

    def get_all_services(self, db):
        return service_repository.get_all_services(db)

    def get_service_details(self, db, service_name):

        service = service_repository.get_service_by_name(
            db,
            service_name
        )

        if not service:
            return None

        capabilities = capability_repository.get_by_service_id(
            db,
            service.id
        )

        return {
            "service": service,
            "capabilities": capabilities
        }


service_service = ServiceService()