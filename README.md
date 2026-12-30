<p align="center"><img src="docs/presentation/images/banner-en.png" alt="HiTechCloud for OpenAI Codex: A Codex plugin and marketplace for working on your HiTechCloud account"></p>

# HiTechCloud for OpenAI Codex

**English** · [Tiếng Việt](README.vi.md)

The official [Codex](https://developers.openai.com/codex) plugin and marketplace of [HiTechCloud](https://hitechcloud.vn). It connects the Codex CLI, the IDE extension and the ChatGPT desktop app to **your own** account through the customer MCP server, and adds 52 Agent Skills for services, DNS, billing, tickets, legal documents, SDKs and the customer APIs of the services you subscribe to.

**Showcase**: [features, flow, components](docs/presentation/SHOWCASE.md) · **Overview deck**: [PowerPoint](docs/presentation/hitechcloud-codex-en.pptx), [PDF](docs/presentation/hitechcloud-codex-en.pdf)

<p align="center"><img src="docs/presentation/images/features-en.png" alt="What the plugin adds to Codex: Repo marketplace; MCP server; 52 skills; AGENTS.md template; Safe installer; AI Hub examples"></p>

## How it works

<p align="center"><img src="docs/presentation/images/flow-en.png" alt="Add the marketplace → Install the plugin → Log in → Give a task"></p>

## What is in the repository

| Part | Path | What it is |
|---|---|---|
| Marketplace `hitechcloud` | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) | Repo marketplace that lists the plugin |
| Plugin `hitechcloud` | [`plugins/hitechcloud`](plugins/hitechcloud) | Portable [Agent Plugins](https://agent-plugins.org) package: `plugin.json`, `mcp.json`, `skills/`, `assets/` |
| MCP server | [`plugins/hitechcloud/mcp.json`](plugins/hitechcloud/mcp.json) | `https://mcp.hitechcloud.vn/mcp`, Streamable HTTP, OAuth 2.1 + PKCE |
| Skills | [`plugins/hitechcloud/skills`](plugins/hitechcloud/skills) | 52 skills copied unchanged from [hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills) (pinned in [`skills.lock`](skills.lock)) |
| AGENTS.md template | [`templates/AGENTS.md`](templates/AGENTS.md) | Rules to paste into your project's `AGENTS.md` |
| config.toml examples | [`examples/config.toml`](examples/config.toml) | MCP only (OAuth or token), AI Hub model MCP and model provider |
| Installer | [`scripts/install.sh`](scripts/install.sh) | Adds the MCP server to `~/.codex/config.toml` (idempotent) |

## Install the plugin (recommended)

```bash
codex plugin marketplace add hitechcloudvn/hitechcloud-codex
codex plugin add hitechcloud@hitechcloud
```

Or inside an interactive `codex` session: `/plugins` → marketplace **HiTechCloud** → **hitechcloud** →
Install. In the ChatGPT desktop app the marketplace appears as a source in the Plugins directory.
Start a new session after installing.

Then sign in to HiTechCloud:

```bash
codex mcp list                      # hitechcloud ... Not logged in
codex mcp login hitechcloud         # add --no-browser on a remote machine
```

Codex discovers the authorization server from
`https://mcp.hitechcloud.vn/.well-known/oauth-protected-resource`, identifies itself with its Client ID
Metadata Document and opens the HiTechCloud consent page. Sign in with HiTechCloud ID (2FA if enabled),
then choose the scopes and lifetime of the connection. With `--no-browser`, open the printed URL on any
device, finish signing in and paste the final `http://127.0.0.1:.../callback?...` address back into the
terminal.

Update later with `codex plugin marketplace upgrade hitechcloud`. Remove with
`codex plugin remove hitechcloud@hitechcloud`.

### Enable it for one repository only

Commit a `.codex/config.toml` in that repository (Codex reads it for trusted projects):

```toml
[plugins."hitechcloud@hitechcloud"]
enabled = true
```

Tune tool approval for the plugin's server without editing the plugin:

```toml
[plugins."hitechcloud".mcp_servers.hitechcloud]
default_tools_approval_mode = "writes"
```

## MCP server only

If you do not want the skills, add just the server:

```bash
codex mcp add hitechcloud --url https://mcp.hitechcloud.vn/mcp
codex mcp login hitechcloud
```

or run the installer from a clone of this repository:

```bash
scripts/install.sh                                   # OAuth
scripts/install.sh --read-only                       # request only *:read scopes at sign-in
scripts/install.sh --token-env HITECHCLOUD_TOKEN     # personal access token, see below
```

The installer only touches the `[mcp_servers.hitechcloud]` table of `$CODEX_HOME/config.toml`
(default `~/.codex/config.toml`) and can be run again safely. `hitechcloud mcp install codex` from the
[HiTechCloud CLI](https://github.com/hitechcloudvn/hitechcloud-cli) does the same.

### Personal access token (CI, scripts, no browser)

Create a token at my.hitechcloud.vn → **API & MCP** (or AI Hub → **MCP HiTechCloud của tôi**), pick the
scopes and lifetime, and keep it in an environment variable. Never write it into `config.toml`.

```toml
[mcp_servers.hitechcloud]
url = "https://mcp.hitechcloud.vn/mcp"
bearer_token_env_var = "HITECHCLOUD_TOKEN"
```

## Use it

Ask Codex things like:

1. "List my HiTechCloud services that are due this month."
2. "Show the DNS records of example.vn and add a TXT record for domain verification." (Codex shows the
   change and waits for your yes.)
3. "Which invoices are unpaid?"
4. "Open a support ticket about slow disk I/O on VPS 12345." (drafted for your approval)

Skills appear as `hitechcloud:hitechcloud-mcp`, `hitechcloud:hitechcloud-dns`, and so on; Codex loads
them when a task matches. Paid, destructive and secret-revealing tools need `confirm: true`, and the
skills tell Codex never to set it without your explicit approval.

## AGENTS.md for your projects

Copy [`templates/AGENTS.md`](templates/AGENTS.md) (or its HiTechCloud section) into the `AGENTS.md` of
projects that deploy to HiTechCloud, so every agent follows the confirmation and untrusted-data rules
even without the plugin.

## HiTechCloud AI Hub models in Codex

The [AI Hub](https://ai-hub.hitechcloud.vn) gateway is OpenAI-compatible
(`https://ai-hub.hitechcloud.vn/gateway/v1`). See the commented `model_providers.hitechcloud` and
`mcp_servers.hitechcloud-ai` examples in [`examples/config.toml`](examples/config.toml). The AI Hub key
(`sk-...`, variable `HITECHCLOUD_AI_API_KEY`) is separate from MCP tokens.

## Security

1. The MCP server only ever acts on the customer account you connect; the customer ID comes from the
   token, never from tool arguments.
2. The plugin contains no secrets. OAuth tokens are stored by Codex (`codex mcp logout hitechcloud`
   removes them); revoke connections at my.hitechcloud.vn → **API & MCP**.
3. Report security issues to the contacts at https://hitechcloud.vn/lien-he/ rather than in public issues.

## Development

[![CI](https://github.com/hitechcloudvn/hitechcloud-codex/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/hitechcloud-codex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

```bash
python -I scripts/check_plugin.py          # Agent Plugins schemas + OpenAI listing + marketplace rules
python -I scripts/sync_skills.py --check   # skills match hitechcloud-skills@<tag in skills.lock>
python -I scripts/scan_public.py           # no internal hosts, IPs or tokens
```

To move to a newer skills release: `python -I scripts/sync_skills.py --tag vX.Y.Z`, then commit. Do not
edit the copied skills here; change them in
[hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills).

CI also installs the real Codex CLI, adds this repository as a marketplace, installs the plugin and asks
`codex app-server` which MCP servers and skills it loaded ([`scripts/codex_smoke.py`](scripts/codex_smoke.py)).

Note: Codex currently drops a locally installed plugin's MCP server when the server entry in `mcp.json`
carries `extensions["com.openai"]`, so this package relies on the server's OAuth discovery metadata.
The ChatGPT directory package, which needs those fields, lives in
[hitechcloud-chatgpt](https://github.com/hitechcloudvn/hitechcloud-chatgpt).

## Related

1. [hitechcloud-chatgpt](https://github.com/hitechcloudvn/hitechcloud-chatgpt): ChatGPT connector and plugin directory package
2. [hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills): Agent Skills and Claude Code plugin
3. [hitechcloud-cli](https://github.com/hitechcloudvn/hitechcloud-cli): `hitechcloud mcp install <client>`
4. Docs: https://developers.hitechcloud.vn/ket-noi-mcp and https://developers.hitechcloud.vn/mcp-khach-hang

## License

[MIT](LICENSE)

## Project documents

[License](LICENSE) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)
