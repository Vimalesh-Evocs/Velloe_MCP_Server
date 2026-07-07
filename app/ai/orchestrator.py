from app.ai.agents import formatter_agent, planner_agent, reasoning_agent, retrieval_agent, supervisor_agent, validation_agent
from app.ai.context_builder import context_builder
from app.ai.llm_client import llm_client
from app.ai.planner import query_planner
from app.ai.prompts import SYSTEM_PROMPT
from app.ai.response_validator import response_validator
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
from app.rag.local_knowledge import local_knowledge
from app.graph.knowledge_graph import knowledge_graph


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
        supervisor_agent.handle(question)
        planner_agent.handle(question)
        retrieval_agent.handle(question)

        try:
            context = self.execute_tool(question)
        except Exception:
            context = None

        plan = query_planner.plan(question)
        entities = query_planner.detect_entities(question)
        graph_context = [knowledge_graph.related_tables(task.table) for task in plan if task.table]
        memory_context = [entry["content"] for entry in chat_memory.get() if entry.get("content")]
        built_context = context_builder.build(
            question,
            structured_context=context,
            semantic_context=local_knowledge.search(question, limit=3),
            graph_context=graph_context,
            memory_context=memory_context,
        )

        answer = self.format_database_answer(question, context)
        validation = response_validator.validate(question, answer, context)

        if answer and validation["valid"]:
            chat_memory.add("assistant", answer)
            return answer

        answer = local_knowledge.answer(question)

        if answer:
            chat_memory.add("assistant", answer)
            return answer

        reasoning_agent.handle(question, built_context)
        history = chat_memory.get()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "system",
                "content": f"Retrieval Plan:\n{plan}\nEntities:\n{entities}\nContext:\n{built_context['combined_context']}"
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

        validation = response_validator.validate(question, answer, context)
        if not validation["valid"] and validation["should_retry"]:
            answer = self.format_database_answer(question, context)

        validation_agent.handle(question, answer)
        formatter_agent.handle(question, answer)
        chat_memory.add("assistant", answer)

        return answer

    def format_database_answer(self, question: str, context):
        if context is None:
            return self.format_unavailable_answer(question)

        if isinstance(context, dict) and "mode" in context:
            if context.get("mode") == "offerings_table":
                return self.format_offerings_table(context)

            if context.get("mode") == "offerings_summary":
                return self.format_offerings_summary(context)

            return self.format_query_result(question, context)

        if isinstance(context, list):
            if not context:
                return self.format_unavailable_answer(question)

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

    def format_query_result(self, question: str, result: dict):
        mode = result.get("mode")

        if mode == "unavailable":
            return self.format_unavailable_answer(question)

        if mode == "empty":
            return "Please ask a question about VELLOE or its available database information."

        if mode == "list_tables":
            tables = result.get("results", [])
            return "I can currently answer from these VELLOE database resources:\n" + "\n".join(
                f"- {table}" for table in tables
            )

        if mode == "table":
            rows = result.get("results", [])

            if not rows:
                return self.format_unavailable_answer(question)

            return self.format_rows(rows)

        if mode == "search":
            results = result.get("results", {})

            if not results:
                return self.format_unavailable_answer(question)

            return self.format_search_results(question, results)

        return self.format_unavailable_answer(question)

    def format_search_results(self, question: str, results: dict, max_tables=3, max_rows_per_table=3):
        if self.is_definition_question(question):
            best_row = self.best_search_row(question, results)

            if best_row:
                return self.format_definition_answer(best_row)

        lines = [
            "I found related information in the VELLOE knowledge base:"
        ]

        for table_name, rows in list(results.items())[:max_tables]:
            readable_table = table_name.replace("_", " ")
            lines.append(f"\n{readable_table.title()}:")

            for row in rows[:max_rows_per_table]:
                lines.append(f"- {self.format_row(row)}")

        lines.append(
            "\nThis answer is based only on the data currently available in the VELLOE database."
        )

        return "\n".join(lines)

    def is_definition_question(self, question: str):
        q = question.strip().lower()

        return q.startswith(("what is", "what are", "who is", "define", "explain"))

    def best_search_row(self, question: str, results: dict):
        terms = db_tools.search_terms(question)
        table_priority = {
            "faqs": 5,
            "products": 4,
            "services": 4,
            "capabilities": 3,
            "knowledge_pages": 2,
        }
        best = None
        best_score = 0

        for table_name, rows in results.items():
            for row in rows:
                score = db_tools.match_score(row, terms) + table_priority.get(table_name, 0)

                if score > best_score:
                    best = row
                    best_score = score

        return best

    def format_definition_answer(self, row: dict):
        if row.get("question") and row.get("answer"):
            return row.get("answer")

        name = self.first_value(
            row,
            "product_name",
            "service_name",
            "capability_name",
            "feature_name",
            "page_title",
            "title",
            "metric_name",
        )
        description = self.first_value(
            row,
            "description",
            "short_description",
            "detailed_description",
            "feature_description",
            "content",
            "challenge",
            "answer",
        )

        if name and description:
            return f"{name} is {self.trim_text(description, limit=420)}"

        if description:
            return self.trim_text(description, limit=420)

        return self.format_row(row)

    def format_unavailable_answer(self, question: str):
        web_answer = local_knowledge.answer(question)

        if web_answer:
            return web_answer

        return (
            "I don't have enough information in the current VELLOE knowledge base "
            "to answer that confidently. The requested resource or topic is not "
            "available in the database right now. You can ask about VELLOE services, "
            "products, capabilities, case studies, leadership, locations, contacts, "
            "FAQs, operational principles, performance metrics, or knowledge pages."
        )

    def format_offerings_table(self, context: dict):
        rows = context.get("rows", [])

        if not rows:
            return self.format_unavailable_answer(context.get("question", ""))

        lines = [
            "Here are VELLOE products and services with the technologies/capabilities used:",
            "",
            "| Type | Name | Description | Technologies / Capabilities Used |",
            "|---|---|---|---|",
        ]

        for row in rows:
            lines.append(
                "| {type} | {name} | {description} | {technologies} |".format(
                    type=self.escape_table_cell(row.get("type", "")),
                    name=self.escape_table_cell(row.get("name", "")),
                    description=self.escape_table_cell(
                        self.trim_text(row.get("description", ""), limit=180)
                    ),
                    technologies=self.escape_table_cell(row.get("technologies", "")),
                )
            )

        lines.append("")
        lines.append(
            "Note: technologies are taken from explicit product features, service capabilities, "
            "and technology terms present in the VELLOE knowledge base."
        )

        return "\n".join(lines)

    def format_offerings_summary(self, context: dict):
        rows = context.get("rows", [])

        products = [row for row in rows if row.get("type") == "Product"]
        services = [row for row in rows if row.get("type") == "Service"]

        if not products and not services:
            return self.format_unavailable_answer(context.get("question", ""))

        lines = ["Here are VELLOE products along with services:"]

        if products:
            lines.append("\nProducts:")
            for index, product in enumerate(products, start=1):
                lines.append(
                    f"{index}. {product.get('name')} - "
                    f"{self.trim_text(product.get('description', ''), limit=220)}"
                )

        if services:
            lines.append("\nServices:")
            for index, service in enumerate(services, start=1):
                lines.append(
                    f"{index}. {service.get('name')} - "
                    f"{self.trim_text(service.get('description', ''), limit=220)}"
                )

        return "\n".join(lines)

    def escape_table_cell(self, value):
        return str(value or "-").replace("|", "\\|").replace("\n", " ")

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

    def is_offerings_table_question(self, question: str):
        q = question.lower()
        wants_table = "table" in q or "tabular" in q
        asks_offerings = (
            ("product" in q or "products" in q)
            and ("service" in q or "services" in q)
        )
        asks_technology = any(
            word in q
            for word in [
                "technology",
                "technologies",
                "tech",
                "tools",
                "platform",
                "capabilities",
            ]
        )

        return wants_table and asks_offerings and asks_technology

    def is_combined_offerings_question(self, question: str):
        q = question.lower()
        normalized = (
            q.replace("anolg", "along")
            .replace("alongwith", "along with")
            .replace("products", "product")
            .replace("services", "service")
        )

        asks_product = "product" in normalized
        asks_service = "service" in normalized
        asks_combined = any(
            phrase in normalized
            for phrase in [
                "along with",
                "with product",
                "with service",
                "and product",
                "and service",
                "product service",
                "service product",
            ]
        )

        return asks_product and asks_service and asks_combined

    def build_offerings_table_context(self, db, question: str):
        products = self.serialize_models(product_service.get_all_products(db))
        services = self.serialize_models(service_service.get_all_services(db))

        try:
            features = db_tools.get_table_data("product_features")
        except Exception:
            features = []

        try:
            capabilities = db_tools.get_table_data("capabilities")
        except Exception:
            capabilities = []

        rows = []

        for product in products:
            product_id = product.get("id")
            related_features = [
                feature
                for feature in features
                if feature.get("product_id") == product_id
            ]
            feature_names = [
                feature.get("feature_name")
                for feature in related_features
                if feature.get("feature_name")
            ]
            technology_terms = self.infer_technologies(
                " ".join(
                    [
                        product.get("product_name", ""),
                        product.get("category", ""),
                        product.get("description", ""),
                        product.get("business_problem", ""),
                        product.get("target_users", ""),
                        " ".join(
                            feature.get("feature_description", "")
                            for feature in related_features
                        ),
                    ]
                )
            )

            rows.append({
                "type": "Product",
                "name": product.get("product_name"),
                "description": product.get("description") or product.get("business_problem"),
                "technologies": self.join_terms(feature_names + technology_terms),
            })

        for service in services:
            service_id = service.get("id")
            related_capabilities = [
                capability
                for capability in capabilities
                if capability.get("service_id") == service_id
            ]
            capability_names = [
                capability.get("capability_name")
                for capability in related_capabilities
                if capability.get("capability_name")
            ]
            technology_terms = self.infer_technologies(
                " ".join(
                    [
                        service.get("service_name", ""),
                        service.get("short_description", ""),
                        service.get("detailed_description", ""),
                        service.get("business_value", ""),
                        " ".join(
                            capability.get("description", "")
                            for capability in related_capabilities
                        ),
                    ]
                )
            )

            rows.append({
                "type": "Service",
                "name": service.get("service_name"),
                "description": service.get("detailed_description") or service.get("short_description"),
                "technologies": self.join_terms(capability_names + technology_terms),
            })

        return {
            "mode": "offerings_table",
            "question": question,
            "rows": rows,
        }

    def build_offerings_summary_context(self, db, question: str):
        context = self.build_offerings_table_context(db, question)
        context["mode"] = "offerings_summary"
        return context

    def infer_technologies(self, text: str):
        normalized = text.lower()
        technology_map = {
            "AI / Machine Learning": [" ai ", "artificial intelligence", "machine learning", "intelligence"],
            "Data Analytics": ["analytics", "data", "metrics", "reporting", "insight"],
            "Automation": ["automation", "automated", "workflow"],
            "Cloud / Infrastructure": ["cloud", "infrastructure", "site operations", "enterprise architecture"],
            "Cybersecurity": ["cyber", "security", "risk"],
            "ESG / Sustainability Tech": ["esg", "sustainability", "environmental", "ehs"],
            "Governance Platforms": ["governance", "compliance", "regulatory"],
            "Workforce Platforms": ["workforce", "talent", "planning"],
        }

        padded = f" {normalized} "
        return [
            technology
            for technology, keywords in technology_map.items()
            if any(keyword in padded for keyword in keywords)
        ]

    def join_terms(self, terms):
        cleaned = []

        for term in terms:
            if not term:
                continue
            value = str(term).strip()
            if value and value not in cleaned:
                cleaned.append(value)

        return ", ".join(cleaned) if cleaned else "Not specified in available data"

    # ---------------------------------------------------
    # ROUTER
    # ---------------------------------------------------
    def execute_tool(self, question: str):

        q = question.lower()

        with get_db() as db:

            if self.is_offerings_table_question(question):
                return self.build_offerings_table_context(db, question)

            if self.is_combined_offerings_question(question):
                return self.build_offerings_summary_context(db, question)

            if any(word in q for word in ["all tables", "list tables"]):
                return list(TABLE_MAP.keys())

            for table_name in TABLE_MAP:
                if table_name in q:
                    return db_tools.get_table_data(table_name)

            if any(word in q for word in [
                "revenue",
                "profit",
                "turnover",
                "valuation",
                "stock",
                "share price"
            ]):
                return db_tools.query(question)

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
            # COMPANY
            # ------------------------
            if any(word in q for word in [
                "company",
                "velloe",
                "mission",
                "vision"
            ]) or "about velloe" in q:
                return self.serialize_model(
                    company_service.get_company_profile(db)
                )

            # ------------------------
            # DEFAULT
            # ------------------------
            return db_tools.query(question)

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
