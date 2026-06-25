from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from quanthq.api.v1 import data, health, symbols
from quanthq.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="QuantHQ Labs API",
        version="0.1.0",
        description="Algorithmic trading research platform for Indian markets",
    )

    origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(symbols.router, prefix="/api/v1")
    app.include_router(data.router, prefix="/api/v1")

    return app


app = create_app()
