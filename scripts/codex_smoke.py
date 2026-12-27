#!/usr/bin/env python3
"""Ask a real Codex CLI what it loaded from the installed `hitechcloud` plugin.

Starts `codex app-server` (JSON-RPC over stdio), calls `plugin/read` for the plugin in this repository's
marketplace and checks that Codex sees the MCP server and every vendored skill. Run it after
`codex plugin marketplace add <repo>` and `codex plugin add hitechcloud@hitechcloud`, with the same HOME.

Usage: python -I scripts/codex_smoke.py [path/to/codex]
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
PLUGIN = "hitechcloud"


def main() -> int:
    codex = sys.argv[1] if len(sys.argv) > 1 else shutil.which("codex")
    if not codex:
        print("codex not found", file=sys.stderr)
        return 2
    proc = subprocess.Popen(
        [codex, "app-server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if proc.stdin is None or proc.stdout is None:
        raise SystemExit("could not open pipes to codex app-server")

    def send(message: dict) -> None:
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    def wait_for(request_id: int, timeout: float = 90) -> dict:
        deadline = time.time() + timeout
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                break
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("id") == request_id:
                return message
        raise SystemExit(f"no answer to request {request_id}")

    try:
        hello = {"clientInfo": {"name": "ci", "version": "0"}}
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": hello})
        wait_for(1)
        send({"jsonrpc": "2.0", "method": "initialized"})
        send(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "plugin/read",
                "params": {"pluginName": PLUGIN, "marketplacePath": str(MARKETPLACE)},
            }
        )
        answer = wait_for(2)
    finally:
        proc.kill()

    if "error" in answer:
        print(f"plugin/read failed: {answer['error']}", file=sys.stderr)
        return 1
    plugin = answer["result"]["plugin"]
    summary = plugin["summary"]
    skills = sorted(s["name"] for s in plugin.get("skills", []))
    servers = plugin.get("mcpServers", [])
    expected = sorted(f"{PLUGIN}:{p.name}" for p in (ROOT / "plugins" / PLUGIN / "skills").iterdir() if p.is_dir())
    state = {k: summary.get(k) for k in ("installed", "enabled", "localVersion")}
    print(f"plugin state: {state}")
    print(f"mcpServers={servers}")
    print(f"skills={skills}")
    problems = []
    if not summary.get("installed") or not summary.get("enabled"):
        problems.append("plugin is not installed and enabled")
    if PLUGIN not in [s if isinstance(s, str) else s.get("name") for s in servers]:
        problems.append("Codex did not load the hitechcloud MCP server from mcp.json")
    if skills != expected:
        problems.append(f"skills differ: expected {expected}")
    if summary.get("interface", {}).get("displayName") != "HiTechCloud":
        problems.append("interface.displayName was not read")
    for p in problems:
        print(f"ERROR: {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
