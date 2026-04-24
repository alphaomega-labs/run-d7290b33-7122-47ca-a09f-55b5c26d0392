from __future__ import annotations

import json
from pathlib import Path

from contract_core.data_or_env_adapter.quarks_contracts import build_alignment_rows
from contract_core.symbolic_audit.checks import generate_assurance_cases, generate_contract_cases, materialize_audit_suite


def workspace_root() -> Path:
    return Path(__file__).resolve().parents[2]


def test_contract_cases_have_positive_regime() -> None:
    cases = generate_contract_cases("smoke")
    assert any(case.expected_outcome == "support" for case in cases)
    assert any(case.expected_outcome == "counterexample" for case in cases)


def test_assurance_cases_include_false_assurance_witness() -> None:
    cases = generate_assurance_cases("smoke")
    assert any(case.local_validators_pass and not case.global_property_holds for case in cases)


def test_materialize_suite_writes_manifest(tmp_path: Path) -> None:
    fake_workspace = tmp_path / "workspace"
    (fake_workspace / "experiments" / "data").mkdir(parents=True, exist_ok=True)
    suite = materialize_audit_suite(fake_workspace, "smoke", "experiments/data/typed_workflow_audit_suite_v1/iter_test")
    manifest_path = fake_workspace / suite["dir"] / "manifest.json"
    assert manifest_path.exists()
    assert json.loads(manifest_path.read_text(encoding="utf-8"))["stage"] == "smoke"


def test_alignment_rows_include_manuscript_defined_symbol() -> None:
    rows = build_alignment_rows(workspace_root())
    assert any(row.support_level == "manuscript_defined" for row in rows)
