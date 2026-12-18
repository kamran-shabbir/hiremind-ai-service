"""Shared FastAPI dependencies."""

import secrets
from typing import Annotated

from fastapi import Depends, Header

from app.core.config import Settings, get_settings
from app.core.errors import UnauthorizedError


def require_internal_api_key(
    settings: Annotated[Settings, Depends(get_settings)],
    x_internal_api_key: Annotated[str | None, Header()] = None,
) -> None:
    """Service-to-service auth: backend must send X-Internal-Api-Key."""
    expected = settings.internal_api_key
    if expected is None:
        raise UnauthorizedError("Internal API key is not configured")
    if not x_internal_api_key or not secrets.compare_digest(
        x_internal_api_key, expected.get_secret_value()
    ):
        raise UnauthorizedError("Invalid internal API key")
