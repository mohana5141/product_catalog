"""Health check endpoint for Docker and load balancers."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health", response_model=dict)
def health():
    """Return 200 OK with status UP for health checks."""
    return {"status": "UP"}
