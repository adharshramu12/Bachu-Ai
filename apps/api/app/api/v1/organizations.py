"""Organization endpoints — the foundation's create/list/get vertical slice
(web → API → Supabase Postgres)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import OrgServiceDep
from app.schemas.base import Ok, ok
from app.schemas.organization import CreateOrganizationInput, OrganizationOut

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("", response_model=Ok[list[OrganizationOut]])
async def list_organizations(service: OrgServiceDep) -> Ok[list[OrganizationOut]]:
    orgs = await service.list()
    return ok([OrganizationOut.model_validate(org) for org in orgs])


@router.post("", response_model=Ok[OrganizationOut], status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: CreateOrganizationInput, service: OrgServiceDep
) -> Ok[OrganizationOut]:
    org = await service.create(payload)
    return ok(OrganizationOut.model_validate(org))


@router.get("/{organization_id}", response_model=Ok[OrganizationOut])
async def get_organization(
    organization_id: uuid.UUID, service: OrgServiceDep
) -> Ok[OrganizationOut]:
    org = await service.get(organization_id)
    return ok(OrganizationOut.model_validate(org))
