# VELLOE MCP Server Project Log

## 2026-06-30

### Project Overview

This project is a FastAPI, Streamlit, and MCP-based assistant server for VELLOE. It connects to a PostgreSQL database and answers questions from the available VELLOE data instead of relying on ungrounded external knowledge.

The platform currently supports:

- FastAPI chat endpoint for natural-language questions.
- Direct table fetch endpoints.
- Query endpoint for table lookup and keyword search.
- MCP tools for table listing, table fetch, and database search.
- Streamlit chat UI.
- PostgreSQL-backed access to all 14 VELLOE tables.

### Database Tables Covered

The project can fetch data from all 14 database tables:

1. `capabilities`
2. `case_studies`
3. `case_study_results`
4. `companies`
5. `contacts`
6. `faqs`
7. `knowledge_pages`
8. `leadership`
9. `locations`
10. `operational_principles`
11. `performance_metrics`
12. `product_features`
13. `products`
14. `services`

### API Endpoints

Available FastAPI endpoints:

- `GET /`
- `POST /chat`
- `GET /tables`
- `GET /tables/{table_name}`
- `POST /query`
- `GET /query?q=...`

### Main Fixes And Improvements

- Fixed settings parsing so `DEBUG=release` does not break app startup.
- Replaced hard-coded database helper usage with the configured shared database session.
- Made `get_db()` usable as a proper context manager.
- Fixed broken orchestrator imports for missing service modules.
- Added ORM serialization before sending database context into answer formatting.
- Added direct fetch support for all 14 tables.
- Added `/tables` and `/tables/{table_name}` endpoints.
- Added `/query` endpoint for safe natural-language table lookup and keyword search.
- Added MCP tools for listing tables, fetching table data, searching tables, and querying the database.
- Fixed schema drift for `contacts` and `case_studies`.
- Fixed repository method mismatches for product features and case study results.
- Added dependency metadata in `requirements.txt` and pytest config in `pyproject.toml`.
- Fixed chat timeouts by returning database-backed answers immediately instead of waiting on local Ollama.
- Reduced Ollama/LLM timeout to 20 seconds for fallback usage.
- Increased Streamlit backend timeout to 90 seconds.
- Removed unsafe debug prints from `/chat` that could fail on Windows console encoding.
- Improved answer formatting from raw database rows to natural-language responses.
- Added focused definition answers for questions such as `what is Veridian AI` and `what is ESG`.
- Added unavailable-resource responses for topics not present in the database.
- Improved search ranking so exact FAQ/product/capability matches win over broad keyword matches.
- Removed awkward source disclaimer from normal concise answers.

### Current Answer Behavior

The assistant is designed to be grounded but readable:

- If matching data exists, it answers in normal language using database content.
- If a definition-style question is asked, it returns the best single focused answer.
- If the user asks for broader context, it can return grouped related information.
- If data is not available, it says the resource is not available instead of guessing.
- It avoids exposing raw fields like `id`, `created_at`, and `updated_at` in chat answers.

Example:

```text
Question: what is Veridian AI
Answer: Veridian AI is an AI-enabled sustainability and ESG intelligence platform supporting environmental monitoring and compliance.
```

Example unavailable response:

```text
I don't have enough information in the current VELLOE knowledge base to answer that confidently. The requested resource or topic is not available in the database right now.
```

### Verification

Latest verification completed:

```text
16 passed
```

The test suite covers:

- Company data access.
- Product data access.
- Service data access.
- MCP company tool behavior.
- All 14 table endpoints.
- Query endpoint behavior.
- Chat timeout fallback behavior.
- Natural-language service formatting.
- Unavailable-resource answer behavior.
- Focused definition answers.

### GitHub

The project was pushed to:

```text
https://github.com/Vimalesh-Evocs/Velloe_MCP_Server.git
```

The local branch `master` tracks `origin/master`.

### Notes For Future Work

Recommended next improvements:

- Add richer intent classification for comparison, counting, filtering, and analytics questions.
- Add relationship-aware answers, for example services with capabilities or products with features.
- Add pagination or limits for table endpoints.
- Add API authentication before exposing this beyond local development.
- Add structured logging instead of `print`.
- Add a README with setup, environment variables, and run commands.
