from fastapi import FastAPI

app = FastAPI(title="VELLOE MCP AI Server", version="1.0")

try:
    from app.api.chat import router as chat_router

    app.include_router(chat_router)
except ModuleNotFoundError as exc:
    missing_module = exc.name

    @app.get("/startup-warning")
    def startup_warning():
        return {
            "status": "warning",
            "message": f"API routes were not loaded because {missing_module} is missing.",
        }


@app.get("/")
def root():
    return {
        "status": "running",
        "message": "VELLOE MCP AI is active",
    }
