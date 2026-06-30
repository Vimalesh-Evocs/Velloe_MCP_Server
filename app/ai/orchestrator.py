from app.ai.llm_client import llm_client
from app.ai.prompts import SYSTEM_PROMPT

from app.memory.chat_memory import chat_memory
from app.utils.db_helper import get_db

from app.services.company_service import company_service
from app.services.core_service import core_service
from app.services.service_service import service_service
from app.services.product_service import product_service
from app.services.case_study_service import case_study_service
from app.services.intelligence_service import intelligence_service
from app.repositories.capability_repository import capability_repository
from app.repositories.leadership_repository import leadership_repository
from app.mcp.db_tools import TABLE_MAP, db_tools


class VelloeAIOrchestrator:

    LLM_TIMEOUT_SECONDS = 20

    def serialize_model(self, model):
        if model is None:
            return None

        return {
            column.name: getattr(model, column.name)
            for column in model.__table__.columns
        }

    def serialize_models(self, models):
        return [self.serialize_model(model) for model in models]

    # ---------------------------------------------------
    # MAIN CHAT
    # ---------------------------------------------------
    def ask(self, question: str):

        chat_memory.add("user", question)

        context = self.execute_tool(question)

        answer = self.format_database_answer(question, context)

        if answer:
            chat_memory.add("assistant", answer)
            return answer

        history = chat_memory.get()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "system",
                "content": f"Database Context:\n{context}"
            }
        ]

        messages.extend(history)

        response = llm_client.generate(
            messages,
            timeout=self.LLM_TIMEOUT_SECONDS
        )

        if isinstance(response, dict) and "error" in response:
            answer = self.format_database_answer(question, context)
            chat_memory.add("assistant", answer)
            return answer

        answer = self.parse_response(response)

        if not answer or answer.startswith("LLM Error:"):
            answer = self.format_database_answer(question, context)

        chat_memory.add("assistant", answer)

        return answer

    def format_database_answer(self, question: str, context):
        if context is None:
            return None

        if isinstance(context, list):
            if not context:
                return "I could not find matching data in the database."

            if all(isinstance(item, str) for item in context):
                return "Available tables:\n" + "\n".join(
                    f"- {item}" for item in context
                )

            rows = [
                item
                for item in context
                if isinstance(item, dict)
            ]

            if rows:
                return self.format_rows(rows)

            return str(context)

        if isinstance(context, dict):
            return self.format_rows([context])

        return str(context)

    def format_rows(self, rows, max_rows=10):
        row_count = len(rows)
        visible_rows = rows[:max_rows]

        single_company = (
            row_count == 1
            and "name" in rows[0]
            and "mission" in rows[0]
            and "vision" in rows[0]
        )

        if single_company:
            return self.format_company(rows[0])

        lines = [self.summary_sentence(rows)]

        for index, row in enumerate(visible_rows, start=1):
            lines.append(f"{index}. {self.format_row(row)}")

        if row_count > max_rows:
            lines.append(
                f"Showing first {max_rows} records. Use /query or /tables "
                "for the full dataset."
            )

        return "\n".join(lines)

    def summary_sentence(self, rows):
        first_row = rows[0]
        row_count = len(rows)

        if "service_name" in first_row or "name" in first_row and "business_value" in first_row:
            return f"VELLOE offers {row_count} service{'s' if row_count != 1 else ''}:"

        if "product_name" in first_row:
            return f"VELLOE has {row_count} product{'s' if row_count != 1 else ''}:"

        if "feature_name" in first_row:
            return f"I found {row_count} product feature{'s' if row_count != 1 else ''}:"

        if "capability_name" in first_row:
            return f"I found {row_count} capability record{'s' if row_count != 1 else ''}:"

        if "full_name" in first_row:
            return f"VELLOE leadership includes {row_count} person{'s' if row_count != 1 else ''}:"

        if "title" in first_row and "challenge" in first_row:
            return f"I found {row_count} case stud{'ies' if row_count != 1 else 'y'}:"

        if "metric_name" in first_row and "metric_value" in first_row:
            return f"I found {row_count} performance metric{'s' if row_count != 1 else ''}:"

        if "principle_title" in first_row:
            return f"VELLOE follows {row_count} operational principle{'s' if row_count != 1 else ''}:"

        if "question" in first_row and "answer" in first_row:
            return f"I found {row_count} FAQ answer{'s' if row_count != 1 else ''}:"

        if "page_title" in first_row and "content" in first_row:
            return f"I found {row_count} knowledge page{'s' if row_count != 1 else ''}:"

        if "country" in first_row and "city" in first_row:
            return f"VELLOE has {row_count} location record{'s' if row_count != 1 else ''}:"

        if "contact_type" in first_row:
            return f"I found {row_count} contact record{'s' if row_count != 1 else ''}:"

        return f"I found {row_count} matching record{'s' if row_count != 1 else ''}:"

    def format_company(self, row):
        parts = [
            f"{row.get('name')} is {row.get('tagline')}" if row.get("tagline") else row.get("name"),
            row.get("about"),
        ]

        if row.get("mission"):
            parts.append(f"Its mission is {row.get('mission')}")

        if row.get("vision"):
            parts.append(f"Its vision is {row.get('vision')}")

        if row.get("headquarters"):
            parts.append(f"The company is headquartered in {row.get('headquarters')}.")

        if row.get("website"):
            parts.append(f"Website: {row.get('website')}")

        return "\n\n".join(part for part in parts if part)

    def format_row(self, row):
        name = self.first_value(
            row,
            "service_name",
            "product_name",
            "feature_name",
            "capability_name",
            "full_name",
            "title",
            "principle_title",
            "metric_name",
            "question",
            "page_title",
            "contact_type",
            "name",
        )

        description = self.first_value(
            row,
            "short_description",
            "detailed_description",
            "description",
            "feature_description",
            "biography",
            "challenge",
            "content",
            "answer",
        )

        details = []

        if description:
            details.append(self.trim_text(description))

        if row.get("business_value"):
            details.append(f"Business value: {self.trim_text(row.get('business_value'))}")

        if row.get("metric_value"):
            details.append(f"Value: {row.get('metric_value')}")

        if row.get("designation"):
            details.append(f"Role: {row.get('designation')}")

        if row.get("industry"):
            details.append(f"Industry: {row.get('industry')}")

        if row.get("outcome"):
            details.append(f"Outcome: {self.trim_text(row.get('outcome'))}")

        if row.get("city") or row.get("country"):
            location = ", ".join(
                part
                for part in [row.get("city"), row.get("country")]
                if part
            )
            details.append(f"Location: {location}")

        contact_parts = [
            row.get("email"),
            row.get("phone"),
            row.get("website"),
        ]
        contact_text = ", ".join(part for part in contact_parts if part)
        if contact_text:
            details.append(f"Contact: {contact_text}")

        if not name:
            name = "Record"

        if not details:
            details = [
                f"{key.replace('_', ' ')}: {value}"
                for key, value in row.items()
                if value not in (None, "")
                and key not in {"id", "created_at", "updated_at"}
            ]

        return f"{name} - " + " ".join(details)

    def first_value(self, row, *keys):
        for key in keys:
            value = row.get(key)
            if value not in (None, ""):
                return value

        return None

    def trim_text(self, value, limit=260):
        text = str(value).strip()

        if len(text) <= limit:
            return text

        return text[: limit - 3].rstrip() + "..."

    # ---------------------------------------------------
    # ROUTER
    # ---------------------------------------------------
    def execute_tool(self, question: str):

        q = question.lower()

        with get_db() as db:

            if any(word in q for word in ["all tables", "list tables"]):
                return list(TABLE_MAP.keys())

            for table_name in TABLE_MAP:
                if table_name in q:
                    return db_tools.get_table_data(table_name)

            # ------------------------
            # COMPANY
            # ------------------------
            if any(word in q for word in [
                "company",
                "about",
                "velloe",
                "mission",
                "vision"
            ]):
                return self.serialize_model(
                    company_service.get_company_profile(db)
                )

            # ------------------------
            # SERVICES
            # ------------------------
            if any(word in q for word in [
                "service",
                "services"
            ]):
                services = service_service.get_all_services(db)

                return [
                    {
                        "name": s.service_name,
                        "description": s.detailed_description,
                        "business_value": s.business_value,
                        "status": s.status
                    }
                    for s in services
                ]

            # ------------------------
            # PRODUCT FEATURES
            # ------------------------
            if any(word in q for word in [
                "product feature",
                "product features",
                "feature",
                "features"
            ]):
                return db_tools.get_table_data("product_features")

            # ------------------------
            # PRODUCTS
            # ------------------------
            if any(word in q for word in [
                "product",
                "products"
            ]):
                return self.serialize_models(
                    product_service.get_all_products(db)
                )

            # ------------------------
            # CAPABILITIES
            # ------------------------
            if any(word in q for word in [
                "capability",
                "capabilities"
            ]):
                return self.serialize_models(
                    capability_repository.get_all(db)
                )

            # ------------------------
            # LOCATIONS
            # ------------------------
            if any(word in q for word in [
                "location",
                "office",
                "branch"
            ]):
                return self.serialize_models(core_service.get_locations(db))

            # ------------------------
            # CONTACT
            # ------------------------
            if any(word in q for word in [
                "contact",
                "email",
                "phone"
            ]):
                return self.serialize_models(core_service.get_contacts(db))

            # ------------------------
            # LEADERSHIP
            # ------------------------
            if any(word in q for word in [
                "leader",
                "leadership",
                "ceo",
                "founder",
                "team"
            ]):
                return self.serialize_models(
                    leadership_repository.get_all_leaders(db)
                )

            # ------------------------
            # CASE STUDIES
            # ------------------------
            if any(word in q for word in [
                "case study result",
                "case study results",
                "case result",
                "case results"
            ]):
                return db_tools.get_table_data("case_study_results")

            if any(word in q for word in [
                "case study",
                "case studies"
            ]):
                return self.serialize_models(
                    case_study_service.get_all_case_studies(db)
                )

            # ------------------------
            # OPERATIONAL PRINCIPLES
            # ------------------------
            if any(word in q for word in [
                "operational principle",
                "operational principles",
                "principle",
                "principles"
            ]):
                return db_tools.get_table_data("operational_principles")

            # ------------------------
            # PERFORMANCE METRICS
            # ------------------------
            if any(word in q for word in [
                "performance",
                "metric",
                "metrics"
            ]):
                return self.serialize_models(
                    core_service.get_performance_metrics(db)
                )

            # ------------------------
            # FAQ
            # ------------------------
            if any(word in q for word in [
                "faq",
                "question",
                "questions"
            ]):
                return self.serialize_models(
                    intelligence_service.search_faq(db, question)
                )

            # ------------------------
            # KNOWLEDGE
            # ------------------------
            if any(word in q for word in [
                "knowledge",
                "document",
                "documents",
                "information"
            ]):
                return self.serialize_models(
                    intelligence_service.search_knowledge(db, question)
                )

            # ------------------------
            # DEFAULT
            # ------------------------
            return self.serialize_model(
                company_service.get_company_profile(db)
            )

    # ---------------------------------------------------
    # RESPONSE PARSER
    # ---------------------------------------------------
    def parse_response(self, response):

        if isinstance(response, dict):

            if "message" in response:
                return response["message"].get("content", "")

            return str(response)

        return str(response)


velloe_ai = VelloeAIOrchestrator()
