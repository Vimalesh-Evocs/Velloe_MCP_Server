from sqlalchemy.orm import Session

from app.models.product_feature import ProductFeature
from app.repositories.base_repository import BaseRepository


class ProductFeatureRepository(BaseRepository[ProductFeature]):

    def __init__(self):
        super().__init__(ProductFeature)

    def get_features(self, db: Session, product_id: int):
        return (
            db.query(ProductFeature)
            .filter(ProductFeature.product_id == product_id)
            .all()
        )

    def get_by_product_id(self, db: Session, product_id: int):
        return self.get_features(db, product_id)


product_feature_repository = ProductFeatureRepository()
