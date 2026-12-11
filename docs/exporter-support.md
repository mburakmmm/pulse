# Exporter support

Pulse separates an internal diagnostic exporter from a standards-interoperable
exporter. A compiling serializer is not automatically OTLP or Prometheus support.

| Exporter | Signals | Status | Bounds and lifecycle |
|---|---|---|---|
| In-memory | Metrics | Experimental, QBE + LLVM tested | Fixed collection capacity; defensive ingress/egress copies; idempotent shutdown |
| Console | Metrics | Experimental, QBE + LLVM tested | Structured sanitized JSON; fixed output-byte limit; synchronous |
| In-memory | Traces | Experimental local snapshots | Span-count and estimated-byte limits, defensive copies, drop-newest admission |
| Console | Traces | Experimental diagnostic summaries | JSON line byte limit, explicit field allowlist, same-instance reentrancy guard |
| Prometheus text renderer | Metrics | Experimental Phase 3 slice, QBE + LLVM tested | Pure cumulative snapshot render; pinned unit suffix translation without value scaling; explicit bounded Resource allowlist/`target_info`; output-byte bound; no listener |
| Prometheus HTTP scrape | Metrics | Experimental pure handler adapter | Real QBE/LLVM loopback response and promtool pass. Applications own bind and lifecycle. |
| OTLP/HTTP | Metrics + traces | Experimental synchronous exporters | Bounded requests and response streams, loopback protobuf POST verified with Collector 0.166.0 |
| OTLP/gRPC | Metrics + traces | Optional | Unsupported until real Collector conformance |
| File | Metrics + traces | Optional | Not implemented |

The console formats are Pulse diagnostic records. The Phase 7 trace and
metrics encoders produce bounded OTLP protobuf request bodies.
The Phase 8 client can POST these bodies over HTTP. The in-memory
and console exporters and the Prometheus renderer start no worker, listener or network
connection. They remain single-owner until the relevant concurrency lifecycle is
implemented and tested. The Prometheus renderer targets text format `0.0.4`; its
current bounds and explicit limitations are documented in `docs/prometheus.md`.
The HTTP adapter returns a response but never starts or configures a process-global
listener. Applications own bind exposure and server lifecycle.

The typed OTLP request encoder supports protobuf traces, cumulative and
delta sums and histograms, including observable sums and integer Gauge points. Its
constructor rejects logs, JSON and invalid byte
limits. It exposes the validated `application/x-protobuf` media type.

The HTTP client defaults to identity encoding. Use
`compression=OtlpCompression.Gzip` to send gzip with
`Content-Encoding: gzip` and the protobuf media type. The configured
payload limit applies to both the original protobuf bytes and the
compressed request body. Gzip mode permits a limit up to 4 MiB because
NOX compresses whole buffers. A body that exceeds either limit fails
before HTTP I/O. Compression consumes part of the request deadline.

OTLP encodes `AttributeValue.Bytes` as `AnyValue.bytes_value`.
Diagnostic metric JSON emits `null` for binary attributes. Prometheus
rejects binary point labels or selected binary Resource labels with a
bounded render error.

The OTLP/HTTP client uses a configured endpoint. A signal-specific URL
overrides the base URL, which otherwise gets the signal path appended.
HTTPS uses NOX certificate verification. Plain HTTP requires explicit
opt-in, and a redirect is a permanent export failure. For externally
selected destinations, the optional `endpoint_allowlist` compares the
complete selected URL against trusted entries that use canonical IP
literals. For a trusted hostname, `NoxOtlpHttpTransport(connect_ip="192.0.2.1")`
can dial a configured canonical IP while retaining the endpoint's authority and
normal HTTPS verification. Use one transport configuration per destination.
Applications own their DNS and egress policy. See the
[endpoint trust policy](security.md#otlp-endpoint-and-dns-policy).

The client uses the smaller of the configured timeout and caller budget.
The NOX stream reserves half this budget per operation. Pulse checks the
monotonic clock before every read and stops starting reads when the time
left cannot cover a full stream operation. This can end an attempt
before the caller's budget expires. The transport requires at least 2 ms.

The built-in transport reads responses in chunks up to 8 KiB. Its
configurable limit on decoded response bodies defaults to 64 KiB. At
the limit it reads one extra byte to distinguish EOF from overflow.
Rejected status and media type responses are classified from the headers.
HTTP 429, 502, 503 and 504 are retryable. `Retry-After` accepts delay
seconds and HTTP dates, including the RFC 850 and asctime forms. The
batch processor waits for the greater of the receiver delay and local
backoff, within the retry, flush and shutdown budgets. Oversized or
repeated hints suppress retries within those budgets. Malformed
values use local backoff. Partial success reports the rejected count
and omits server text.

`OtlpHttpClient` accepts explicit custom headers for HTTPS endpoints.
It snapshots up to 16 fields and 8 KiB of combined name/value bytes.
Header names are matched case-insensitively. Pulse owns the framing,
routing and protobuf negotiation headers. The injected HTTP transport
receives credentials for the configured endpoint. Failure results
contain fixed diagnostics.

`OtlpHttpSpanExporter` supports simple and batch span processors.
`OtlpHttpMetricExporter` supports cumulative and delta metric readers. Each
exporter is synchronous and caller-owned. The span exporter bounds
batch records, the metric exporter bounds data points, and both enforce
the encoded payload cap and charge encoding time against the attempt
budget. Empty exports skip the HTTP request. Flush and shutdown report
busy state during an active call. Retry scheduling belongs to the
caller or span processor. Direct exporters return a typed
`ExportResult.RetryAfter(delay_ms)` for a receiver hint. Callers can
read the delay with `core.errors.export_retry_after_ms` and apply
their own wait and attempt limits.

The [Collector example](../examples/otlp_collector.nox) exports one
operation with a parent and child span, a counter, an active-operation
sum, a latency histogram, an elapsed-time gauge and two observable sums.
Set `PULSE_OTLP_ENDPOINT` to the Collector's
base HTTP endpoint. The example opts into plain HTTP for the IPv4 loopback
address and uses HTTPS for other destinations. Set
`PULSE_OTLP_COMPRESSION=gzip` to enable compression for both signals. Set
`PULSE_OTLP_METRIC_TEMPORALITY=delta` to send a delta metric interval.

Use the pinned, checksum-verified `otelcol` 0.166.0 binary to run the
isolated loopback test. The harness runs both identity and gzip modes
on each NOX backend, shuts down the Collector and validates its file
outputs.
It also holds the Collector endpoint unavailable for at least 60 seconds
per backend. The trace batch probe checks record and byte limits, reports
failed flush and shutdown, and delivers a new span from the existing
processor after the Collector returns.

```sh
OTELCOL=/path/to/otelcol python3 scripts/run-otlp-collector.py
```

## Trace exporter contract

`SpanExporter.export_span(snapshot)` submits an ended snapshot synchronously.
`export_ended_span(span, exporter)` consumes the recording span's one-shot
snapshot. A second call fails with `InvalidState`. A rejected export also
consumes that one-shot snapshot. Call `take_snapshot()` yourself when you need
to retain ownership after rejection. Submitting an already detached snapshot is
explicit and does not deduplicate it.

`InMemorySpanExporter(max_spans, max_bytes=1048576)` rejects the newest record
when count or estimated bytes would exceed capacity. Configured bytes must be
within 1–67,108,864. Admission accounts for strings, attribute values, contexts
and fixed record charges. This estimate does not measure process heap use.
Drop counts cover capacity refusals. Ingress and readback both copy nested
data. Ingress filters sensitive attribute keys even on caller-edited snapshots.
Keep retained data and internal fields private to the owner. Readback remains
available after shutdown.

`ConsoleSpanExporter(max_output_bytes)` emits one JSON line per accepted
snapshot. The limit applies to JSON bytes before the line terminator. Only
validated trace, span and parent IDs, kind, status, timestamps, duration and
event/link counts are emitted. Names, tracestate, Resource, attributes and
error descriptions are omitted. The default sink writes synchronously to
stdout. An injected `TraceLineSink` is caller-owned and must return promptly.
The same exporter rejects reentrant writes. Sink exceptions return a generic
failure without the underlying message.

Both trace exporters have single-owner semantics and idempotent shutdown.
Flush is immediate on idle exporters. The console reports `Timeout` for
reentrant lifecycle requests during an active sink call. No background export,
batching, retries or network delivery are started by these exporters.
