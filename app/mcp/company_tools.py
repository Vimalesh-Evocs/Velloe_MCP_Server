from app.mcp.server import mcp
from app.utils.db_helper import get_db
from app.services.company_service import company_service
from app.schemas.company_schema import CompanySchema


@mcp.tool()
def get_company_info():

    with get_db() as db:

        company = company_service.get_company_profile(db)

        if not company:
            return {
                "status": "error",
                "message": "Company not found",
                "data": None
            }

        # 🔥 FINAL FIX: Schema mapping (IMPORTANT)
        return CompanySchema(
            name=company.name,
            tagline=company.tagline,
            about=company.about,
            mission=company.mission,
            vision=company.vision,
            headquarters=company.headquarters,
            website=company.website,
            linkedin=company.linkedin,
            youtube=company.youtube,
            email=company.email
        ).model_dump()


@mcp.tool()
def get_company_summary():

    with get_db() as db:

        company = company_service.get_company_profile(db)

        if not company:
            return "Company not found"

        return {
            "name": company.name,
            "tagline": company.tagline,
            "headquarters": company.headquarters
        }
