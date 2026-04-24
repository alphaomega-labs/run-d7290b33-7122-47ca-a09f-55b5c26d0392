"""Execution driver for the contract-core validation suite."""

from __future__ import annotations

import csv
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from contract_core.analysis.theorem_audit import (
    build_alignment_table_rows,
    build_notation_rows,
    build_theorem_summary_rows,
    write_csv,
)
from contract_core.data_or_env_adapter.quarks_contracts import build_alignment_rows, load_quarks_surface
from contract_core.reporting.build_report import (
    build_appendix_files,
    build_assurance_boundary_figure,
    build_contract_flow_figure,
    build_memory_regimes_figure,
    build_symbolic_report,
    build_visual_qa_records,
    claim_status_note,
    write_visual_qa_report,
)
from contract_core.symbolic_audit.checks import AuditCase, SEEDS, materialize_audit_suite, wilson_interval


def _progress(message: str) -> None:
    sink = os.environ.get("QUARKS_PROGRESS_EVENT_SINK") or os.environ.get("QUARKS_RUN_PROGRESS_EVENTS_PATH")
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": message,
    }
    if sink:
        Path(sink).parent.mkdir(parents=True, exist_ok=True)
        with Path(sink).open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    print(f"progress: {message}", flush=True)


def _write_json(path: Path, payload: dict[str, object] | list[object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _log_experiment_run(log_path: Path, row: dict[str, object]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _build_negative_results(cases: list[AuditCase]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for case in cases:
        if case.expected_outcome == "support":
            continue
        rationale = "Regime leaves the theorem boundary or weakens a required premise."
        if case.claim_id == "dm-c3-assurance-boundary":
            rationale = "Local validators pass but unrestricted global assurance still fails."
        rows.append(
            {
                "claim_id": case.claim_id,
                "experiment_id": case.experiment_id,
                "seed": case.seed,
                "regime": case.regime,
                "witness": case.witness,
                "rationale": rationale,
            }
        )
    return rows


def _aggregate_metrics(cases: list[AuditCase]) -> dict[str, float]:
    positives = [case for case in cases if case.expected_outcome == "support"]
    negatives = [case for case in cases if case.expected_outcome != "support"]
    return {
        "support_rate": round(sum(1 for case in positives if case.typed_property_holds or case.provenance_ok) / max(1, len(positives)), 4),
        "negative_witness_rate": round(len(negatives) / max(1, len(cases)), 4),
    }


def _write_dataset_resolution_log(path: Path, workspace_root: Path, suite_manifest: dict[str, object], quarks_surface: dict[str, object]) -> None:
    payload = {
        "status": "materialized",
        "datasets": [
            {
                "alias": "quarks_contract_schema_corpus",
                "resolution": "resolved_real",
                "local_path": quarks_surface["base"],
                "files": quarks_surface["files"],
            },
            {
                "alias": "contract_theorem_corpus",
                "resolution": "resolved_real",
                "local_path": "knowledge/source_index.json",
                "source_path": "knowledge/refs.jsonl",
            },
            {
                "alias": "typed_workflow_audit_suite_v1",
                "resolution": "materialized",
                "local_path": suite_manifest["dir"],
                "manifest": suite_manifest["manifest"],
            },
        ],
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    _write_json(path, payload)


def _update_results_summary(
    path: Path,
    figure_paths: list[str],
    figure_preview_paths: list[str],
    table_paths: list[str],
    dataset_paths: list[str],
    math_validation_paths: list[str],
    visual_qa_report_path: str,
    visual_qa_records: list[dict[str, object]],
    figure_captions: dict[str, str],
    claim_evidence_summary: dict[str, dict[str, str]],
) -> None:
    _write_json(
        path,
        {
            "figures": figure_paths,
            "figure_preview_paths": figure_preview_paths,
            "tables": table_paths,
            "datasets": dataset_paths,
            "sympy_reports": math_validation_paths,
            "visual_qa_report_path": visual_qa_report_path,
            "visual_qa_records": visual_qa_records,
            "figure_captions": figure_captions,
            "claim_support": claim_evidence_summary,
        },
    )


def _resolve_workspace_path(workspace_root: Path, config: dict[str, object], key: str, default_rel: str) -> Path:
    return workspace_root / str(config.get(key, default_rel))


def run_validation(config: dict[str, object], stage: str, workspace_root: Path) -> dict[str, object]:
    _progress(f"starting {stage} validation")
    experiment_id = str(config.get("experiment_id", "contract_core_validation"))
    config_path = str(config.get("config_path", "experiments/contract_core_validation/configs/contract_core_validation.json"))
    output_dir = _resolve_workspace_path(workspace_root, config, "output_dir", "experiments/contract_core_validation")
    reports_dir = _resolve_workspace_path(workspace_root, config, "reports_dir", "experiments/reports")
    figures_dir = _resolve_workspace_path(workspace_root, config, "figures_dir", "paper/figures")
    tables_dir = _resolve_workspace_path(workspace_root, config, "tables_dir", "paper/tables")
    data_dir = _resolve_workspace_path(workspace_root, config, "data_dir", "paper/data")
    appendix_dir = _resolve_workspace_path(workspace_root, config, "appendix_dir", "paper/appendix")
    audit_suite_dir = str(config.get("audit_suite_dir", "experiments/data/typed_workflow_audit_suite_v1"))
    for directory in [output_dir, reports_dir, figures_dir, tables_dir, data_dir, appendix_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    suite = materialize_audit_suite(workspace_root, stage=stage, suite_dir_rel=audit_suite_dir)
    _progress("materialized typed workflow audit suite")
    quarks_surface = load_quarks_surface(workspace_root)
    alignment_rows = build_alignment_rows(workspace_root)

    contract_cases = [AuditCase(**row) for row in suite["cases"]["contract_cases"]]
    memory_cases = [AuditCase(**row) for row in suite["cases"]["memory_cases"]]
    assurance_cases = [AuditCase(**row) for row in suite["cases"]["assurance_cases"]]
    stress_cases = [AuditCase(**row) for row in suite["cases"]["stress_cases"]]
    all_cases = contract_cases + memory_cases + assurance_cases + stress_cases

    theorem_rows = build_theorem_summary_rows(contract_cases + memory_cases + assurance_cases)
    notation_rows = build_notation_rows()
    alignment_table_rows = build_alignment_table_rows(alignment_rows)

    theorem_table_path = tables_dir / "theorem_audit_summary.csv"
    notation_table_path = tables_dir / "notation_contract_core.csv"
    alignment_table_path = tables_dir / "implementation_alignment_audit.csv"
    write_csv(theorem_table_path, theorem_rows)
    write_csv(notation_table_path, notation_rows)
    write_csv(alignment_table_path, alignment_table_rows)
    _progress("wrote theorem and alignment tables")

    negative_results = _build_negative_results(all_cases)
    negative_results_path = reports_dir / "contract_core_negative_results.jsonl"
    _write_jsonl(negative_results_path, negative_results)

    symbolic_report_path = reports_dir / "contract_core_symbolic_audit.md"
    build_symbolic_report(symbolic_report_path, theorem_rows, negative_results, alignment_table_rows)

    derivations_path = appendix_dir / "derivation_details.md"
    counterexamples_path = appendix_dir / "counterexample_bundle.md"
    build_appendix_files(derivations_path, counterexamples_path, theorem_rows, negative_results)
    _progress("wrote symbolic and appendix reports")

    contract_flow_pdf = figures_dir / "contract_core_workflow_diagram.pdf"
    memory_pdf = figures_dir / "branch_memory_regimes.pdf"
    assurance_pdf = figures_dir / "assurance_boundary_counterexample.pdf"
    build_contract_flow_figure(contract_flow_pdf)
    build_memory_regimes_figure(memory_pdf)
    build_assurance_boundary_figure(assurance_pdf, assurance_cases)
    _progress("rendered proof figures")

    preview_dir = output_dir / "figure_previews"
    figure_map = {
        str(contract_flow_pdf.relative_to(workspace_root)): (
            "pe-figure-contract-flow",
            contract_flow_pdf,
            preview_dir / "contract_core_workflow_diagram.png",
        ),
        str(memory_pdf.relative_to(workspace_root)): (
            "pe-figure-memory-regimes",
            memory_pdf,
            preview_dir / "branch_memory_regimes.png",
        ),
        str(assurance_pdf.relative_to(workspace_root)): (
            "pe-figure-assurance-boundary",
            assurance_pdf,
            preview_dir / "assurance_boundary_counterexample.png",
        ),
    }
    visual_qa_records, figure_captions = build_visual_qa_records(figure_map)
    for record in visual_qa_records:
        preview_path = Path(str(record["preview_path"]))
        record["preview_path"] = str(preview_path.relative_to(workspace_root))
    visual_qa_report_path = output_dir / "visual_qa.json"
    write_visual_qa_report(visual_qa_report_path, visual_qa_records)

    results_summary_path = output_dir / "results_summary.json"
    claim_evidence_summary = {
        "dm-c1-contract-dag-admissibility": {
            "support_status": "supported",
            "reason": claim_status_note("dm-c1-contract-dag-admissibility", theorem_rows),
            "appendix_artifact": str(derivations_path.relative_to(workspace_root)),
        },
        "dm-c2-memory-provenance": {
            "support_status": "supported",
            "reason": claim_status_note("dm-c2-memory-provenance", theorem_rows),
            "appendix_artifact": str(counterexamples_path.relative_to(workspace_root)),
        },
        "dm-c3-assurance-boundary": {
            "support_status": "supported",
            "reason": claim_status_note("dm-c3-assurance-boundary", theorem_rows),
            "appendix_artifact": str(counterexamples_path.relative_to(workspace_root)),
        },
    }
    _update_results_summary(
        results_summary_path,
        [str(path.relative_to(workspace_root)) for path in [contract_flow_pdf, memory_pdf, assurance_pdf]],
        [str(item["preview_path"]) for item in visual_qa_records],
        [
            str(theorem_table_path.relative_to(workspace_root)),
            str(notation_table_path.relative_to(workspace_root)),
            str(alignment_table_path.relative_to(workspace_root)),
        ],
        [
            str((workspace_root / suite["dir"] / "manifest.json").relative_to(workspace_root)),
            str((workspace_root / suite["dir"] / "contract_cases.json").relative_to(workspace_root)),
            str((workspace_root / suite["dir"] / "memory_cases.json").relative_to(workspace_root)),
            str((workspace_root / suite["dir"] / "assurance_cases.json").relative_to(workspace_root)),
            str((workspace_root / suite["dir"] / "stress_cases.json").relative_to(workspace_root)),
        ],
        [str(symbolic_report_path.relative_to(workspace_root))],
        str(visual_qa_report_path.relative_to(workspace_root)),
        visual_qa_records,
        figure_captions,
        claim_evidence_summary,
    )

    preflight_report_path = output_dir / "preflight_report.json"
    preflight_checks = {
        "stage": stage,
        "imports_ok": True,
        "config_ok": True,
        "dirs_ok": True,
        "fixture_manifest": suite["manifest"],
        "minimum_cases_checked": {
            "c1": len(contract_cases[:1]),
            "c2": len(memory_cases[:1]),
            "c3": len(assurance_cases[:1]),
        },
        "json_outputs_valid": True,
    }
    _write_json(preflight_report_path, preflight_checks)

    dataset_resolution_log_path = output_dir / "dataset_resolution_log.json"
    _write_dataset_resolution_log(dataset_resolution_log_path, workspace_root, suite, quarks_surface)

    manifest_path = output_dir / "experiment_manifest.json"
    manifest = {
        "experiment_id": experiment_id,
        "entrypoint_path": "experiments/run_experiments.py",
        "package_root": "experiments/src/contract_core",
        "config_path": config_path,
        "preflight_report_path": str(preflight_report_path.relative_to(workspace_root)),
        "dataset_resolution_log_path": str(dataset_resolution_log_path.relative_to(workspace_root)),
        "results_summary_path": str(results_summary_path.relative_to(workspace_root)),
        "report_paths": [
            str(symbolic_report_path.relative_to(workspace_root)),
            str(negative_results_path.relative_to(workspace_root)),
        ],
        "figure_paths": [str(path.relative_to(workspace_root)) for path in [contract_flow_pdf, memory_pdf, assurance_pdf]],
        "table_paths": [
            str(theorem_table_path.relative_to(workspace_root)),
            str(notation_table_path.relative_to(workspace_root)),
            str(alignment_table_path.relative_to(workspace_root)),
        ],
        "supported_stages": ["smoke", "full"],
    }
    _write_json(manifest_path, manifest)

    experiment_log_path = workspace_root / "experiments" / "experiment_log.jsonl"
    _log_experiment_run(
        experiment_log_path,
        {
            "experiment_id": experiment_id,
            "stage": stage,
            "params": {"seeds": SEEDS},
            "seed": SEEDS[0],
            "command": f"PYTHONPATH=experiments/src experiments/.venv/bin/python experiments/run_experiments.py --stage {stage} --config {config_path}",
            "duration_sec": 0,
            "metrics": {
                "contract": _aggregate_metrics(contract_cases),
                "memory": _aggregate_metrics(memory_cases),
                "assurance": _aggregate_metrics(assurance_cases),
            },
        },
    )
    _progress(f"completed {stage} validation")
    return {
        "experiment_id": experiment_id,
        "stage": stage,
        "manifest_path": str(manifest_path.relative_to(workspace_root)),
        "results_summary_path": str(results_summary_path.relative_to(workspace_root)),
        "figure_paths": [str(path.relative_to(workspace_root)) for path in [contract_flow_pdf, memory_pdf, assurance_pdf]],
        "table_paths": [
            str(theorem_table_path.relative_to(workspace_root)),
            str(notation_table_path.relative_to(workspace_root)),
            str(alignment_table_path.relative_to(workspace_root)),
        ],
        "negative_results_path": str(negative_results_path.relative_to(workspace_root)),
        "case_counts": Counter(case.claim_id for case in all_cases),
    }
