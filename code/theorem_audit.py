"""Aggregate theorem-audit records into review-facing tables."""

from __future__ import annotations

import csv
from pathlib import Path

from contract_core.data_or_env_adapter.quarks_contracts import AlignmentRow
from contract_core.symbolic_audit.checks import AuditCase, wilson_interval


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"No rows provided for {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_theorem_summary_rows(all_cases: list[AuditCase]) -> list[dict[str, object]]:
    grouped: dict[str, list[AuditCase]] = {}
    for case in all_cases:
        grouped.setdefault(case.claim_id, []).append(case)
    rows: list[dict[str, object]] = []
    claim_titles = {
        "dm-c1-contract-dag-admissibility": "C1 contract DAG admissibility",
        "dm-c2-memory-provenance": "C2 memory and provenance",
        "dm-c3-assurance-boundary": "C3 assurance boundary",
    }
    for claim_id, cases in grouped.items():
        positive_cases = [case for case in cases if case.expected_outcome == "support"]
        negative_cases = [case for case in cases if case.expected_outcome != "support"]
        positive_successes = sum(1 for case in positive_cases if case.typed_property_holds or case.provenance_ok)
        positive_total = len(positive_cases)
        negative_witnesses = len(negative_cases)
        low, high = wilson_interval(positive_successes, positive_total)
        rows.append(
            {
                "claim_id": claim_id,
                "claim_title": claim_titles[claim_id],
                "positive_cases": positive_total,
                "positive_successes": positive_successes,
                "positive_wilson_low": round(low, 4),
                "positive_wilson_high": round(high, 4),
                "negative_witnesses": negative_witnesses,
                "status": "supported" if positive_successes == positive_total and negative_witnesses > 0 else "mixed",
            }
        )
    return rows


def build_notation_rows() -> list[dict[str, object]]:
    return [
        {"symbol": "G_b", "meaning": "Finite active branch workflow DAG", "domain_or_regime": "Finite directed acyclic graph"},
        {"symbol": "X_v", "meaning": "Typed artifact input domain for node v", "domain_or_regime": "Typed artifact space"},
        {"symbol": "Y_v", "meaning": "Typed artifact output codomain for node v", "domain_or_regime": "Typed artifact space"},
        {"symbol": "alpha_uv", "meaning": "Adapter from predecessor output to successor input", "domain_or_regime": "Declared typed map"},
        {"symbol": "beta_v", "meaning": "Aggregator over adapted predecessor outputs", "domain_or_regime": "Typed admissible aggregator"},
        {"symbol": "L", "meaning": "Global append-only provenance ledger", "domain_or_regime": "Discrete-time execution trace"},
        {"symbol": "W_b", "meaning": "Branch-local working memory", "domain_or_regime": "Active branch only"},
        {"symbol": "P_typed", "meaning": "Restricted positive property class", "domain_or_regime": "Typed admissibility only"},
    ]


def build_alignment_table_rows(rows: list[AlignmentRow]) -> list[dict[str, object]]:
    return [
        {
            "symbol_family": row.symbol_family,
            "symbol": row.symbol,
            "anchor_type": row.anchor_type,
            "anchor_path": row.anchor_path,
            "anchor_detail": row.anchor_detail,
            "support_level": row.support_level,
            "note": row.note,
        }
        for row in rows
    ]
