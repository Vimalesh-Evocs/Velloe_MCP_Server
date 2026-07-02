from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.ai.orchestrator import velloe_ai
from app.mcp.db_tools import TABLE_MAP, db_tools

router = APIRouter()


# -----------------------------
# REQUEST MODEL
# -----------------------------
class ChatRequest(BaseModel):
    question: str


class QueryRequest(BaseModel):
    query: str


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

