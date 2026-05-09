"""Render scores.json + judge_scores.json into a readable markdown report.

For each prompt, shows side-by-side no_mcp vs with_mcp on every criterion,
plus aggregate deltas. Big greens = MCP win, big reds = MCP loss / regression.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path
from typing import Any


def _fmt(v: Any, digits: int = 3, suffix: str = "") -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{digits}f}{suffix}"
    return f"{v}{suffix}"


def _delta(b: float | None, a: float | None, *, lower_is_better: bool = False) -> str:
    if a is None or b is None:
        return "—"
    diff = b - a
    if abs(diff) < 1e-9:
        return "0"
    arrow = ""
    if (lower_is_better and diff < 0) or (not lower_is_better and diff > 0):
        arrow = "✓ "  # MCP improves on this metric
    elif (lower_is_better and diff > 0) or (not lower_is_better and diff < 0):
        arrow = "✗ "  # MCP regresses
    return f"{arrow}{diff:+.3f}"


def _row(label: str, a: Any, b: Any, *, lower_is_better: bool = False, digits: int = 3, suffix: str = "") -> str:
    return f"| {label} | {_fmt(a, digits, suffix)} | {_fmt(b, digits, suffix)} | {_delta(b, a, lower_is_better=lower_is_better)} |"


def main(run_dir: str) -> None:
    root = Path(run_dir)
    scores = json.loads((root / "scores.json").read_text(encoding="utf-8"))
    judge_path = root / "judge_scores.json"
    judge: dict[str, Any] = json.loads(judge_path.read_text(encoding="utf-8")) if judge_path.exists() else {}

    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))

    out: list[str] = []
    out.append(f"# gitVision MCP eval — {manifest['timestamp']}")
    out.append("")
    out.append(f"- **Repo:** {manifest['repo_url']} (`{manifest.get('subdir') or 'whole repo'}`)")
    out.append(f"- **Model:** {manifest['model']}")
    out.append(f"- **Runs per prompt:** {manifest['runs_per_prompt']}")
    out.append(f"- **Temperature:** {manifest['temperature']}")
    out.append("")
    out.append("Legend: `✓` = MCP improves the metric · `✗` = MCP regresses · A1/A3/A5/B* higher is better, A2/A4/A6/C* lower is better.")
    out.append("")

    aggregate_a1: list[tuple[float, float]] = []
    aggregate_a2: list[tuple[float, float]] = []
    aggregate_a3: list[tuple[float, float]] = []
    aggregate_a5: list[tuple[float, float]] = []
    aggregate_lat: list[tuple[float, float]] = []
    aggregate_tok: list[tuple[float, float]] = []

    for pid, by_variant in scores.items():
        a = by_variant.get("no_mcp", {})
        b = by_variant.get("with_mcp", {})

        out.append(f"## {pid}")
        out.append("")
        out.append("| Metric | no_mcp | with_mcp | Δ |")
        out.append("|---|---:|---:|---:|")
        out.append(_row("A1 precision", a.get("avg_A1_precision"), b.get("avg_A1_precision")))
        out.append(_row("A2 hallucination_rate", a.get("avg_A2_hallucination_rate"), b.get("avg_A2_hallucination_rate"), lower_is_better=True))
        out.append(_row("A3 recall", a.get("avg_A3_recall"), b.get("avg_A3_recall")))
        out.append(_row("A4 numeric error (mean abs)", a.get("avg_A4_mean_numeric_error"), b.get("avg_A4_mean_numeric_error"), lower_is_better=True))
        out.append(_row("A5 specificity (count)", a.get("avg_A5_specificity"), b.get("avg_A5_specificity"), digits=1))
        out.append(_row("A6 precision stdev (consistency)", a.get("A6_precision_stdev"), b.get("A6_precision_stdev"), lower_is_better=True))
        out.append(_row("A6 recall stdev", a.get("A6_recall_stdev"), b.get("A6_recall_stdev"), lower_is_better=True))
        out.append(_row("C1 latency (s)", a.get("avg_C1_latency_s"), b.get("avg_C1_latency_s"), lower_is_better=True, digits=2))
        out.append(_row("C2 input tokens", a.get("avg_C2_input_tokens"), b.get("avg_C2_input_tokens"), lower_is_better=True, digits=0))
        out.append(_row("C2 output tokens", a.get("avg_C2_output_tokens"), b.get("avg_C2_output_tokens"), lower_is_better=True, digits=0))
        out.append(_row("C2 cache read tokens", a.get("avg_C2_cache_read_tokens"), b.get("avg_C2_cache_read_tokens"), digits=0))
        out.append(_row("C2 cache write tokens", a.get("avg_C2_cache_creation_tokens"), b.get("avg_C2_cache_creation_tokens"), digits=0))
        out.append(_row("C3 tool calls", a.get("avg_C3_tool_calls"), b.get("avg_C3_tool_calls"), digits=1))

        # Judge B-criteria, averaged across runs
        if pid in judge:
            ja_runs = judge[pid].get("no_mcp", [])
            jb_runs = judge[pid].get("with_mcp", [])
            for k in ("B1", "B2", "B3", "B4"):
                a_vals = [r[k] for r in ja_runs if isinstance(r.get(k), (int, float))]
                b_vals = [r[k] for r in jb_runs if isinstance(r.get(k), (int, float))]
                a_avg = statistics.fmean(a_vals) if a_vals else None
                b_avg = statistics.fmean(b_vals) if b_vals else None
                lower = (k == "B4")  # false-positives count: lower = better
                out.append(_row(f"{k} (judge)", a_avg, b_avg, lower_is_better=lower, digits=2))

        out.append("")

        # collect for aggregate
        if a.get("avg_A1_precision") is not None and b.get("avg_A1_precision") is not None:
            aggregate_a1.append((a["avg_A1_precision"], b["avg_A1_precision"]))
        if a.get("avg_A2_hallucination_rate") is not None and b.get("avg_A2_hallucination_rate") is not None:
            aggregate_a2.append((a["avg_A2_hallucination_rate"], b["avg_A2_hallucination_rate"]))
        if a.get("avg_A3_recall") is not None and b.get("avg_A3_recall") is not None:
            aggregate_a3.append((a["avg_A3_recall"], b["avg_A3_recall"]))
        if a.get("avg_A5_specificity") is not None and b.get("avg_A5_specificity") is not None:
            aggregate_a5.append((a["avg_A5_specificity"], b["avg_A5_specificity"]))
        if a.get("avg_C1_latency_s") is not None and b.get("avg_C1_latency_s") is not None:
            aggregate_lat.append((a["avg_C1_latency_s"], b["avg_C1_latency_s"]))
        if a.get("avg_C2_output_tokens") is not None and b.get("avg_C2_output_tokens") is not None:
            aggregate_tok.append((a["avg_C2_output_tokens"], b["avg_C2_output_tokens"]))

    # Aggregate summary
    out.append("## Aggregate (mean across prompts)")
    out.append("")
    out.append("| Metric | no_mcp | with_mcp | Δ |")
    out.append("|---|---:|---:|---:|")

    def _agg_row(label: str, pairs: list[tuple[float, float]], *, lower: bool = False, digits: int = 3) -> str:
        if not pairs:
            return f"| {label} | — | — | — |"
        a_mean = statistics.fmean(p[0] for p in pairs)
        b_mean = statistics.fmean(p[1] for p in pairs)
        return _row(label, a_mean, b_mean, lower_is_better=lower, digits=digits)

    out.append(_agg_row("A1 precision", aggregate_a1))
    out.append(_agg_row("A2 hallucination_rate", aggregate_a2, lower=True))
    out.append(_agg_row("A3 recall", aggregate_a3))
    out.append(_agg_row("A5 specificity", aggregate_a5, digits=1))
    out.append(_agg_row("C1 latency (s)", aggregate_lat, lower=True, digits=2))
    out.append(_agg_row("C2 output tokens", aggregate_tok, lower=True, digits=0))
    out.append("")

    out.append("---")
    out.append("")
    out.append(
        "_How to read this:_ A1-A4 measure factual fidelity vs the gitVision ground truth. "
        "A5 measures how concrete the answer was. A6 measures cross-run stability. "
        "B1-B4 are LLM-as-judge ratings. C1-C3 are operational cost. "
        "Big positive deltas on A1/A3/A5/B1-B3 plus big negative deltas on A2/A4/B4 "
        "indicate the MCP is providing real lift over the model's prior."
    )

    report_path = root / "report.md"
    report_path.write_text("\n".join(out), encoding="utf-8")
    print(f"Report written to: {report_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python report.py runs/<timestamp>")
        sys.exit(1)
    main(sys.argv[1])
