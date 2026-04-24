# Contract-Core Validation

This experiment package executes the proof-first validation plan for the selected
`path_contract_core` manuscript branch.

## Goals

- Materialize the finite `typed_workflow_audit_suite_v1` fixtures from the theorem blueprint.
- Run smoke and full symbolic audits for the contract DAG theorem, memory lemma, assurance boundary, and boundary-stress diagnostics.
- Generate reviewer-facing reports, tables, figures, appendix files, and machine-readable manifests.

## Layout

- `configs/contract_core_validation.json`: Stable configuration for the run.
- `../run_experiments.py`: Entry point with `--stage smoke` and `--stage full`.
- `../src/contract_core/`: Package with adapters, symbolic audits, analyses, and reporting.
- `../tests/test_contract_core_preflight.py`: Deterministic smoke coverage for the validation shell.

## Commands

- Smoke: `experiments/.venv/bin/python experiments/run_experiments.py --stage smoke`
- Full: `experiments/.venv/bin/python experiments/run_experiments.py --stage full`
- Tests: `PYTHONPATH=experiments/src experiments/.venv/bin/python -m pytest experiments/tests/test_contract_core_preflight.py`

## Outputs

- Reports under `experiments/reports/`
- Dataset fixtures under `experiments/data/typed_workflow_audit_suite_v1/`
- Figures under `paper/figures/`
- Tables under `paper/tables/`
- Appendix artifacts under `paper/appendix/`
- Run metadata under `experiments/contract_core_validation/`
