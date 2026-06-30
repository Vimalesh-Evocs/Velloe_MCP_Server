from app.services.product_service import product_service
from app.config.database import SessionLocal


def test_products():
    db = SessionLocal()

    result = product_service.get_all_products(db)

    assert isinstance(result, list)

    db.close()