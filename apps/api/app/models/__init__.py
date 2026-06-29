"""Model registry.

Importing this package imports every model so ``Base.metadata`` is fully
populated — required for Alembic autogenerate and for ``create_all`` in tests.
Keep this list in sync when adding models.
"""

from app.db.base import Base
from app.models.department import Department
from app.models.event import Event
from app.models.file import File
from app.models.knowledge import KnowledgeEdge, KnowledgeNode
from app.models.memory import Memory
from app.models.mission import Mission
from app.models.organization import Organization
from app.models.organization_settings import OrganizationSettings
from app.models.user import User

__all__ = [
    "Base",
    "Department",
    "Event",
    "File",
    "KnowledgeEdge",
    "KnowledgeNode",
    "Memory",
    "Mission",
    "Organization",
    "OrganizationSettings",
    "User",
]
