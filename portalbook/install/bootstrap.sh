#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "$BASH_SOURCE")/../.." && pwd)"
NODE="$(command -v node || true)"
if [[ -z "$NODE" ]]; then echo "Node.js missing; install through the trusted platform package manager."; false; fi
MAJOR="$("$NODE" -p 'Number(process.versions.node.split(".")[0])')"
if (( MAJOR < 18 )); then echo "Node.js 18+ required."; false; fi
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/portalbook" <<EOF
#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$ROOT"
case "\${1:-start}" in
 start) exec node "\$ROOT/portalbook/runtime/server.mjs" ;;
 audit) exec node "\$ROOT/portalbook/scripts/device-audit.mjs" ;;
 test) exec node --test "\$ROOT"/portalbook/tests/*.test.mjs ;;
 *) echo "Usage: portalbook [start|audit|test]"; false ;;
esac
EOF
chmod 700 "$HOME/.local/bin/portalbook"
node "$ROOT/portalbook/scripts/device-audit.mjs"
echo "Installed user launcher at $HOME/.local/bin/portalbook; no system packages or binaries downloaded."
