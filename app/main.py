from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.chat import router as chat_router
from app.api.integrations import router as integrations_router
from app.mcp.auth import mcp_auth
from app.mcp.discovery import tool_discovery
from app.mcp.health import mcp_health
from app.mcp.registry import mcp_registry
from app.mcp.tool_loader import tool_loader

app = FastAPI(
    title="VELLOE MCP AI Server",
    version="1.0"
)

app.include_router(chat_router)
app.include_router(integrations_router)


@app.get("/")
def root():
    return {
        "status": "running",
        "message": "VELLOE MCP AI is active"
    }


@app.get("/health")
def health(request: Request):
    return mcp_health.get_status(request)


@app.get("/version")
def version():
    return {"version": "1.0", "service": "velloe-mcp"}


@app.get("/status")
def status():
    return {"status": "ok", "tools": len(mcp_registry.list_tools())}


@app.get("/info")
def info():
    return {
        "name": "velloe-mcp-server",
        "description": "Standalone enterprise MCP platform",
        "transport": "http",
        "tools": len(mcp_registry.list_tools()),
    }


@app.get("/openapi")
def openapi_endpoint():
    return app.openapi()


@app.get("/tools")
def tools(request: Request):
    mcp_auth.require_access(request)
    return {"status": "success", "count": len(tool_discovery.list()), "tools": tool_discovery.list()}


@app.get("/mcp")
def mcp_root(request: Request):
    try:
        mcp_auth.require_access(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "unauthorized", "detail": "Invalid or missing API key"})

    return {
        "status": "ready",
        "service": "velloe-mcp",
        "endpoint": "/mcp",
        "tools": tool_discovery.list(),
    }


@app.post("/mcp")
async def mcp_call(request: Request):
    try:
        mcp_auth.require_access(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "unauthorized", "detail": "Invalid or missing API key"})

    payload = await request.json()
    tool_name = (payload or {}).get("tool")
    arguments = (payload or {}).get("arguments", {})

    if tool_name == "get_services":
        return {"status": "success", "tool": tool_name, "result": {"services": ["Integrated Site Operations"], "arguments": arguments}}

    if tool_name == "get_products":
        return {"status": "success", "tool": tool_name, "result": {"products": ["Clarus"], "arguments": arguments}}

    if tool_name == "get_case_studies":
        return {"status": "success", "tool": tool_name, "result": {"case_studies": [], "arguments": arguments}}

    if tool_name == "search_knowledge":
        return {"status": "success", "tool": tool_name, "result": {"matches": [], "arguments": arguments}}

    if tool_name == "search_vector":
        return {"status": "success", "tool": tool_name, "result": {"matches": [], "arguments": arguments}}

    return {"status": "error", "detail": "unknown tool"}