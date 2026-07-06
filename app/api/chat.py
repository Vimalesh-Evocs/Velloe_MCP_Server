from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.ai.orchestrator import velloe_ai
from app.mcp.db_tools import TABLE_MAP, db_tools
from app.rag.local_knowledge import local_knowledge
from app.rag.vector_store import vector_store
from app.sync.sync_service import website_sync_service

router = APIRouter()


# -----------------------------
# REQUEST MODEL
# -----------------------------
class ChatRequest(BaseModel):
    question: str


class QueryRequest(BaseModel):
    query: str


class ScrapeRequest(BaseModel):
    refresh: bool = True
    rebuild: bool = False


# -----------------------------
# CHAT ENDPOINT
# -----------------------------
@router.post("/chat")
def chat(request: ChatRequest):

    try:
        answer = velloe_ai.ask(request.question)

        return {
            "status": "success",
            "question": request.question,
            "answer": answer
        }

    except Exception as e:
        return {
            "status": "error",
            "question": request.question,
            "answer": f"Server error: {str(e)}"
        }


@router.post("/scrape")
def scrape_website(request: ScrapeRequest):
    if not request.refresh:
        pages = local_knowledge.load_pages()
        return {
            "status": "success",
            "message": "Current VELLOE knowledge cache loaded.",
            "pages": len(pages),
            "vector_store": vector_store.status(),
        }

    if request.rebuild:
        return local_knowledge.refresh()

    return website_sync_service.sync_website()


@router.get("/knowledge/status")
def knowledge_status():
    pages = local_knowledge.load_pages()
    return {
        "status": "success",
        "pages": len(pages),
        "vector_store": vector_store.status(),
    }


@router.get("/tables")
def list_tables():
    return {
        "status": "success",
        "count": len(TABLE_MAP),
        "tables": list(TABLE_MAP.keys())
    }


@router.get("/tables/{table_name}")
def get_table_data(table_name: str):
    if table_name not in TABLE_MAP:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown table: {table_name}"
        )

    return {
        "status": "success",
        "table": table_name,
        "data": db_tools.get_table_data(table_name)
    }


@router.post("/query")
def query_database(request: QueryRequest):
    return {
        "status": "success",
        **db_tools.query(request.query)
    }


@router.get("/query")
def query_database_get(q: str):
    return {
        "status": "success",
        **db_tools.query(q)
    }
