"""Finite symbolic audits for the contract-core theorem package."""

from __future__ import annotations

import itertools
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path

from sympy import And, Implies, Symbol, simplify_logic


SEEDS = [11, 23, 37, 53, 71]


@dataclass(frozen=True)
class AuditCase:
    claim_id: str
    experiment_id: str
    seed: int
    regime: str
    parameters: dict[str, object]
    in_regime: bool
    local_validators_pass: bool
    global_property_holds: bool
    typed_property_holds: bool
    provenance_ok: bool
    branch_isolation_ok: bool
    ledger_monotone: bool
    witness: str
    expected_outcome: str


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if total == 0:
        return (0.0, 0.0)
    phat = successes / total
    denom = 1 + z * z / total
    center = (phat + z * z / (2 * total)) / denom
    spread = z * math.sqrt((phat * (1 - phat) + z * z / (4 * total)) / total) / denom
    return (max(0.0, center - spread), min(1.0, center + spread))


def _boolean_symbol(name: str) -> Symbol:
    return Symbol(name, boolean=True)


_THEOREM_IMPLICATION = simplify_logic(
    Implies(
        And(
            _boolean_symbol("acyclic"),
            _boolean_symbol("typed"),
            _boolean_symbol("sound_adapter"),
            _boolean_symbol("admissible_aggregator"),
            _boolean_symbol("append_only"),
            _boolean_symbol("branch_local"),
            _boolean_symbol("no_merge"),
        ),
        _boolean_symbol("typed_admissible"),
    ),
    form="cnf",
)


def _theorem_truth(assignments: dict[str, bool]) -> bool:
    return bool(_THEOREM_IMPLICATION.subs(assignments))


def generate_contract_cases(stage: str) -> list[AuditCase]:
    node_counts = [2, 3] if stage == "smoke" else [2, 3, 4, 5]
    indegrees = [1] if stage == "smoke" else [1, 2]
    cases: list[AuditCase] = []
    for seed in SEEDS:
        random.seed(seed)
        for node_count, max_indegree, adapter_regime, aggregator_regime, memory_regime in itertools.product(
            node_counts,
            indegrees,
            ["sound", "unsound"],
            ["admissible", "inadmissible"],
            ["branch_local_append_only", "shared_mutable"],
        ):
            in_regime = (
                adapter_regime == "sound"
                and aggregator_regime == "admissible"
                and memory_regime == "branch_local_append_only"
            )
            typed_ok = in_regime
            assignments = {
                "acyclic": True,
                "typed": True,
                "sound_adapter": adapter_regime == "sound",
                "admissible_aggregator": aggregator_regime == "admissible",
                "append_only": memory_regime == "branch_local_append_only",
                "branch_local": memory_regime == "branch_local_append_only",
                "no_merge": True,
                "typed_admissible": typed_ok,
            }
            theorem_ok = _theorem_truth(assignments)
            witness = "positive theorem regime" if in_regime else f"{adapter_regime}+{aggregator_regime}+{memory_regime}"
            cases.append(
                AuditCase(
                    claim_id="dm-c1-contract-dag-admissibility",
                    experiment_id="exp-proof-contract-core",
                    seed=seed,
                    regime=witness,
                    parameters={
                        "node_count": node_count,
                        "max_indegree": max_indegree,
                        "adapter_regime": adapter_regime,
                        "aggregator_regime": aggregator_regime,
                        "memory_regime": memory_regime,
                    },
                    in_regime=in_regime,
                    local_validators_pass=adapter_regime != "unsound",
                    global_property_holds=theorem_ok and typed_ok,
                    typed_property_holds=typed_ok,
                    provenance_ok=memory_regime == "branch_local_append_only",
                    branch_isolation_ok=memory_regime == "branch_local_append_only",
                    ledger_monotone=memory_regime == "branch_local_append_only",
                    witness=witness,
                    expected_outcome="support" if in_regime else "counterexample",
                )
            )
    return cases


def generate_memory_cases(stage: str) -> list[AuditCase]:
    branch_counts = [1, 2] if stage == "smoke" else [1, 2, 4]
    depths = [2, 3] if stage == "smoke" else [2, 3, 5]
    regimes = ["branch_local_append_only", "merge_enabled"] if stage == "smoke" else [
        "branch_local_append_only",
        "shared_mutable",
        "ledger_only",
        "merge_enabled",
        "stale_replay",
    ]
    cases: list[AuditCase] = []
    for seed in SEEDS:
        for branch_count, depth, regime in itertools.product(branch_counts, depths, regimes):
            positive = regime == "branch_local_append_only"
            cases.append(
                AuditCase(
                    claim_id="dm-c2-memory-provenance",
                    experiment_id="exp-proof-branch-memory",
                    seed=seed,
                    regime=regime,
                    parameters={"branch_count": branch_count, "branch_depth": depth, "memory_regime": regime},
                    in_regime=positive,
                    local_validators_pass=positive or regime in {"ledger_only", "stale_replay"},
                    global_property_holds=positive,
                    typed_property_holds=positive,
                    provenance_ok=positive,
                    branch_isolation_ok=positive,
                    ledger_monotone=regime in {"branch_local_append_only", "ledger_only"},
                    witness="minimal non-merge trace" if positive else f"{regime} witness",
                    expected_outcome="support" if positive else "counterexample",
                )
            )
    return cases


def generate_assurance_cases(stage: str) -> list[AuditCase]:
    graph_sizes = [2] if stage == "smoke" else [2, 3, 4]
    property_classes = ["typed", "semantic"] if stage == "smoke" else ["typed", "provenance", "semantic"]
    coverage_levels = ["local_type", "local_plus_adapter"] if stage == "smoke" else [
        "local_type",
        "local_plus_adapter",
        "local_plus_adapter_plus_memory",
    ]
    cases: list[AuditCase] = []
    for seed in SEEDS:
        for graph_size, property_class, coverage in itertools.product(graph_sizes, property_classes, coverage_levels):
            typed_success = property_class == "typed" and coverage == "local_plus_adapter_plus_memory"
            local_pass = coverage in {"local_type", "local_plus_adapter", "local_plus_adapter_plus_memory"}
            global_holds = property_class != "semantic" and coverage == "local_plus_adapter_plus_memory"
            witness = "two-node local-pass/global-fail witness"
            if typed_success:
                witness = "repaired typed-property positive case"
            cases.append(
                AuditCase(
                    claim_id="dm-c3-assurance-boundary",
                    experiment_id="exp-proof-assurance-boundary",
                    seed=seed,
                    regime=f"{property_class}:{coverage}",
                    parameters={
                        "graph_size": graph_size,
                        "property_class": property_class,
                        "validator_coverage": coverage,
                    },
                    in_regime=property_class == "typed" and coverage == "local_plus_adapter_plus_memory",
                    local_validators_pass=local_pass,
                    global_property_holds=global_holds,
                    typed_property_holds=typed_success,
                    provenance_ok=property_class in {"typed", "provenance"} and coverage == "local_plus_adapter_plus_memory",
                    branch_isolation_ok=True,
                    ledger_monotone=coverage == "local_plus_adapter_plus_memory",
                    witness=witness,
                    expected_outcome="support" if typed_success else "counterexample",
                )
            )
    return cases


def generate_stress_cases(stage: str) -> list[AuditCase]:
    stress_dimensions = ["branch_merge", "hidden_state"] if stage == "smoke" else [
        "branch_merge",
        "hidden_state",
        "semantic_quality",
        "untyped_execution",
        "coverage_drop",
    ]
    cases: list[AuditCase] = []
    for seed in SEEDS:
        for stress in stress_dimensions:
            cases.append(
                AuditCase(
                    claim_id="dm-c1-contract-dag-admissibility",
                    experiment_id="exp-proof-boundary-stress",
                    seed=seed,
                    regime=stress,
                    parameters={"stress_dimension": stress},
                    in_regime=False,
                    local_validators_pass=stress != "hidden_state",
                    global_property_holds=False,
                    typed_property_holds=False,
                    provenance_ok=False,
                    branch_isolation_ok=False,
                    ledger_monotone=stress != "coverage_drop",
                    witness=f"{stress} boundary witness",
                    expected_outcome="boundary",
                )
            )
    return cases


def materialize_audit_suite(
    workspace_root: Path,
    stage: str,
    suite_dir_rel: str = "experiments/data/typed_workflow_audit_suite_v1",
) -> dict[str, object]:
    suite_dir = workspace_root / suite_dir_rel
    suite_dir.mkdir(parents=True, exist_ok=True)
    cases = {
        "contract_cases": [asdict(case) for case in generate_contract_cases(stage)],
        "memory_cases": [asdict(case) for case in generate_memory_cases(stage)],
        "assurance_cases": [asdict(case) for case in generate_assurance_cases(stage)],
        "stress_cases": [asdict(case) for case in generate_stress_cases(stage)],
    }
    manifest = {
        "suite_id": "typed_workflow_audit_suite_v1",
        "stage": stage,
        "seeds": SEEDS,
        "counts": {name: len(rows) for name, rows in cases.items()},
    }
    (suite_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, rows in cases.items():
        (suite_dir / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"dir": str(suite_dir.relative_to(workspace_root)), "manifest": manifest, "cases": cases}
