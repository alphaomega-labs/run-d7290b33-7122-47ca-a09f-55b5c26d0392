"""Read-only helpers for mapping Quarks registry surfaces into audit-friendly records."""

from __future__ import annotations

from pathlib import Path


def extract_registry_schema_names(registry_path: Path) -> list[str]:
    names: list[str] = []
    for line in registry_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith('"') and stripped.endswith('",'):
            candidate = stripped.split('"', 2)[1]
            if candidate.endswith("_out") or candidate.endswith("_in"):
                names.append(candidate)
    return sorted(set(names))
