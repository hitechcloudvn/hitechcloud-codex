#!/usr/bin/env bash
# Add (or update) the HiTechCloud customer MCP server in Codex's config.toml.
# Safe to run more than once: an existing [mcp_servers.<name>] block is replaced, everything else is kept.
#
#   scripts/install.sh                                 # OAuth sign-in (then: codex mcp login hitechcloud)
#   scripts/install.sh --read-only                     # ask only for the read scopes at sign-in
#   scripts/install.sh --token-env HITECHCLOUD_TOKEN   # personal access token from an env variable
#   scripts/install.sh --dry-run                       # print the block, change nothing
#
# Config file: $CODEX_HOME/config.toml (default ~/.codex/config.toml), or --config PATH.
set -euo pipefail

NAME="hitechcloud"
URL="https://mcp.hitechcloud.vn/mcp"
TOKEN_ENV=""
READ_ONLY=0
DRY_RUN=0
CONFIG="${CODEX_HOME:-$HOME/.codex}/config.toml"

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="$2"; shift 2 ;;
    --url) URL="$2"; shift 2 ;;
    --token-env) TOKEN_ENV="$2"; shift 2 ;;
    --read-only) READ_ONLY=1; shift ;;
    --config) CONFIG="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

[[ "$NAME" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "Invalid server name: $NAME" >&2; exit 2; }
[[ "$URL" =~ ^https:// ]] || { echo "The MCP URL must use https: $URL" >&2; exit 2; }
if [ -n "$TOKEN_ENV" ] && ! [[ "$TOKEN_ENV" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
  echo "Invalid environment variable name: $TOKEN_ENV" >&2
  exit 2
fi

block="[mcp_servers.${NAME}]
url = \"${URL}\""
if [ -n "$TOKEN_ENV" ]; then
  block="${block}
bearer_token_env_var = \"${TOKEN_ENV}\""
elif [ "$READ_ONLY" = 1 ]; then
  block="${block}
scopes = [\"services:read\", \"billing:read\", \"domains:read\", \"dns:read\", \"tickets:read\", \"account:read\", \"legal:read\"]"
fi

if [ "$DRY_RUN" = 1 ]; then
  printf '# %s\n%s\n' "$CONFIG" "$block"
  exit 0
fi

mkdir -p "$(dirname "$CONFIG")"
touch "$CONFIG"
tmp="$(mktemp "${CONFIG}.XXXXXX")"
cleanup() { [ -f "$tmp" ] && unlink "$tmp"; return 0; }
trap cleanup EXIT

# Copy the file without the old [mcp_servers.NAME] table and its sub-tables, then trim trailing blank lines.
awk -v name="$NAME" '
  /^[[:space:]]*\[/ {
    header = $0
    gsub(/[[:space:]]/, "", header)
    skip = (header == "[mcp_servers." name "]" || header == "[mcp_servers.\"" name "\"]" ||
            index(header, "[mcp_servers." name ".") == 1 || index(header, "[mcp_servers.\"" name "\".") == 1)
  }
  !skip { lines[++n] = $0 }
  END {
    while (n > 0 && lines[n] ~ /^[[:space:]]*$/) n--
    for (i = 1; i <= n; i++) print lines[i]
  }
' "$CONFIG" > "$tmp"

if [ -s "$tmp" ]; then printf '\n' >> "$tmp"; fi
printf '%s\n' "$block" >> "$tmp"
chmod 600 "$tmp"
mv "$tmp" "$CONFIG"

echo "Updated ${CONFIG} ([mcp_servers.${NAME}])."
if [ -n "$TOKEN_ENV" ]; then
  echo "Codex reads the token from \$${TOKEN_ENV} at start-up; keep it out of files and shell history."
else
  echo "Next: codex mcp login ${NAME}   (add --no-browser on a machine without a browser)"
fi
