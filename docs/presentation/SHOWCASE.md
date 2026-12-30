<p align="center"><img src="images/banner-en.png" alt="HiTechCloud for OpenAI Codex"></p>

# HiTechCloud for OpenAI Codex: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

A Codex plugin and marketplace for working on your HiTechCloud account.

Download: [PowerPoint](hitechcloud-codex-en.pptx) · [PDF](hitechcloud-codex-en.pdf)

## What changes in a Codex session

| Before | With this project |
| --- | --- |
| Codex writes code without knowing what runs where | It can look up your services, zones and domains |
| Tokens end up in config.toml | OAuth sign-in, or a token read from an environment variable |
| Every project repeats the same safety notes | One AGENTS.md template to paste into your projects |

## What the plugin adds to Codex

<img src="images/features-en.png" alt="Repo marketplace; MCP server; 52 skills; AGENTS.md template; Safe installer; AI Hub examples">

## From install to first task

<img src="images/flow-en.png" alt="Add the marketplace → Install the plugin → Log in → Give a task">

## What is in the repository

| Part | What it does |
| --- | --- |
| .agents/plugins/marketplace.json | The marketplace that lists the plugin |
| plugins/hitechcloud | plugin.json, mcp.json, skills and assets |
| templates/AGENTS.md | Rules to paste into a project |
| examples/config.toml | MCP only, token mode and AI Hub settings |
| scripts/install.sh | Adds the MCP server to config.toml |

## Three commands

1. Add the marketplace and install the plugin
2. Run codex mcp login hitechcloud
3. Start a new session and ask about unpaid invoices

```bash
codex plugin marketplace add hitechcloudvn/hitechcloud-codex
codex plugin add hitechcloud@hitechcloud
codex mcp login hitechcloud

# MCP server only, from a clone
scripts/install.sh --read-only

# CI: token from the environment
scripts/install.sh --token-env HITECHCLOUD_TOKEN
```

## Good to know

- **Remote machines.** Use --no-browser and paste the callback address back into the terminal
- **Paid actions need your yes.** The server refuses them without confirm: true, and skills tell Codex not to set it alone
- **ChatGPT web is separate.** For chatgpt.com use the hitechcloud-chatgpt repository

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](hitechcloud-codex-en.pdf)
