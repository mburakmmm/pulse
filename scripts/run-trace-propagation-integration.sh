#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || ("$1" != "llvm" && "$1" != "qbe") ]]; then
  echo "usage: $0 <llvm|qbe>" >&2
  exit 2
fi

backend="$1"
noxc_bin="${NOXC:-noxc}"
project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
stage="$(mktemp -d "${TMPDIR:-/tmp}/pulse-trace-propagation.XXXXXX")"
server_pid=""

cleanup() {
  if [[ -n "$server_pid" ]] && kill -0 "$server_pid" 2>/dev/null; then
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
  fi
  rm -rf "$stage"
}
trap cleanup EXIT

cd "$project_root"
"$noxc_bin" build --backend "$backend" -o "$stage/server" tests/integration/trace_propagation_server.nox
"$noxc_bin" build --backend "$backend" -o "$stage/client" tests/integration/trace_propagation_client.nox
server="$stage/server"
client="$stage/client"
if [[ -f "$server.exe" ]]; then
  server="$server.exe"
  client="$client.exe"
fi

port="$((30000 + RANDOM % 20000))"
"$server" "$port" >"$stage/server.log" 2>&1 &
server_pid="$!"
connected=false
for _ in {1..50}; do
  if "$client" "$port" >"$stage/client.log" 2>&1; then
    connected=true
    break
  fi
  if ! kill -0 "$server_pid" 2>/dev/null; then
    break
  fi
  sleep 0.1
done

if [[ "$connected" == true ]]; then
  for _ in {1..50}; do
    if ! kill -0 "$server_pid" 2>/dev/null; then
      if wait "$server_pid"; then
        server_pid=""
        printf 'pulse trace propagation: backend=%s process-hop=pass baggage-privacy=pass\n' "$backend"
        exit 0
      fi
      break
    fi
    sleep 0.1
  done
fi

echo "Trace propagation client or server failed to complete" >&2
cat "$stage/server.log" "$stage/client.log" >&2
exit 1
