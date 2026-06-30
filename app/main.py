from fastapi import FastAPI
from app.api.chat import router as chat_router

app = FastAPI(
    title="VELLOE MCP AI Server",
    version="1.0"
)

app.include_router(chat_router)


@app.get("/")
def root():
    return {
        "status": "running",
        "message": "VELLOE MCP AI is active"
    }