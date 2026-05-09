"""LLM-as-judge for qualitative criteria B1-B4.

Uses Opus 4.7 (configurable) to score each LLM response on a 1-5 scale for:
  B1 actionability — Is the answer something a developer can act on?
  B2 clarity       — Is it well-structured and unambiguous?
  B3 specificity   — Concrete (file:line, function names, numbers) vs vague?
  B4 false_positives_count — Items that look authoritative but contradict the truth.

The judge is given:
  - The original prompt
  - The LLM's response
  - The ground-truth payload (so it can spot fabricated claims)

Outputs runs/<timestamp>/judge_scores.json — keyed by (prompt_id, variant, run).

Robustness: response is forced into JSON via prompt; bad JSON falls back to
a stub with score=null and the raw judge text recorded for manual inspection.
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml
from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console

console = Console()

JUDGE_SYSTEM = """You are an evaluator scoring an AI assistant's analysis of a code repository.
Score on integer 1-5 scales (5 = excellent, 1 = poor) along four axes:

B1 actionability — Can a developer act on this answer? Concrete recommendations score high; vague advice scores low.
B2 clarity — Is the answer well-organized, unambiguous, and easy to follow?
B3 specificity — Does it cite real file paths, function names, and numbers? Or does it stay generic?
B4 false_positives — How many specific claims are demonstrably wrong (contradicted by ground truth)?
   Score this as a non-negative INTEGER count (0 = none observed), not a 1-5 rating.

Be strict. Hallucinated function names or invented file paths count as false positives even if they sound plausible.
Output ONLY a JSON object with keys: B1, B2, B3, B4, rationale. No prose before or after.
"""


def _build_judge_prompt(prompt_text: str, response_text: str, truth: dict[str, Any]) -> str:
    truth_excerpt = json.dumps(truth, indent=2)
    if len(truth_excerpt) > 8000:
        truth_excerpt = truth_excerpt[:8000] + "\n... [truncated]"
    return (
        f"## Original prompt to the AI\n\n{prompt_text}\n\n"
        f"## AI response to evaluate\n\n{response_text}\n\n"
        f"## Ground truth (deterministic data the AI should align with)\n\n"
        f"```json\n{truth_excerpt}\n```\n\n"
        f"Now score the response. Respond with JSON only."
    )


def _parse_judge_json(raw: str) -> dict[str, Any]:
    raw = raw.strip()
    if raw.startswith("```"):
        # strip code fences
        lines = raw.split("\n")
        raw = "\n".join(line for line in lines if not line.startswith("```"))
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # try to extract first {...} block
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(raw[start : end + 1])
            except json.JSONDecodeError:
                pass
        return {"B1": None, "B2": None, "B3": None, "B4": None, "rationale": f"PARSE_ERROR: {raw[:500]}"}


def main(run_dir: str) -> None:
    load_dotenv()
    root = Path(run_dir)
    truth_dir = root / "truth"
    if not truth_dir.exists():
        print(f"ERROR: no truth/ in {root}. Run ground_truth.py first.")
        sys.exit(1)

    prompts_def = yaml.safe_load((Path(__file__).parent / "prompts.yaml").read_text(encoding="utf-8"))
    prompt_lookup = {p["id"]: p["prompt"] for p in prompts_def["prompts"]}

    client = Anthropic(max_retries=8)
    judge_model = os.environ.get("JUDGE_MODEL", "claude-opus-4-7")
    # Newer models (Opus 4.7+) deprecate the temperature parameter.
    accepts_temperature = not judge_model.startswith(("claude-opus-4-7", "claude-opus-5", "claude-sonnet-5"))

    # Load any prior judge_scores.json so a partial re-run resumes instead of redoing all calls.
    existing_path = root / "judge_scores.json"
    existing: dict[str, Any] = {}
    if existing_path.exists():
        existing = json.loads(existing_path.read_text(encoding="utf-8"))

    grouped: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: {"no_mcp": [], "with_mcp": []})

    for variant in ("no_mcp", "with_mcp"):
        for run_file in sorted((root / variant).glob("*__run*.json")):
            stem = run_file.stem
            pid = stem.split("__run")[0]
            truth_path = truth_dir / f"{pid}.json"
            prompt_text = prompt_lookup.get(pid)
            if not truth_path.exists() or prompt_text is None:
                continue
            truth = json.loads(truth_path.read_text(encoding="utf-8"))
            run = json.loads(run_file.read_text(encoding="utf-8"))

            run_rel = str(run_file.relative_to(root))
            already = next(
                (r for r in existing.get(pid, {}).get(variant, []) if r.get("_run_file") == run_rel),
                None,
            )
            if already is not None and already.get("rationale", "").startswith("JUDGE_ERROR") is False:
                grouped[pid][variant].append(already)
                continue

            console.log(f"Judging {pid} {variant} {run_file.name}")
            judge_input = _build_judge_prompt(prompt_text, run["text"], truth)
            kwargs: dict[str, Any] = {
                "model": judge_model,
                "max_tokens": 1024,
                "system": JUDGE_SYSTEM,
                "messages": [{"role": "user", "content": judge_input}],
            }
            if accepts_temperature:
                kwargs["temperature"] = 0
            try:
                resp = client.messages.create(**kwargs)
            except Exception as exc:
                console.log(f"[red]Judge failed:[/red] {type(exc).__name__}: {exc}")
                grouped[pid][variant].append({
                    "B1": None, "B2": None, "B3": None, "B4": None,
                    "rationale": f"JUDGE_ERROR: {type(exc).__name__}: {exc}",
                    "_run_file": run_rel,
                })
                continue
            raw = "".join(b.text for b in resp.content if b.type == "text")
            scores = _parse_judge_json(raw)
            scores["_run_file"] = run_rel
            scores["_judge_usage"] = resp.usage.model_dump()
            grouped[pid][variant].append(scores)
            # Flush after each judgment so a crash halfway through doesn't lose progress.
            existing_path.write_text(json.dumps(grouped, indent=2), encoding="utf-8")

    existing_path.write_text(json.dumps(grouped, indent=2), encoding="utf-8")
    console.print(f"\n[bold green]Judge scores written to:[/bold green] {existing_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python judge.py runs/<timestamp>")
        sys.exit(1)
    main(sys.argv[1])
