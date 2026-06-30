from pydantic import BaseModel


class ContactSchema(BaseModel):
    type: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    linkedin: str | None = None
    youtube: str | None = None
