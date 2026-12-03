# OTLP schema and reference payloads

`schema/` contains the trace and metrics collector request and response
schemas and their complete import closure from OpenTelemetry Proto v1.11.1
at commit `b3f75588eb23c5fca62264edd05d382de49beb1a`. Files keep their
upstream paths and bytes. The vendored schema license is
[schema/LICENSE](schema/LICENSE). It applies to those upstream files.
[Source release](https://github.com/open-telemetry/opentelemetry-proto/releases/tag/v1.11.1)

`schema/SHA256SUMS` records the six Proto files. Run from the repository root.

```sh
bash scripts/verify-otlp-schema.sh
bash scripts/run-otlp-conformance.sh
```

The second command requires `protoc 36.2`. It encodes each text fixture, checks
the exact protobuf bytes, and decodes those bytes back to canonical text. It
also checks that a truncated export request is rejected. CI downloads the
checksum-verified [protoc release](https://github.com/protocolbuffers/protobuf/releases/tag/v36.2)
to a temporary directory.

The reference messages cover trace and span IDs with zero and high bytes,
signed integers beyond binary64's exact range, nanosecond timestamp units,
attribute arrays and bytes, cumulative sums, and packed histogram bins.
The fixtures are generated independently of Pulse's future encoder.

To regenerate a fixture intentionally after editing its text, use the
corresponding official request type and schema. For traces, run:

```sh
protoc --proto_path=fixtures/otlp/schema \
  --encode=opentelemetry.proto.collector.trace.v1.ExportTraceServiceRequest \
  opentelemetry/proto/collector/trace/v1/trace_service.proto \
  < fixtures/otlp/traces.textproto > fixtures/otlp/traces.pb
protoc --proto_path=fixtures/otlp/schema \
  --decode=opentelemetry.proto.collector.trace.v1.ExportTraceServiceRequest \
  opentelemetry/proto/collector/trace/v1/trace_service.proto \
  < fixtures/otlp/traces.pb > fixtures/otlp/traces.textproto
```

For metrics, use `opentelemetry.proto.collector.metrics.v1.ExportMetricsServiceRequest`,
`opentelemetry/proto/collector/metrics/v1/metrics_service.proto`, and
`fixtures/otlp/metrics` with the corresponding extension.
