from app.mcp.server import mcp
from app.utils.db_helper import get_db
from app.services.service_service import service_service
from app.schemas.service_schema import ServiceSchema, ServiceDetailSchema


@mcp.tool()
def get_services():

    with get_db() as db:

        services = service_service.get_all_services(db)

        return [
            ServiceSchema(
                id=s.id,
                name=s.service_name,
                description=s.detailed_description,
                business_value=s.business_value
            ).model_dump()
            for s in services
        ]


@mcp.tool()
def get_service_details(service_name: str):

    with get_db() as db:

        result = service_service.get_service_details(db, service_name)

        if not result:
            return {"error": "Service not found"}

        service = result["service"]
        capabilities = result["capabilities"]

        return ServiceDetailSchema(
            service={
                "id": service.id,
                "name": service.service_name,
                "description": service.short_description,
                "business_value": service.business_value
            },
            capabilities=[
                {
                    "name": c.capability_name,
                    "description": c.description
                }
                for c in capabilities
            ]
        ).model_dump()
