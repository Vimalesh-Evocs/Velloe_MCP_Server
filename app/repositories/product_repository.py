from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):

    def __init__(self):
        super().__init__(Product)

    def get_all_products(self, db: Session):

        return db.query(Product).all()

    def get_product(
        self,
        db: Session,
        product_name: str
    ):

        return (
            db.query(Product)
            .options(
                joinedload(Product.features)
            )
            .filter(
                Product.product_name.ilike(product_name)
            )
            .first()
        )


product_repository = ProductRepository()