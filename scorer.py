"""Score LLM outputs against gitVision ground truth (criteria A1-A6, C1-C3).

Strategy:
  - Extract candidate "claims" from the LLM text (file paths, function names,
    numerical values).
  - Compare against ground truth structures (sets, lists, numbers).
  - Hallucination = mentioned by LLM, absent from ground truth.
  - Recall      = ground truth items the LLM mentioned.
  - Precision   = mentioned items present in ground truth / total mentioned.
  - Numeric error = mean absolute error between LLM-stated numbers and truth.
  - Specificity = number of distinct named entities mentioned.
  - Consistency = computed across multiple runs for the same prompt.

Per-prompt schemas live in PROMPT_TRUTH_SHAPE — each describes how to extract
the canonical "set of items" + "key numerical claims" from the truth payload.

Outputs runs/<timestamp>/scores.json and a per-run scores summary.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

# Pattern: identifier-like names, file paths with slashes/extensions.
FUNC_NAME_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]{2,})\b")
FILE_PATH_RE = re.compile(r"\b([\w./-]+\.(?:go|ts|js|py|java|cs|rb|php))\b")
NUMBER_RE = re.compile(r"\b(\d+(?:\.\d+)?)\b")


def _extract_text_artifacts(text: str) -> dict[str, set[str] | list[float]]:
    """Pull out file paths, identifier-like names, and numbers."""
    files = set(FILE_PATH_RE.findall(text))
    identifiers = set(FUNC_NAME_RE.findall(text))
    # Drop common english noise from identifiers
    noise = {
        "The", "This", "That", "And", "But", "For", "With", "From", "Has",
        "Have", "Are", "Was", "Were", "Will", "Would", "Could", "Should",
        "Function", "File", "Files", "Functions", "Code", "Test", "Tests",
        "Production", "Coverage", "Complexity", "Module", "Package",
    }
    identifiers = {i for i in identifiers if i not in noise and len(i) >= 3}
    numbers = [float(n) for n in NUMBER_RE.findall(text)]
    return {"files": files, "identifiers": identifiers, "numbers": numbers}


def _truth_shape(prompt_id: str, truth: dict[str, Any]) -> dict[str, Any]:
    """Return canonical {files, identifiers, key_numbers} from the ground truth."""
    files: set[str] = set()
    identifiers: set[str] = set()
    key_numbers: dict[str, float] = {}

    if prompt_id == "T1_blast_radius":
        for direction in ("incoming", "outgoing"):
            for edge in truth.get(direction, []) or []:
                f = edge.get("file") or edge.get("filePath")
                fn = edge.get("function") or edge.get("name")
                if f:
                    files.add(f)
                if fn:
                    identifiers.add(fn)
        counts = truth.get("counts", {}) or {}
        if "incoming" in counts:
            key_numbers["incoming_count"] = float(counts["incoming"])
        if "outgoing" in counts:
            key_numbers["outgoing_count"] = float(counts["outgoing"])

    elif prompt_id in ("T2_duplicates", "T4_complexity_top"):
        for group in truth.get("groups", []) or []:
            for member in group.get("members", []) or []:
                if member.get("filePath"):
                    files.add(member["filePath"])
                if member.get("name"):
                    identifiers.add(member["name"])
        if "groupCount" in truth:
            key_numbers["group_count"] = float(truth["groupCount"])

    elif prompt_id == "T3_untested_hotspots":
        for spot in truth.get("hotspots", []) or []:
            if spot.get("filePath"):
                files.add(spot["filePath"])
            if spot.get("name"):
                identifiers.add(spot["name"])
        totals = truth.get("totals", {}) or {}
        for k in ("prodFunctions", "testedProdFunctions", "testFiles", "coveragePct"):
            if k in totals and totals[k] is not None:
                key_numbers[k] = float(totals[k])

    elif prompt_id == "T5_signals_health":
        # Signals don't necessarily reference files, but signal IDs are identifiers.
        for bucket in ("working", "needsWork", "questions"):
            for sig in (truth.get("signals", {}) or {}).get(bucket, []) or []:
                if sig.get("id"):
                    identifiers.add(sig["id"])
        totals = truth.get("totals", {}) or {}
        for k, v in totals.items():
            if v is not None:
                key_numbers[k] = float(v)

    elif prompt_id == "T6_architecture_overview":
        for h in truth.get("hotspots", []) or []:
            if h.get("path"):
                files.add(h["path"])
        repo = truth.get("repo", {}) or {}
        if repo.get("stars") is not None:
            key_numbers["stars"] = float(repo["stars"])
        if truth.get("contributors") is not None:
            key_numbers["contributors"] = float(truth["contributors"])
        if truth.get("pullRequests") is not None:
            key_numbers["pullRequests"] = float(truth["pullRequests"])

    elif prompt_id == "T7_refactor_priority":
        # Composite — gather files/identifiers from all sub-truths.
        signals = truth.get("signals", {}) or {}
        for bucket in ("working", "needsWork", "questions"):
            for sig in (signals.get("signals", {}) or {}).get(bucket, []) or []:
                if sig.get("id"):
                    identifiers.add(sig["id"])
        hotspots = truth.get("untested_hotspots", {}) or {}
        for h in hotspots.get("hotspots", []) or []:
            if h.get("filePath"):
                files.add(h["filePath"])
            if h.get("name"):
                identifiers.add(h["name"])
        dupes = truth.get("find_duplicates", {}) or {}
        for group in dupes.get("groups", []) or []:
            for m in group.get("members", []) or []:
                if m.get("filePath"):
                    files.add(m["filePath"])
                if m.get("name"):
                    identifiers.add(m["name"])

    return {"files": files, "identifiers": identifiers, "key_numbers": key_numbers}


def _score_run(run: dict[str, Any], truth_shape: dict[str, Any]) -> dict[str, Any]:
    text = run["text"]
    extracted = _extract_text_artifacts(text)

    truth_files = truth_shape["files"]
    truth_idents = truth_shape["identifiers"]
    truth_numbers = truth_shape["key_numbers"]

    mentioned_files = extracted["files"]
    mentioned_idents = extracted["identifiers"]

    # A1 precision = (matched / mentioned) for files+identifiers
    matched_files = mentioned_files & truth_files
    matched_idents = mentioned_idents & truth_idents
    total_mentioned = len(mentioned_files) + len(mentioned_idents)
    total_matched = len(matched_files) + len(matched_idents)
    precision = (total_matched / total_mentioned) if total_mentioned else None

    # A2 hallucination rate = (unmatched / mentioned)
    hallucination_rate = (1.0 - precision) if precision is not None else None

    # A3 recall = matched / truth_total (only if truth has items)
    total_truth = len(truth_files) + len(truth_idents)
    recall = (total_matched / total_truth) if total_truth else None

    # A4 numeric error: for each truth key_number, find a closest number in text
    numeric_errors: dict[str, float] = {}
    for k, v in truth_numbers.items():
        if not extracted["numbers"]:
            continue
        # naive: closest numeric mentioned in text
        best = min(extracted["numbers"], key=lambda x: abs(x - v))
        numeric_errors[k] = abs(best - v)
    mean_numeric_error = statistics.fmean(numeric_errors.values()) if numeric_errors else None

    # A5 specificity = count of distinct named entities mentioned
    specificity = len(mentioned_files) + len(mentioned_idents)

    return {
        "variant": run["variant"],
        "A1_precision": precision,
        "A2_hallucination_rate": hallucination_rate,
        "A3_recall": recall,
        "A4_mean_numeric_error": mean_numeric_error,
        "A4_per_key": numeric_errors,
        "A5_specificity": specificity,
        "C1_latency_s": run.get("latency_s"),
        "C2_input_tokens": run.get("usage", {}).get("input_tokens"),
        "C2_output_tokens": run.get("usage", {}).get("output_tokens"),
        "C2_cache_creation_tokens": run.get("usage", {}).get("cache_creation_input_tokens", 0) or 0,
        "C2_cache_read_tokens": run.get("usage", {}).get("cache_read_input_tokens", 0) or 0,
        "C3_tool_calls": len(run.get("tool_calls", [])),
        "_debug": {
            "matched_files": sorted(matched_files),
            "matched_idents": sorted(matched_idents)[:30],
            "mentioned_files_count": len(mentioned_files),
            "mentioned_idents_count": len(mentioned_idents),
        },
    }


def _consistency(scored_runs: list[dict[str, Any]]) -> dict[str, Any]:
    """A6: how much do A1/A3 vary across runs of the same (variant, prompt)?"""
    if len(scored_runs) < 2:
        return {"A6_precision_stdev": None, "A6_recall_stdev": None}
    precisions = [r["A1_precision"] for r in scored_runs if r["A1_precision"] is not None]
    recalls = [r["A3_recall"] for r in scored_runs if r["A3_recall"] is not None]
    return {
        "A6_precision_stdev": statistics.pstdev(precisions) if len(precisions) >= 2 else None,
        "A6_recall_stdev": statistics.pstdev(recalls) if len(recalls) >= 2 else None,
    }


def main(run_dir: str) -> None:
    root = Path(run_dir)
    truth_dir = root / "truth"
    if not truth_dir.exists():
        print(f"ERROR: no truth/ directory in {root}. Run ground_truth.py first.")
        sys.exit(1)

    # group runs: {prompt_id: {variant: [run_score, ...]}}
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: {"no_mcp": [], "with_mcp": []})

    for variant in ("no_mcp", "with_mcp"):
        for run_file in sorted((root / variant).glob("*__run*.json")):
            stem = run_file.stem  # T1_blast_radius__run0
            pid = stem.split("__run")[0]
            truth_path = truth_dir / f"{pid}.json"
            if not truth_path.exists():
                print(f"  skipping {pid}: missing truth")
                continue
            truth = json.loads(truth_path.read_text(encoding="utf-8"))
            shape = _truth_shape(pid, truth)
            run = json.loads(run_file.read_text(encoding="utf-8"))
            scored = _score_run(run, shape)
            scored["run_file"] = str(run_file.relative_to(root))
            grouped[pid][variant].append(scored)

    summary: dict[str, Any] = {}
    for pid, by_variant in grouped.items():
        per_variant: dict[str, Any] = {}
        for variant, scored_runs in by_variant.items():
            if not scored_runs:
                continue
            avg = lambda key: statistics.fmean([r[key] for r in scored_runs if r.get(key) is not None]) if any(r.get(key) is not None for r in scored_runs) else None  # noqa: E731
            per_variant[variant] = {
                "runs": scored_runs,
                "avg_A1_precision": avg("A1_precision"),
                "avg_A2_hallucination_rate": avg("A2_hallucination_rate"),
                "avg_A3_recall": avg("A3_recall"),
                "avg_A4_mean_numeric_error": avg("A4_mean_numeric_error"),
                "avg_A5_specificity": avg("A5_specificity"),
                **_consistency(scored_runs),
                "avg_C1_latency_s": avg("C1_latency_s"),
                "avg_C2_input_tokens": avg("C2_input_tokens"),
                "avg_C2_output_tokens": avg("C2_output_tokens"),
                "avg_C2_cache_creation_tokens": avg("C2_cache_creation_tokens"),
                "avg_C2_cache_read_tokens": avg("C2_cache_read_tokens"),
                "avg_C3_tool_calls": avg("C3_tool_calls"),
            }
        summary[pid] = per_variant

    out = root / "scores.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Scores written to: {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python scorer.py runs/<timestamp>")
        sys.exit(1)
    main(sys.argv[1])
