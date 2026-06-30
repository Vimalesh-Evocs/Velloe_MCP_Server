from app.mcp.server import mcp
from app.utils.db_helper import get_db
from app.services.core_service import core_service
from app.schemas.location_schema import LocationSchema


@mcp.tool()
def get_global_locations():

    with get_db() as db:

        return [
            LocationSchema(
                country=l.country,
                city=l.city,
                office_type=l.office_type,
                address=l.address
            ).model_dump()
            for l in core_service.get_locations(db)
        ]
