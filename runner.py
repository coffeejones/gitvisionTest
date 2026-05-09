"""A/B runner: same prompt, same model, with vs without gitVision MCP.

Variant A (no_mcp): No tools provided. Claude must rely on training-data memory.
Variant B (with_mcp): gitVision MCP tools wired in via stdio. Claude can call them
in an agentic loop until it produces a final text answer.

Outputs: runs/<timestamp>/{no_mcp,with_mcp}/<prompt_id>__run<n>.json with full
trace (messages, tool calls, usage, latency).
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console

from mcp_session import GitvisionConfig, call_tool, list_tools, open_gitvision

console = Console()

MAX_TOOL_HOPS = 12  # cap agentic loop


def _load_prompts(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _seed_user_message(prompt_text: str, repo_url: str, subdir: str | None) -> str:
    scope = f" (focus subdirectory: `{subdir}`)" if subdir else ""
    return (
        f"Target repository: {repo_url}{scope}\n\n"
        f"---\n\n{prompt_text}"
    )


def _run_no_mcp(client: Anthropic, model: str, user_msg: str, temperature: float) -> dict[str, Any]:
    t0 = time.monotonic()
    resp = client.messages.create(
        model=model,
        max_tokens=4096,
        temperature=temperature,
        messages=[{"role": "user", "content": user_msg}],
    )
    elapsed = time.monotonic() - t0
    text = "".join(b.text for b in resp.content if b.type == "text")
    return {
        "variant": "no_mcp",
        "model": model,
        "text": text,
        "tool_calls": [],
        "usage": resp.usage.model_dump(),
        "latency_s": elapsed,
        "stop_reason": resp.stop_reason,
    }


def _strip_cache_control(messages: list[dict[str, Any]]) -> None:
    """Remove cache_control markers from prior tool_results so only the latest
    block carries one. Anthropic allows max 4 breakpoints per request — leaving
    stale markers wastes those slots and may cause API errors at scale."""
    for msg in messages:
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                block.pop("cache_control", None)


async def _run_with_mcp(
    client: Anthropic,
    model: str,
    user_msg: str,
    temperature: float,
    cfg: GitvisionConfig,
) -> dict[str, Any]:
    async with open_gitvision(cfg) as session:
        tools = await list_tools(session)
        # Cache the entire tools array (one breakpoint at the end caches everything before it).
        # Tools are identical every hop AND every prompt, so this is a permanent cache hit.
        if tools:
            tools[-1]["cache_control"] = {"type": "ephemeral"}

        messages: list[dict[str, Any]] = [{"role": "user", "content": user_msg}]
        tool_call_log: list[dict[str, Any]] = []
        total_input = 0
        total_output = 0
        total_cache_create = 0
        total_cache_read = 0
        t0 = time.monotonic()

        for hop in range(MAX_TOOL_HOPS):
            resp = client.messages.create(
                model=model,
                max_tokens=4096,
                temperature=temperature,
                tools=tools,
                messages=messages,
            )
            usage = resp.usage
            total_input += usage.input_tokens
            total_output += usage.output_tokens
            total_cache_create += getattr(usage, "cache_creation_input_tokens", 0) or 0
            total_cache_read += getattr(usage, "cache_read_input_tokens", 0) or 0

            if resp.stop_reason != "tool_use":
                final_text = "".join(b.text for b in resp.content if b.type == "text")
                return {
                    "variant": "with_mcp",
                    "model": model,
                    "text": final_text,
                    "tool_calls": tool_call_log,
                    "usage": {
                        "input_tokens": total_input,
                        "output_tokens": total_output,
                        "cache_creation_input_tokens": total_cache_create,
                        "cache_read_input_tokens": total_cache_read,
                    },
                    "latency_s": time.monotonic() - t0,
                    "stop_reason": resp.stop_reason,
                    "hops": hop + 1,
                }

            messages.append({"role": "assistant", "content": [b.model_dump() for b in resp.content]})

            tool_results: list[dict[str, Any]] = []
            for block in resp.content:
                if block.type != "tool_use":
                    continue
                console.log(f"[cyan]→ tool_use[/cyan] {block.name}({json.dumps(block.input)[:120]})")
                result = await call_tool(session, block.name, block.input)
                tool_call_log.append({
                    "hop": hop,
                    "name": block.name,
                    "input": block.input,
                    "is_error": result["is_error"],
                    "output_text_len": len(result["text"]),
                    "output_preview": result["text"][:500],
                })
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result["text"],
                    "is_error": result["is_error"],
                })

            # Drop cache markers from older tool_results so we only carry the latest breakpoint.
            _strip_cache_control(messages)
            # Mark the last tool_result with cache_control — caches everything in messages so
            # far. Combined with the tools cache breakpoint, hops 2+ read 90% from cache.
            if tool_results:
                tool_results[-1]["cache_control"] = {"type": "ephemeral"}

            messages.append({"role": "user", "content": tool_results})

        return {
            "variant": "with_mcp",
            "model": model,
            "text": "[ERROR: hit MAX_TOOL_HOPS without final text]",
            "tool_calls": tool_call_log,
            "usage": {
                "input_tokens": total_input,
                "output_tokens": total_output,
                "cache_creation_input_tokens": total_cache_create,
                "cache_read_input_tokens": total_cache_read,
            },
            "latency_s": time.monotonic() - t0,
            "stop_reason": "max_hops",
            "hops": MAX_TOOL_HOPS,
        }


async def main() -> None:
    load_dotenv()
    repo_root = Path(__file__).parent
    config = _load_prompts(repo_root / "prompts.yaml")

    repo_url = os.environ.get("TARGET_REPO_URL", config["repo"]["url"])
    subdir = os.environ.get("TARGET_REPO_SUBDIR", config["repo"].get("subdir"))
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
    runs_per_prompt = int(os.environ.get("EVAL_RUNS_PER_PROMPT", "3"))
    temperature = float(os.environ.get("EVAL_TEMPERATURE", "0"))

    timestamp = os.environ.get("EVAL_TIMESTAMP") or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_root = repo_root / "runs" / timestamp
    (run_root / "no_mcp").mkdir(parents=True, exist_ok=True)
    (run_root / "with_mcp").mkdir(parents=True, exist_ok=True)

    client = Anthropic(max_retries=8)
    cfg = GitvisionConfig.from_env()

    for prompt_def in config["prompts"]:
        pid = prompt_def["id"]
        user_msg = _seed_user_message(prompt_def["prompt"], repo_url, subdir)

        for run_idx in range(runs_per_prompt):
            console.rule(f"[bold]{pid}[/bold] · run {run_idx + 1}/{runs_per_prompt}")

            a_path = run_root / "no_mcp" / f"{pid}__run{run_idx}.json"
            if a_path.exists():
                console.log(f"[dim]A: no_mcp — skipped (already exists)[/dim]")
            else:
                console.log(f"[yellow]A: no_mcp[/yellow]")
                try:
                    a = _run_no_mcp(client, model, user_msg, temperature)
                    a_path.write_text(json.dumps(a, indent=2), encoding="utf-8")
                except Exception as exc:
                    console.log(f"[red]A: no_mcp failed:[/red] {type(exc).__name__}: {exc}")
                    a_path.write_text(
                        json.dumps({"variant": "no_mcp", "error": f"{type(exc).__name__}: {exc}", "text": ""}, indent=2),
                        encoding="utf-8",
                    )

            b_path = run_root / "with_mcp" / f"{pid}__run{run_idx}.json"
            if b_path.exists():
                console.log(f"[dim]B: with_mcp — skipped (already exists)[/dim]")
            else:
                console.log(f"[green]B: with_mcp[/green]")
                try:
                    b = await _run_with_mcp(client, model, user_msg, temperature, cfg)
                    b_path.write_text(json.dumps(b, indent=2), encoding="utf-8")
                except Exception as exc:
                    console.log(f"[red]B: with_mcp failed:[/red] {type(exc).__name__}: {exc}")
                    b_path.write_text(
                        json.dumps({"variant": "with_mcp", "error": f"{type(exc).__name__}: {exc}", "text": ""}, indent=2),
                        encoding="utf-8",
                    )

    (run_root / "manifest.json").write_text(
        json.dumps({
            "timestamp": timestamp,
            "model": model,
            "repo_url": repo_url,
            "subdir": subdir,
            "runs_per_prompt": runs_per_prompt,
            "temperature": temperature,
            "prompts": [p["id"] for p in config["prompts"]],
        }, indent=2),
        encoding="utf-8",
    )
    console.print(f"\n[bold green]Done.[/bold green] Results in: {run_root}")


if __name__ == "__main__":
    asyncio.run(main())
