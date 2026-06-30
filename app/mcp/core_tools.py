from app.mcp.server import mcp
from app.utils.db_helper import get_db
from app.services.core_service import core_service
from app.schemas.location_schema import LocationSchema
from app.schemas.contact_schema import ContactSchema


@mcp.tool()
def get_locations():

    with get_db() as db:

        locations = core_service.get_locations(db)

        return [
            LocationSchema(
                country=l.country,
                city=l.city,
                office_type=l.office_type,
                address=l.address
            ).model_dump()
            for l in locations
        ]


@mcp.tool()
def get_contacts():

    with get_db() as db:

        contacts = core_service.get_contacts(db)

        return [
            ContactSchema(
                type=c.contact_type,
                email=c.email,
                phone=c.phone,
                website=c.website,
                linkedin=c.linkedin,
                youtube=c.youtube
            ).model_dump()
            for c in contacts
        ]
