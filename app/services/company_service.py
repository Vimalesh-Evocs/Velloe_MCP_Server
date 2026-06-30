from app.repositories.company_repository import company_repository


class CompanyService:

    def get_company_profile(self, db):

        company = company_repository.get_company(db)

        if not company:
            return None

        return company


company_service = CompanyService()