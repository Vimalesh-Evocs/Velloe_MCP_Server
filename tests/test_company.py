from app.services.company_service import company_service
from app.config.database import SessionLocal


def test_company():
    db = SessionLocal()

    result = company_service.get_company_profile(db)

    assert result is not None
    assert result.name == "VELLOE"

    db.close()