#!/usr/bin/env bash
# GAIA Macro Studio + PortalBook local stack launcher.
# Safe to run from any directory: bash macro-studio/start-stack.sh
# Starts child services in the background and returns to the current shell.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$BASH_SOURCE")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
MACRO_LOG_DIR="$REPO_ROOT/macro-studio/logs"
PORTAL_LOG_DIR="$REPO_ROOT/portalbook/logs"
mkdir -p "$MACRO_LOG_DIR" "$PORTAL_LOG_DIR"

is_up() {
  python3 -c 'import sys,urllib.request; urllib.request.urlopen(sys.argv[1],timeout=1).read(1)' "$1" >/dev/null 2>&1
}

if ! command -v python3 >/dev/null 2>&1; then
  printf '[GAIA] Python 3 is required for Macro Studio.\n'
else
  if is_up "http://127.0.0.1:8765/api/health"; then
    printf '[GAIA] Macro Studio already responds on http://127.0.0.1:8765/\n'
  else
    nohup python3 "$REPO_ROOT/macro-studio/app.py" >"$MACRO_LOG_DIR/server.log" 2>&1 </dev/null &
    printf '%s\n' "$!" >"$MACRO_LOG_DIR/server.pid"
    printf '[GAIA] Macro Studio start requested; log: %s\n' "$MACRO_LOG_DIR/server.log"
  fi
fi

if ! command -v node >/dev/null 2>&1; then
  printf '[GAIA] Node.js is not installed; PortalBook was not started.\n'
else
  if is_up "http://127.0.0.1:9090/health"; then
    printf '[GAIA] PortalBook already responds on http://127.0.0.1:9090/\n'
  else
    nohup node "$REPO_ROOT/portalbook/runtime/server.mjs" >"$PORTAL_LOG_DIR/server.log" 2>&1 </dev/null &
    printf '%s\n' "$!" >"$PORTAL_LOG_DIR/server.pid"
    printf '[GAIA] PortalBook start requested; log: %s\n' "$PORTAL_LOG_DIR/server.log"
  fi
fi

sleep 1
printf '\n[GAIA] Workbench addresses\n'
printf '  Macro Studio   http://127.0.0.1:8765/\n'
printf '  Media Stages   http://127.0.0.1:8765/media/\n'
printf '  Golden Army    http://127.0.0.1:8765/golden-army/\n'
printf '  Cortex Lattice http://127.0.0.1:8765/lattice/\n'
printf '  Ecosystem     http://127.0.0.1:8765/ecosystem/\n'
printf '  PortalBook     http://127.0.0.1:9090/\n'
printf '\n[GAIA] Logs: macro-studio/logs/server.log and portalbook/logs/server.log\n'
printf '[GAIA] Stop services with the PID files when you are finished; this launcher does not terminate your shell.\n'
