"""Aggregate API router. New v1 resource routers are included here."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import ai, health, missions, organizations

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(organizations.router)
api_router.include_router(missions.router)
api_router.include_router(ai.router)
