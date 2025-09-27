"""
API v1 router configuration.

This module provides:
- API versioning
- Route aggregation
- Common dependencies
"""

from fastapi import APIRouter

from app.api.v1 import auth, users, items

api_router = APIRouter()

# Include all v1 routes
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(items.router, prefix="/items", tags=["items"])