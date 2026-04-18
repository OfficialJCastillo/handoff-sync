from app.api.routes import router
from fastapi import FastAPI


app = FastAPI(
    title="handoff-sync",
    description="Deterministic routing service for structured operational handoffs.",
    version="0.1.0",
)
app.include_router(router)

