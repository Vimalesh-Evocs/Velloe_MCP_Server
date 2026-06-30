from pydantic import BaseModel


class LocationSchema(BaseModel):
    country: str
    city: str | None = None
    office_type: str | None = None
    address: str | None = None
