from pydantic import BaseModel
from typing import List


class ProductFeatureSchema(BaseModel):
    name: str | None = None
    description: str | None = None


class ProductSchema(BaseModel):
    id: int
    name: str | None = None
    category: str | None = None
    description: str | None = None


class ProductDetailSchema(BaseModel):
    product: ProductSchema
    features: List[ProductFeatureSchema]
