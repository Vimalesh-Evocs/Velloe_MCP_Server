from app.services.service_service import service_service
from app.config.database import SessionLocal


def test_services():
    db = SessionLocal()

    result = service_service.get_all_services(db)

    assert len(result) > 0

    db.close()