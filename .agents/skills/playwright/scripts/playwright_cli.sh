#!/usr/bin/env bash
set -euo pipefail


has_session_flag="false"
for arg in "$@"; do
  case "$arg" in
    --session|--session=*)
      has_session_flag="true"
      break
      ;;
  esac
done

export PATH="$HOME/.local/bin:$PATH"
cmd=("$(dirname "$0")/../../../../scripts/mcp/node_modules/.bin/playwright-cli")
if [[ "${has_session_flag}" != "true" && -n "${PLAYWRIGHT_CLI_SESSION:-}" ]]; then
  cmd+=(--session "${PLAYWRIGHT_CLI_SESSION}")
fi
cmd+=("$@")

exec "${cmd[@]}"
