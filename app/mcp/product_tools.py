from app.mcp.server import mcp
from app.utils.db_helper import get_db
from app.services.product_service import product_service
from app.schemas.product_schema import ProductSchema, ProductDetailSchema


@mcp.tool()
def get_products():

    with get_db() as db:

        products = product_service.get_all_products(db)

        return [
            ProductSchema(
                id=p.id,
                name=p.product_name,
                category=p.category,
                description=p.description
            ).model_dump()
            for p in products
        ]


@mcp.tool()
def get_product_details(product_name: str):

    with get_db() as db:

        result = product_service.get_product_details(db, product_name)

        if not result:
            return {"error": "Product not found"}

        product = result["product"]
        features = result["features"]

        return ProductDetailSchema(
            product={
                "id": product.id,
                "name": product.product_name,
                "category": product.category,
                "description": product.description
            },
            features=[
                {
                    "name": f.feature_name,
                    "description": f.feature_description
                }
                for f in features
            ]
        ).model_dump()
