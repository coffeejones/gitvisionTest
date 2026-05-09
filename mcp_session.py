"""Spawn the gitVision MCP server over stdio and expose its tools.

Used by both runner.py (variant B) and ground_truth.py.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any, AsyncIterator

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@dataclass
class GitvisionConfig:
    repo_path: str
    cmd: str
    args: list[str]

    @classmethod
    def from_env(cls) -> "GitvisionConfig":
        repo_path = os.environ["GITVISION_REPO_PATH"]
        cmd = os.environ.get("GITVISION_MCP_CMD", "node")
        raw_args = os.environ.get("GITVISION_MCP_ARGS", "mcp/buildServer.js")
        args = raw_args.split()
        return cls(repo_path=repo_path, cmd=cmd, args=args)


@asynccontextmanager
async def open_gitvision(cfg: GitvisionConfig) -> AsyncIterator[ClientSession]:
    """Yields an initialized MCP ClientSession for the gitVision server."""
    params = StdioServerParameters(
        command=cfg.cmd,
        args=cfg.args,
        cwd=cfg.repo_path,
        env={**os.environ},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def list_tools(session: ClientSession) -> list[dict[str, Any]]:
    """Return tool defs in the shape Anthropic SDK expects."""
    resp = await session.list_tools()
    out: list[dict[str, Any]] = []
    for tool in resp.tools:
        out.append({
            "name": tool.name,
            "description": tool.description or "",
            "input_schema": tool.inputSchema or {"type": "object", "properties": {}},
        })
    return out


async def call_tool(session: ClientSession, name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Call an MCP tool and return its structured result.

    Returns a dict with keys: text (concatenated text content), is_error (bool),
    raw (the underlying CallToolResult content list).
    """
    result = await session.call_tool(name, args)
    text_parts: list[str] = []
    for item in result.content:
        if hasattr(item, "text") and item.text:
            text_parts.append(item.text)
    return {
        "text": "\n".join(text_parts),
        "is_error": bool(getattr(result, "isError", False)),
        "raw": [item.model_dump() if hasattr(item, "model_dump") else str(item) for item in result.content],
    }
