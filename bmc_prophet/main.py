from fastapi import FastAPI
from api.ingest import router as ingest_router
from api.ml_endpoints import router as ml_router
from api.agentic_workflow import router as agentic_router
import uvicorn

app = FastAPI(title="BMC Prophet", description="Intelligent BMC Management with ML and Agentic Workflows")

app.include_router(ingest_router)
app.include_router(ml_router)
app.include_router(agentic_router)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 