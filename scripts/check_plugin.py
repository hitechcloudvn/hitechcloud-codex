#!/usr/bin/env python3
"""Validate the Codex plugin and marketplace in this repository.

1. plugins/*/plugin.json and mcp.json against the official Agent Plugins JSON Schemas
   (https://agent-plugins.org/schemas/<version>/), downloaded at run time.
2. The OpenAI extension (`extensions["com.openai"].interface`): required listing fields, limits and
   referenced files (https://developers.openai.com/plugins/deploy/submission#manifest-fields).
3. .agents/plugins/marketplace.json: required fields, ./-relative paths inside the repo, names match.
4. Skills: every skills/<name>/SKILL.md has name + description frontmatter matching the folder.

Requires `jsonschema` (pip install jsonschema).
"""

from __future__ import annotations

import json
import re
import struct
import sys
import urllib.request
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
SCHEMA_RE = re.compile(r"^https://agent-plugins\.org/schemas/(\d+\.\d+\.\d+)/(plugin|mcp)\.schema\.json$")
HTTPS_FIELDS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
errors: list[str] = []
_schemas: dict[str, dict] = {}


def fail(msg: str) -> None:
    errors.append(msg)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        fail(f"{rel(path)}: invalid JSON ({err})")
        return None


def schema(url: str) -> dict:
    if url not in _schemas:
        req = urllib.request.Request(url, headers={"User-Agent": "hitechcloud-plugin-check"})
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
            _schemas[url] = json.loads(resp.read())
    return _schemas[url]


def validate_schema(path: Path, data: dict, kind: str) -> None:
    url = data.get("$schema", "")
    m = SCHEMA_RE.match(url)
    if not m or m.group(2) != kind:
        fail(f"{rel(path)}: $schema must be an Agent Plugins {kind} schema URL, got {url!r}")
        return
    validator = jsonschema.Draft202012Validator(schema(url))
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in err.path) or "(root)"
        fail(f"{rel(path)}: {where}: {err.message}")


def png_size(path: Path) -> tuple[int, int] | None:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def check_asset(plugin_dir: Path, value: str, field: str) -> None:
    if not value.startswith("./"):
        fail(f"{field}: path must start with ./ ({value})")
        return
    path = (plugin_dir / value).resolve()
    if plugin_dir.resolve() not in path.parents or not path.is_file():
        fail(f"{field}: {value} does not exist inside the plugin")
        return
    size = png_size(path)
    if size and (size[0] != size[1] or size[0] < 48):
        fail(f"{field}: {value} must be square and at least 48x48 (is {size[0]}x{size[1]})")


def check_interface(plugin_dir: Path, iface: dict) -> None:
    limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}
    for key, limit in limits.items():
        value = iface.get(key)
        if not isinstance(value, str) or not value.strip():
            fail(f"interface.{key} is required")
        elif len(value) > limit:
            fail(f"interface.{key} is longer than {limit} characters")
    if not iface.get("category"):
        fail("interface.category is required")
    for key in HTTPS_FIELDS:
        if not str(iface.get(key, "")).startswith("https://"):
            fail(f"interface.{key} must be an https URL")
    prompts = iface.get("defaultPrompt", [])
    prompts = [prompts] if isinstance(prompts, str) else prompts
    if len(prompts) > 3 or any(len(p) > 128 for p in prompts):
        fail("interface.defaultPrompt: at most 3 prompts of at most 128 characters")
    for key in ("brandColor", "brandColorDark"):
        if key in iface and not re.fullmatch(r"#[0-9A-Fa-f]{6}", iface[key]):
            fail(f"interface.{key} must be #RRGGBB")
    for key in ("composerIcon", "logo", "composerIconDark", "logoDark"):
        if key in iface:
            check_asset(plugin_dir, iface[key], f"interface.{key}")
    for key in ("composerIcon", "logo"):
        if key not in iface:
            fail(f"interface.{key} is required for Codex packages")


def check_skills(plugin_dir: Path) -> int:
    count = 0
    for skill in sorted((plugin_dir / "skills").glob("*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        fields = dict(re.findall(r"^(name|description):\s*(.+)$", m.group(1), re.M)) if m else {}
        if fields.get("name") != skill.parent.name or not fields.get("description"):
            fail(f"{rel(skill)}: frontmatter needs name == folder name and a description")
        count += 1
    return count


def check_plugin(plugin_dir: Path, codex_local: bool) -> None:
    manifest = load(plugin_dir / "plugin.json")
    if manifest is None:
        return
    validate_schema(plugin_dir / "plugin.json", manifest, "plugin")
    for key in ("version", "description"):
        if not manifest.get(key):
            fail(f"{rel(plugin_dir)}/plugin.json: {key} is required for Codex and public submission")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        fail(f"{rel(plugin_dir)}/plugin.json: version must be semantic (x.y.z)")
    if not manifest.get("author", {}).get("name"):
        fail(f"{rel(plugin_dir)}/plugin.json: author.name is required for Codex")
    openai = manifest.get("extensions", {}).get("com.openai")
    if isinstance(openai, dict) and "interface" in openai:
        check_interface(plugin_dir, openai["interface"])
    else:
        fail(f"{rel(plugin_dir)}/plugin.json: extensions['com.openai'].interface is missing")

    mcp_path = plugin_dir / "mcp.json"
    if mcp_path.exists():
        mcp = load(mcp_path)
        if mcp is not None:
            validate_schema(mcp_path, mcp, "mcp")
            for name, server in mcp.get("mcpServers", {}).items():
                if not str(server.get("url", "")).startswith("https://"):
                    fail(f"{rel(mcp_path)}: {name}.url must be https")
                if server.get("headers"):
                    fail(f"{rel(mcp_path)}: {name} must not carry static headers (no secrets in plugins)")
                if codex_local and "extensions" in server:
                    fail(
                        f"{rel(mcp_path)}: {name}.extensions is not accepted by Codex for locally "
                        "installed plugins (the server is silently dropped); keep auth discovery to "
                        "the server's OAuth metadata"
                    )
    print(f"{rel(plugin_dir)}: {check_skills(plugin_dir)} skills")


def main() -> int:
    market = load(MARKETPLACE)
    if market is not None:
        if not market.get("name") or not market.get("interface", {}).get("displayName"):
            fail("marketplace.json: name and interface.displayName are required")
        for entry in market.get("plugins", []):
            name = entry.get("name", "?")
            for key in ("policy", "category"):
                if key not in entry:
                    fail(f"marketplace.json: plugin {name}: {key} is required")
            policy = entry.get("policy", {})
            if policy.get("installation") not in {"AVAILABLE", "INSTALLED_BY_DEFAULT", "NOT_AVAILABLE"}:
                fail(f"marketplace.json: plugin {name}: policy.installation is invalid")
            if policy.get("authentication") not in {"ON_INSTALL", "ON_USE"}:
                fail(f"marketplace.json: plugin {name}: policy.authentication is invalid")
            source = entry.get("source", {})
            path = source if isinstance(source, str) else source.get("path", "")
            if not path.startswith("./"):
                fail(f"marketplace.json: plugin {name}: source.path must start with ./")
                continue
            plugin_dir = (ROOT / path).resolve()
            if ROOT.resolve() not in plugin_dir.parents or not (plugin_dir / "plugin.json").is_file():
                fail(f"marketplace.json: plugin {name}: {path} has no plugin.json")
                continue
            manifest = load(plugin_dir / "plugin.json") or {}
            if manifest.get("name") != name:
                fail(f"marketplace.json: entry {name} does not match plugin.json name {manifest.get('name')!r}")
            check_plugin(plugin_dir, codex_local=True)

    for msg in errors:
        print(f"ERROR: {msg}", file=sys.stderr)
    if errors:
        return 1
    print("Plugin and marketplace checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
