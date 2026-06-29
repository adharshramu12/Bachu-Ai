"""Shared schema primitives.

``CamelModel`` serializes snake_case Python fields to camelCase JSON so the wire
contract matches packages/types (TypeScript). ``Ok`` is the success envelope;
errors use the structure produced in app/core/errors.py.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

T = TypeVar("T")


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class Ok(BaseModel, Generic[T]):
    """Success envelope: ``{"ok": true, "data": ...}``."""

    ok: bool = True
    data: T


def ok(data: T) -> Ok[T]:
    return Ok(data=data)
