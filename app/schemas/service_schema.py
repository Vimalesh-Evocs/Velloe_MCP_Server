from pydantic import BaseModel
from typing import List


class CapabilitySchema(BaseModel):
    name: str | None = None
    description: str | None = None


class ServiceSchema(BaseModel):
    id: int
    name: str | None = None
    description: str | None = None
    business_value: str | None = None


class ServiceDetailSchema(BaseModel):
    service: ServiceSchema
    capabilities: List[CapabilitySchema]
