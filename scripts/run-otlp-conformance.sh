#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
protoc_bin="${PROTOC:-protoc}"
stage="$(mktemp -d "${TMPDIR:-/tmp}/pulse-otlp-conformance.XXXXXX")"
trap 'rm -rf "$stage"' EXIT

cd "$project_root"
bash scripts/verify-otlp-schema.sh
test "$("$protoc_bin" --version)" = "libprotoc 36.2"

verify_fixture() {
  local signal="$1" fixture="$2" service="$3"
  local schema="fixtures/otlp/schema"
  local source="opentelemetry/proto/collector/$signal/v1/${signal}_service.proto"
  local message="opentelemetry.proto.collector.$signal.v1.Export${service}ServiceRequest"
  local base="fixtures/otlp/$fixture"

  "$protoc_bin" --proto_path="$schema" --encode="$message" "$source" <"$base.textproto" >"$stage/$fixture.pb"
  cmp "$base.pb" "$stage/$fixture.pb"

  "$protoc_bin" --proto_path="$schema" --decode="$message" "$source" <"$base.pb" >"$stage/$fixture.textproto"
  diff -u "$base.textproto" "$stage/$fixture.textproto"

  # A length-delimited field that declares two bytes and contains only one.
  if printf '\x0a\x02\x00' | "$protoc_bin" --proto_path="$schema" --decode="$message" "$source" >"$stage/malformed.log" 2>&1; then
    echo "protoc accepted a truncated $fixture export request" >&2
    return 1
  fi
}

verify_fixture trace traces Trace
verify_fixture metrics metrics Metrics
printf 'pulse OTLP fixtures: protoc=36.2 traces=pass metrics=pass truncated=reject\n'
