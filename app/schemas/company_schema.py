from pydantic import BaseModel


class CompanySchema(BaseModel):
    name: str
    tagline: str | None = None
    about: str | None = None
    mission: str | None = None
    vision: str | None = None
    headquarters: str | None = None
    website: str | None = None
    linkedin: str | None = None
    youtube: str | None = None
    email: str | None = None
