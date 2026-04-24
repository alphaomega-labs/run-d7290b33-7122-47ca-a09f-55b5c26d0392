# Contract-Core Symbolic Audit

## Theorem Audit Summary

- dm-c1-contract-dag-admissibility: status=supported, positive_successes=40/40, negative_witnesses=280, wilson=[0.9124, 1.0]
- dm-c2-memory-provenance: status=supported, positive_successes=45/45, negative_witnesses=180, wilson=[0.9213, 1.0]
- dm-c3-assurance-boundary: status=supported, positive_successes=15/15, negative_witnesses=120, wilson=[0.7961, 1.0]

## Negative Results

- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+inadmissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+inadmissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=sound+inadmissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+admissible+shared_mutable | rationale=Regime leaves the theorem boundary or weakens a required premise.
- dm-c1-contract-dag-admissibility | exp-proof-contract-core | seed=11 | witness=unsound+inadmissible+branch_local_append_only | rationale=Regime leaves the theorem boundary or weakens a required premise.

## Implementation Alignment

- typed_phase_contracts: field_level via resources/codebases/quarks-e2c886f43f88/quarks/requirements.md (document)
- validation_simulation_out: field_level via resources/codebases/quarks-e2c886f43f88/quarks/backend/src/quarks/contracts/registry.py (code)
- experiment_design_phase: field_level via resources/codebases/quarks-e2c886f43f88/quarks/configs/research_profiles/base/phases/experiment_design/metadata.yaml (document)
- preserved_context: narrative via resources/codebases/quarks-e2c886f43f88/quarks/requirements.md (document)
- semantic_validators: field_level via resources/codebases/quarks-e2c886f43f88/quarks/backend/src/quarks/contracts/registry.py (code)
- paper_export_flow: narrative via resources/codebases/quarks-e2c886f43f88/quarks/README.md (document)
- branch_local_append_only_ledger: manuscript_defined via phase_outputs/SYMPY.md (manuscript)
- restricted_property_class_P_typed: manuscript_defined via phase_outputs/SYMPY.md (manuscript)
