"""Fetch ground-truth signals directly from the gitVision MCP server.

Per prompt in prompts.yaml, calls the named tool with the named args and
saves the structured response to runs/<timestamp>/truth/<prompt_id>.json.

The 'truth' here is exactly what the MCP itself produces — the eval premise
is that this output is deterministic and ~100% accurate. The scorer then
compares LLM claims against this baseline.

Composite ground truths (T7_refactor_priority) are produced by gathering
signals + untested_hotspots + find_duplicates and storing all three.
"""
from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from rich.console import Console

from mcp_session import GitvisionConfig, call_tool, open_gitvision

console = Console()


COMPOSITE_TOOLS = ["signals", "untested_hotspots", "find_duplicates"]


async def _fetch_session_id(session, repo_url: str, subdir: str | None) -> tuple[str, dict[str, Any]]:
    args: dict[str, Any] = {"repoUrl": repo_url}
    if subdir:
        args["subdir"] = subdir
    console.log(f"[cyan]analyze_repo[/cyan] {repo_url} subdir={subdir}")
    result = await call_tool(session, "analyze_repo", args)
    payload = json.loads(result["text"]) if result["text"] else {}
    session_id = payload.get("sessionId")
    if not session_id:
        raise RuntimeError(f"analyze_repo returned no sessionId. Payload: {payload}")
    return session_id, payload


async def main() -> None:
    load_dotenv()
    repo_root = Path(__file__).parent
    config = yaml.safe_load((repo_root / "prompts.yaml").read_text(encoding="utf-8"))

    repo_url = os.environ.get("TARGET_REPO_URL", config["repo"]["url"])
    subdir = os.environ.get("TARGET_REPO_SUBDIR", config["repo"].get("subdir"))

    timestamp_arg = os.environ.get("EVAL_TIMESTAMP")
    if timestamp_arg:
        run_root = repo_root / "runs" / timestamp_arg
    else:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        run_root = repo_root / "runs" / timestamp
    truth_dir = run_root / "truth"
    truth_dir.mkdir(parents=True, exist_ok=True)

    cfg = GitvisionConfig.from_env()

    async with open_gitvision(cfg) as session:
        session_id, analyze_payload = await _fetch_session_id(session, repo_url, subdir)
        (truth_dir / "_session.json").write_text(
            json.dumps({"sessionId": session_id, "analyze_repo": analyze_payload}, indent=2),
            encoding="utf-8",
        )

        for prompt_def in config["prompts"]:
            pid = prompt_def["id"]
            gt = prompt_def.get("ground_truth", {})
            tool_name = gt.get("tool")

            if tool_name == "analyze_repo":
                (truth_dir / f"{pid}.json").write_text(
                    json.dumps(analyze_payload, indent=2), encoding="utf-8"
                )
                console.log(f"[green]✓[/green] {pid} (reused analyze_repo)")
                continue

            if tool_name == "composite":
                composite: dict[str, Any] = {}
                for sub in COMPOSITE_TOOLS:
                    args = {"sessionId": session_id}
                    console.log(f"[cyan]{sub}[/cyan] (composite for {pid})")
                    result = await call_tool(session, sub, args)
                    composite[sub] = json.loads(result["text"]) if result["text"] else {}
                (truth_dir / f"{pid}.json").write_text(json.dumps(composite, indent=2), encoding="utf-8")
                console.log(f"[green]✓[/green] {pid}")
                continue

            args = {"sessionId": session_id, **gt.get("args", {})}
            console.log(f"[cyan]{tool_name}[/cyan] {pid}")
            result = await call_tool(session, tool_name, args)
            payload = json.loads(result["text"]) if result["text"] else {}
            (truth_dir / f"{pid}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
            console.log(f"[green]✓[/green] {pid}")

    console.print(f"\n[bold green]Ground truth saved to:[/bold green] {truth_dir}")


if __name__ == "__main__":
    asyncio.run(main())
