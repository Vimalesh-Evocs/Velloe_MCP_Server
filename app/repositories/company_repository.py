from sqlalchemy.orm import Session
from app.models.company import Company


class CompanyRepository:

    def get_company(self, db: Session):
        return db.query(Company).first()


company_repository = CompanyRepository()