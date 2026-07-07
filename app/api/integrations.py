from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from app.ai.orchestrator import velloe_ai
from app.config.logging import logger
from app.rag.local_knowledge import local_knowledge

router = APIRouter(prefix="/external", tags=["external"])


class ExternalQuery(BaseModel):
    question: str
    include_context: Optional[bool] = False
    include_sources: Optional[bool] = False


@router.get("/mcp-link")
def mcp_link():
    """Expose an integration link so other projects or LLMs can connect to this MCP server."""
    payload = {
        "status": "success",
        "link": {
            "name": "velloe-mcp-server",
            "transport": "streamable-http",
            "instructions": "Use the /external/query endpoint or connect to this server as an MCP endpoint for VELLOE knowledge retrieval.",
            "endpoint": "/external/query",
        },
    }
    logger.info("MCP integration link requested")
    return payload


@router.post("/query")
def external_query(request: ExternalQuery, x_api_key: Optional[str] = Header(None)):
    """External integration endpoint for other projects or LLMs.

    Returns a structured JSON payload including the final answer and
    optional retrieval/context information so external systems can
    consume the data programmatically.
    """

    try:
        logger.info("External query received: %s", request.question)
        answer = velloe_ai.ask(request.question)

        payload = {
            "status": "success",
            "question": request.question,
            "answer": answer,
        }

        if request.include_context:
            try:
                context = velloe_ai.execute_tool(request.question)
            except Exception:
                context = None

            payload["context"] = context

        if request.include_sources:
            try:
                pages = local_knowledge.search(request.question, limit=5)
                sources = [
                    {"title": p.get("title"), "url": p.get("url"), "score": p.get("score")}
                    for p in pages
                ]
            except Exception:
                sources = []

            payload["sources"] = sources

        return payload

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Integration error: {str(e)}")
