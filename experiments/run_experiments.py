#!/usr/bin/env python3
"""Stable entrypoint for contract-core proof validation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Run contract-core validation experiments.")
    parser.add_argument("--stage", choices=("smoke", "full"), required=True)
    parser.add_argument(
        "--config",
        default="experiments/contract_core_validation/configs/contract_core_validation.json",
        help="Path to the experiment configuration JSON file.",
    )
    args = parser.parse_args()

    experiments_root = Path(__file__).resolve().parent
    workspace_root = experiments_root.parent
    src_root = experiments_root / "src"
    if str(src_root) not in sys.path:
        sys.path.insert(0, str(src_root))

    from contract_core.method import run_validation

    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = workspace_root / config_path
    config = json.loads(config_path.read_text(encoding="utf-8"))
    result = run_validation(config=config, stage=args.stage, workspace_root=workspace_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
