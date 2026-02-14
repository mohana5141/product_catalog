"""Product Catalog Service - FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config import get_settings
from src.database import create_tables
from src.routes import api_router
from src.routes.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables and run seed on startup."""
    create_tables()
    from src.seed import run_seed
    run_seed()
    yield
    # shutdown if needed


app = FastAPI(
    title="Product Catalog Service",
    description="RESTful API for products and categories with Repository Pattern and Unit of Work.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(api_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Return consistent 500 error for unhandled exceptions."""
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "code": "INTERNAL_ERROR"},
    )


@app.get("/")
def root():
    return {"service": "Product Catalog Service", "docs": "/docs"}
