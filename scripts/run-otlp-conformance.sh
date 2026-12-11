#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
protoc_bin="${PROTOC:-protoc}"
nox_bin="${NOXC:-noxc}"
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

schema="fixtures/otlp/schema"
trace_source="opentelemetry/proto/collector/trace/v1/trace_service.proto"
trace_request="opentelemetry.proto.collector.trace.v1.ExportTraceServiceRequest"
trace_expected="fixtures/otlp/pulse-traces.textproto"
"$protoc_bin" --proto_path="$schema" --encode="$trace_request" "$trace_source" <"$trace_expected" >"$stage/expected-traces.pb"

for backend in llvm qbe; do
  "$nox_bin" build --backend "$backend" -o "$stage/trace-$backend" tests/conformance/otlp_trace_test.nox
  PULSE_OTLP_OUTPUT="$stage/$backend-traces.pb" "$stage/trace-$backend"
  "$protoc_bin" --proto_path="$schema" --decode="$trace_request" "$trace_source" <"$stage/$backend-traces.pb" >"$stage/$backend-traces.textproto"
  diff -u "$trace_expected" "$stage/$backend-traces.textproto"
  cmp "$stage/expected-traces.pb" "$stage/$backend-traces.pb"
done

printf 'pulse OTLP trace encoder: LLVM=pass QBE=pass independent-decode=pass exact-bytes=pass\n'

metrics_source="opentelemetry/proto/collector/metrics/v1/metrics_service.proto"
metrics_request="opentelemetry.proto.collector.metrics.v1.ExportMetricsServiceRequest"
for backend in llvm qbe; do
  "$nox_bin" build --backend "$backend" -o "$stage/metrics-$backend" tests/conformance/otlp_metrics_test.nox
  PULSE_OTLP_OUTPUT="$stage/$backend-metrics.pb" "$stage/metrics-$backend"
  "$protoc_bin" --proto_path="$schema" --decode="$metrics_request" "$metrics_source" <"$stage/$backend-metrics.pb" >"$stage/$backend-metrics.textproto"
  diff -u fixtures/otlp/metrics.textproto "$stage/$backend-metrics.textproto"
  cmp "$stage/metrics.pb" "$stage/$backend-metrics.pb"
  "$protoc_bin" --proto_path="$schema" --decode="$metrics_request" "$metrics_source" <"$stage/$backend-metrics.pb.edge" >"$stage/$backend-edge.textproto"
  diff -u fixtures/otlp/pulse-metrics-edge.textproto "$stage/$backend-edge.textproto"
done
cmp "$stage/llvm-metrics.pb" "$stage/qbe-metrics.pb"
cmp "$stage/llvm-metrics.pb.edge" "$stage/qbe-metrics.pb.edge"
printf 'pulse OTLP metrics encoder: LLVM=pass QBE=pass independent-decode=pass exact-fixture-bytes=pass backend-bytes=match\n'
