"""Top-level routers. Health stays unversioned; features live under /api/v1."""

from fastapi import APIRouter, Depends

from app.api.v1.routes import health, screening
from app.core.security import require_internal_api_key

api_router = APIRouter()
api_router.include_router(health.router)

# Feature routers are protected by the internal API key.
v1_router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_internal_api_key)])


@v1_router.get("/ping", tags=["health"])
def v1_ping() -> dict[str, str]:
    return {"status": "ok"}


v1_router.include_router(screening.router)
api_router.include_router(v1_router)
