from app.repositories.product_repository import product_repository
from app.repositories.product_feature_repository import product_feature_repository


class ProductService:

    def get_all_products(self, db):
        return product_repository.get_all(db)

    def get_product_details(self, db, product_name: str):

        product = product_repository.get_by_name(db, product_name)

        if not product:
            return None

        features = product_feature_repository.get_by_product_id(db, product.id)

        return {
            "product": product,
            "features": features
        }


product_service = ProductService()