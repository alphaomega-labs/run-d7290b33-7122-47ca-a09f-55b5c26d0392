# Contract-Core Validation Iteration 1

This iteration reruns the proof-first validation package after the derive-math
trace repair. It preserves the prior validation bundle and writes refreshed
fixtures, reports, figures, tables, and appendix artifacts under `iter_1`
paths.

## Commands

- Smoke: `PYTHONPATH=experiments/src experiments/.venv/bin/python experiments/run_experiments.py --stage smoke --config experiments/contract_core_validation/iter_1/configs/contract_core_validation.json`
- Full: `PYTHONPATH=experiments/src experiments/.venv/bin/python experiments/run_experiments.py --stage full --config experiments/contract_core_validation/iter_1/configs/contract_core_validation.json`
- Tests: `PYTHONPATH=experiments/src experiments/.venv/bin/python -m pytest experiments/tests/test_contract_core_preflight.py`

## Outputs

- Reports under `experiments/reports/iter_1/`
- Dataset fixtures under `experiments/data/typed_workflow_audit_suite_v1/iter_1/`
- Figures under `paper/figures/iter_1/`
- Tables under `paper/tables/iter_1/`
- Data exports under `paper/data/iter_1/`
- Appendix artifacts under `paper/appendix/iter_1/`
- Run metadata under `experiments/contract_core_validation/iter_1/`
