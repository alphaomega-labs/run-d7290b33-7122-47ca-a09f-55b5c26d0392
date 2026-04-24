"""Read-only adapters over the extracted Quarks implementation corpus."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from contract_core.external_repo_patch.quarks_registry_overlay import extract_registry_schema_names


@dataclass(frozen=True)
class AlignmentRow:
    symbol_family: str
    symbol: str
    anchor_type: str
    anchor_path: str
    anchor_detail: str
    support_level: str
    note: str


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_quarks_surface(workspace_root: Path) -> dict[str, object]:
    base = workspace_root / "resources" / "codebases" / "quarks-e2c886f43f88" / "quarks"
    readme = base / "README.md"
    requirements = base / "requirements.md"
    registry = base / "backend" / "src" / "quarks" / "contracts" / "registry.py"
    metadata = base / "configs" / "research_profiles" / "base" / "phases" / "experiment_design" / "metadata.yaml"
    manifest = workspace_root / "resources" / "codebases" / "manifest.json"
    return {
        "base": str(base),
        "files": {
            "manifest": {
                "path": str(manifest.relative_to(workspace_root)),
                "sha256": _sha256(manifest),
            },
            "readme": {
                "path": str(readme.relative_to(workspace_root)),
                "sha256": _sha256(readme),
            },
            "requirements": {
                "path": str(requirements.relative_to(workspace_root)),
                "sha256": _sha256(requirements),
            },
            "registry": {
                "path": str(registry.relative_to(workspace_root)),
                "sha256": _sha256(registry),
            },
            "metadata": {
                "path": str(metadata.relative_to(workspace_root)),
                "sha256": _sha256(metadata),
            },
        },
        "registry_schema_names": extract_registry_schema_names(registry),
        "readme_text": readme.read_text(encoding="utf-8"),
        "requirements_text": requirements.read_text(encoding="utf-8"),
        "registry_text": registry.read_text(encoding="utf-8"),
        "metadata_text": metadata.read_text(encoding="utf-8"),
    }


def build_alignment_rows(workspace_root: Path) -> list[AlignmentRow]:
    surface = load_quarks_surface(workspace_root)
    files = surface["files"]
    rows: list[AlignmentRow] = [
        AlignmentRow(
            symbol_family="contracts",
            symbol="typed_phase_contracts",
            anchor_type="document",
            anchor_path=files["requirements"]["path"],
            anchor_detail="Requirements state that each phase is a first-class component with explicit inputs, outputs, contracts, and context scope.",
            support_level="field_level",
            note="Architecture grounding for typed phase boundaries.",
        ),
        AlignmentRow(
            symbol_family="contracts",
            symbol="validation_simulation_out",
            anchor_type="code",
            anchor_path=files["registry"]["path"],
            anchor_detail="Registry exposes ValidationSimulationOutput in the contract registry.",
            support_level="field_level",
            note="Direct evidence of typed validation payloads.",
        ),
        AlignmentRow(
            symbol_family="phases",
            symbol="experiment_design_phase",
            anchor_type="document",
            anchor_path=files["metadata"]["path"],
            anchor_detail="Experiment design metadata declares explicit dependencies, contracts, and semantic expectations.",
            support_level="field_level",
            note="Evidence for explicit phase manifests.",
        ),
        AlignmentRow(
            symbol_family="memory",
            symbol="preserved_context",
            anchor_type="document",
            anchor_path=files["requirements"]["path"],
            anchor_detail="Requirements emphasize preserved context, branching, observability, and deterministic fixtures.",
            support_level="narrative",
            note="Supports branch-local memory motivation but not the manuscript-specific theorem.",
        ),
        AlignmentRow(
            symbol_family="validators",
            symbol="semantic_validators",
            anchor_type="code",
            anchor_path=files["registry"]["path"],
            anchor_detail="Registry wires per-phase semantic validators including validation_simulation.",
            support_level="field_level",
            note="Direct evidence that validators are first-class architecture elements.",
        ),
        AlignmentRow(
            symbol_family="artifacts",
            symbol="paper_export_flow",
            anchor_type="document",
            anchor_path=files["readme"]["path"],
            anchor_detail="README documents the publication export path and LaTeX template flow.",
            support_level="narrative",
            note="Supports reproducible artifact packaging claims.",
        ),
        AlignmentRow(
            symbol_family="memory",
            symbol="branch_local_append_only_ledger",
            anchor_type="manuscript",
            anchor_path="phase_outputs/SYMPY.md",
            anchor_detail="Manuscript-defined extension: M = (L, {W_b}) with append-only ledger and branch-local working memory.",
            support_level="manuscript_defined",
            note="No direct code anchor; keep as manuscript-specific formalization.",
        ),
        AlignmentRow(
            symbol_family="validators",
            symbol="restricted_property_class_P_typed",
            anchor_type="manuscript",
            anchor_path="phase_outputs/SYMPY.md",
            anchor_detail="Restricted property class introduced in contribution C3.",
            support_level="manuscript_defined",
            note="Deliberately narrower than implementation semantics.",
        ),
    ]
    schema_names = surface["registry_schema_names"]
    if "derive_math_methodology_out" in schema_names:
        rows.append(
            AlignmentRow(
                symbol_family="contracts",
                symbol="derive_math_methodology_out",
                anchor_type="code",
                anchor_path=files["registry"]["path"],
                anchor_detail="Registry schema list includes derive_math_methodology_out.",
                support_level="field_level",
                note="Evidence for theorem-bearing intermediate artifacts.",
            )
        )
    return rows
