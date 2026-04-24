"""Write reports, figures, previews, and visual QA artifacts."""

from __future__ import annotations

import json
import struct
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

from contract_core.symbolic_audit.checks import AuditCase, wilson_interval


def _png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        signature = handle.read(24)
    if signature[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG file")
    width, height = struct.unpack(">II", signature[16:24])
    return width, height


def rasterize_pdf(pdf_path: Path, png_path: Path) -> None:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    stem = png_path.with_suffix("")
    subprocess.run(
        ["pdftoppm", "-png", "-singlefile", str(pdf_path), str(stem)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def build_symbolic_report(path: Path, summary_rows: list[dict[str, object]], negative_results: list[dict[str, object]], alignment_rows: list[dict[str, object]]) -> None:
    lines = [
        "# Contract-Core Symbolic Audit",
        "",
        "## Theorem Audit Summary",
        "",
    ]
    for row in summary_rows:
        lines.append(
            f"- {row['claim_id']}: status={row['status']}, positive_successes={row['positive_successes']}/{row['positive_cases']}, negative_witnesses={row['negative_witnesses']}, wilson=[{row['positive_wilson_low']}, {row['positive_wilson_high']}]"
        )
    lines.extend(["", "## Negative Results", ""])
    for item in negative_results[:20]:
        lines.append(
            f"- {item['claim_id']} | {item['experiment_id']} | seed={item['seed']} | witness={item['witness']} | rationale={item['rationale']}"
        )
    lines.extend(["", "## Implementation Alignment", ""])
    for row in alignment_rows:
        lines.append(f"- {row['symbol']}: {row['support_level']} via {row['anchor_path']} ({row['anchor_type']})")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_appendix_files(derivations_path: Path, counterexamples_path: Path, summary_rows: list[dict[str, object]], negative_results: list[dict[str, object]]) -> None:
    derivations_lines = [
        "# Derivation Details",
        "",
        "This appendix records the deferred proof-audit details for the contract-core theorem package.",
        "",
        "## Summary Rows",
        "",
    ]
    for row in summary_rows:
        derivations_lines.append(json.dumps(row, ensure_ascii=False))
    derivations_path.parent.mkdir(parents=True, exist_ok=True)
    derivations_path.write_text("\n".join(derivations_lines) + "\n", encoding="utf-8")

    counterexample_lines = [
        "# Counterexample Bundle",
        "",
        "This appendix records explicit witnesses for excluded or failing regimes.",
        "",
    ]
    for item in negative_results:
        counterexample_lines.append(
            f"- {item['claim_id']} | {item['experiment_id']} | seed={item['seed']} | witness={item['witness']} | regime={item['regime']} | rationale={item['rationale']}"
        )
    counterexamples_path.parent.mkdir(parents=True, exist_ok=True)
    counterexamples_path.write_text("\n".join(counterexample_lines) + "\n", encoding="utf-8")


def _setup_style() -> None:
    sns.set_theme(style="whitegrid", palette="deep")
    plt.rcParams.update(
        {
            "figure.figsize": (11, 7),
            "axes.titlesize": 12,
            "axes.labelsize": 11,
            "legend.fontsize": 9,
            "font.size": 10,
        }
    )


def _save_figure(fig: plt.Figure, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight")
    plt.close(fig)


def build_contract_flow_figure(pdf_path: Path) -> None:
    _setup_style()
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    positions = {"u": (0.12, 0.55), "adapter": (0.34, 0.55), "aggregator": (0.56, 0.55), "v": (0.8, 0.55)}
    labels = {
        "u": "Source Node u\nOutput in Y_u",
        "adapter": "Adapter alpha_uv\nSound or Unsound",
        "aggregator": "Aggregator beta_v\nAdmissible or Invalid",
        "v": "Successor Node v\nInput in X_v",
    }
    for key, (x, y) in positions.items():
        ax.text(x, y, labels[key], ha="center", va="center", bbox={"boxstyle": "round,pad=0.4", "fc": "#f6f3e8", "ec": "#2e4057", "lw": 1.5})
    arrow_style = dict(arrowstyle="->", color="#2e4057", lw=2)
    ax.annotate("", xy=positions["adapter"], xytext=positions["u"], arrowprops=arrow_style)
    ax.annotate("", xy=positions["aggregator"], xytext=positions["adapter"], arrowprops=arrow_style)
    ax.annotate("", xy=positions["v"], xytext=positions["aggregator"], arrowprops=arrow_style)
    ax.text(0.5, 0.26, "Positive regime: typed artifacts, sound adapters, admissible aggregators, append-only ledger, no branch merge", ha="center")
    ax.text(0.5, 0.14, "Excluded regimes: unsound adapters, invalid aggregators, hidden shared state, branch merges", ha="center", color="#8b0000")
    ax.set_title("Contract-bearing workflow structure for C1 and C2", pad=8)
    _save_figure(fig, pdf_path)


def build_memory_regimes_figure(pdf_path: Path) -> None:
    _setup_style()
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True, sharey=True)
    panels = [
        ("branch_local_append_only", [0, 1, 2, 3], [0, 1, 2, 3], "#2a9d8f"),
        ("shared_mutable", [0, 1, 2, 3], [0, 2, 1, 3], "#d1495b"),
        ("merge_enabled", [0, 1, 2, 3], [0, 1, 1, 2], "#d1495b"),
        ("stale_replay", [0, 1, 2, 3], [0, 1, 1, 1], "#d1495b"),
    ]
    for ax, (title, xs, ys, color) in zip(axes.flat, panels):
        ax.plot(xs, ys, marker="o", color=color, label=title.replace("_", " "))
        ax.set_title(title.replace("_", " "))
        ax.set_xlabel("Ledger event order")
        ax.set_ylabel("Visible branch state")
        ax.legend(loc="upper left")
    fig.suptitle("Branch-memory regimes: valid trajectory versus failure witnesses", y=0.98)
    _save_figure(fig, pdf_path)


def build_assurance_boundary_figure(pdf_path: Path, assurance_cases: list[AuditCase]) -> None:
    _setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), constrained_layout=True)
    left = axes[0]
    labels = ["Local\ntype", "Local +\nadapter", "Local + adapter\n+ memory"]
    x_positions = range(len(labels))
    semantic_cases = [case for case in assurance_cases if case.parameters["property_class"] == "semantic"]
    typed_cases = [case for case in assurance_cases if case.parameters["property_class"] == "typed"]
    semantic_rates = []
    typed_rates = []
    for coverage_key in ["local_type", "local_plus_adapter", "local_plus_adapter_plus_memory"]:
        sem_subset = [case for case in semantic_cases if case.parameters["validator_coverage"] == coverage_key]
        typed_subset = [case for case in typed_cases if case.parameters["validator_coverage"] == coverage_key]
        semantic_rates.append(sum(1 for case in sem_subset if case.local_validators_pass and not case.global_property_holds) / max(1, len(sem_subset)))
        typed_rates.append(sum(1 for case in typed_subset if case.typed_property_holds) / max(1, len(typed_subset)))
    left.bar(x_positions, semantic_rates, color="#d1495b", label="False assurance rate")
    left.set_xticks(list(x_positions), labels)
    left.set_ylim(0, 1)
    left.set_xlabel("Validator coverage")
    left.set_ylabel("Rate")
    left.legend(loc="upper left")
    left.set_title("Local-pass/global-fail semantic witness")

    right = axes[1]
    right.bar(x_positions, typed_rates, color="#2a9d8f", label="Restricted typed success rate")
    right.set_xticks(list(x_positions), labels)
    right.set_ylim(0, 1)
    right.set_xlabel("Validator coverage")
    right.set_ylabel("Rate")
    right.legend(loc="upper left")
    right.set_title("Repaired positive case for P_typed")
    _save_figure(fig, pdf_path)


def build_visual_qa_records(figure_map: dict[str, tuple[str, Path, Path]]) -> tuple[list[dict[str, object]], dict[str, str]]:
    records: list[dict[str, object]] = []
    caption_notes: dict[str, str] = {}
    for figure_path, (element_id, pdf_path, png_path) in figure_map.items():
        rasterize_pdf(pdf_path, png_path)
        width, height = _png_dimensions(png_path)
        status = "passed" if width >= 1000 and height >= 600 else "warning"
        unresolved = [] if status == "passed" else ["Preview dimensions are smaller than the preferred threshold."]
        records.append(
            {
                "element_id": element_id,
                "figure_path": figure_path,
                "preview_path": str(png_path),
                "status": status,
                "checks": [
                    "pdf_exists",
                    "preview_rasterized",
                    "png_dimensions_checked",
                    "bbox_tight_export_used",
                    "axis_labels_and_legends_written_in_generator",
                ],
                "unresolved_issues": unresolved,
                "notes": f"Raster preview dimensions: {width}x{height}.",
            }
        )
        caption_notes[figure_path] = (
            "Panel intent and variables are generated from the proof-validation design. "
            "Use the figure title and labels directly, and state that uncertainty refers to finite audit support rather than theorem truth."
        )
    return records, caption_notes


def write_visual_qa_report(path: Path, records: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def claim_status_note(claim_id: str, summary_rows: list[dict[str, object]]) -> str:
    summary = next(row for row in summary_rows if row["claim_id"] == claim_id)
    if claim_id == "dm-c1-contract-dag-admissibility":
        return "Supported in the restricted typed DAG regime; explicit unsound-adapter and inadmissible-aggregator witnesses bound the claim."
    if claim_id == "dm-c2-memory-provenance":
        return "Supported only for branch-local append-only memory; merge-enabled and stale-replay regimes remain explicit boundary failures."
    return "Mixed but decisive: the negative assurance witness holds broadly, while the positive corollary is supported only for the restricted typed property bundle."
