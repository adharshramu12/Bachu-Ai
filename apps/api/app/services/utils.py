from __future__ import annotations

import re
import unicodedata

_slug_strip = re.compile(r"[^a-z0-9]+")


def slugify(value: str) -> str:
    """Lowercase, ASCII, hyphenated slug. Deterministic and dependency-free."""
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = _slug_strip.sub("-", normalized.lower()).strip("-")
    return slug or "org"
