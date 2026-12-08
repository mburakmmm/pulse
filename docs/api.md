# Pulse API status

Pulse is pre-1.0. The metrics path includes cumulative recording, opt-in
concurrent collection and experimental Prometheus text exposition.
Phase 4 adds single-owner recording spans and local snapshots.

## Stable direction

Instrumentation depends on root modules under `api/`; runtime implementation will
live outside that layer. The current compiling surface contains:

- `api.context`: `TraceFlags`, validated `SpanContext`, explicit immutable-style
  `TelemetryContext` replacement via `with_span`, and `empty_context`;
- `api.metrics`: `Counter`, `UpDownCounter`, `Histogram`, `Meter`,
  `MeterProvider` contracts and no-op variants;
- `api.tracing`: `Span`, `SpanKind`, `SpanStatus`, `ExceptionKind`, `SpanEvent`,
  `SpanLink`, `SpanSnapshot`, `Tracer`, `TracerProvider` and no-op
  variants.

NOX 2.1.64 cannot use a structural protocol as a value type when one protocol
method returns another protocol. The API therefore uses ordinary base classes for
these nested factory contracts. Implementations subclass them; callers type against
the base classes. This is a public-language constraint, not private runtime ABI.

Initialization is explicit. Importing these modules starts no worker, listener or
network request. The no-op providers retain no telemetry, create no identifiers and
preserve an explicitly supplied valid parent `SpanContext` for propagation.

## Current example

```nox
from api.context import TelemetryContext, empty_context
from api.tracing import NoopTracerProvider, Span, Tracer

tracer: Tracer = NoopTracerProvider().get_tracer("example", None, None)
context: TelemetryContext = empty_context()
span: Span = tracer.start_span("disabled-operation", context)
span.end()
```

For recording spans, see [tracing core](tracing.md) and
[`hello_traces.nox`](../examples/hello_traces.nox).
Recording providers accept explicit Resource metadata. `Span.record_exception`
records a caller-selected safe type and omits raw exception data.

The Phase 2 recording slice rejects negative Counter additions, detects signed
64-bit overflow/underflow, supports signed UpDownCounter changes and implements
finite explicit-boundary Histogram state. `metrics.provider.SingleOwnerMeterProvider`
connects these implementations to the public base contracts without changing the
safe no-op providers. It is explicitly not concurrency-safe.

Pass `views=[MetricView(...)]` to `SingleOwnerMeterProvider` or
`ConcurrentMeterProvider` to configure metric streams before registration.
Import `MetricView` from `metrics.views`. For example,
`MetricView("http.requests", "checkout", attribute_keys=["http.route"])`
keeps only the route on that instrument in scopes named `checkout`.
Instrument names are case-insensitive like instrument registration.
`"*"` matches every name. The optional scope name matches exactly across
versions and schema URLs. Unmatched instruments use their default aggregation.

- `attribute_keys=None` preserves the normal attribute policy. An empty
  list discards all user attributes. Filtering precedes validation and series
  selection. Intentional omissions do not increase the dropped-attribute
  diagnostic. Retained values remain subject to the normal privacy and size
  checks. The SDK adds its reserved overflow marker separately.
- `histogram_boundaries` limits the view to histograms and selects their
  explicit bucket boundaries. An empty list creates only the final infinite
  bucket. `drop=True` creates no stream and consumes no series budget.
- The provider snapshots up to 32 views, with up to 128 allowlisted keys
  per view. It rejects overlapping name and scope selectors at construction.
  Each instrument produces at most one stream with its registered name.
  Identical registrations share storage. Existing conflicting metadata
  registrations retain their separate storage and diagnostic counter.
  Prometheus rejects duplicate normalized family names across the scrape.
  OTLP rejects conflicting names within an instrumentation scope.

### Metric SDK diagnostics

Call `diagnostics_snapshot()` on either recording meter provider for
a detached `runtime.diagnostics.MetricDiagnostics` value. Its
provider-local counters report discarded attributes, measurements routed
to overflow and newly registered conflicting descriptors. The counters
saturate at the signed 64-bit maximum. Reads take the provider's usual
collection gate, run in constant time and leave the counters cumulative.
Read a concurrent provider's diagnostics before closing it.

Diagnostic snapshots contain counts only and never submit to an exporter.
User metric readers and exporters continue to consume `MetricCollection`.
Real overflow points still carry `otel.metric.overflow=true`. The provider
discards that key when it comes from a caller. Attributes intentionally
excluded by a view stay outside the drop count. The diagnostic console
format continues to include its per-instrument drop and overflow metadata.

### Cumulative readers

`metrics.reader.CumulativeMetricReader` takes an injected `Clock`. Each reader
keeps its own nondecreasing collection timestamp. The recording provider
supplies the cumulative start timestamp to every reader. Set the optional
`start_time_ns` constructor argument when pairing a provider with a
deterministic clock. Use a separate reader instance for each simultaneous
collection pipeline.

Successful snapshots advance the reader timestamp. Export success or failure
leaves the underlying aggregation cumulative. `metrics.model` copies scope,
descriptors, attributes, histogram arrays and points into each snapshot.

### Delta readers

Construct `DeltaMetricReader(clock, provider)` from `metrics.reader` and call
`collect_and_export(exporter)` for each interval. Give each export pipeline
its own reader. A reader is single-owner and holds one provider for its
lifetime. The first interval starts at the provider epoch. Later intervals
start at the reader's last committed collection. A new provider needs a new
reader.

Success commits the checkpoint. An OTLP partial success also commits the
interval and returns the partial result, including the rejection count.
Failed attempts keep the exact interval for the next call. A successful
retry leaves observations made meanwhile for the next interval. An empty
interval completes locally. A non-empty interval requires an advancing
wall timestamp.

OTLP/HTTP supports delta export. Use a separate cumulative reader for a
Prometheus scrape. See [metric reader details](metrics.md#delta-collection).

### Metric exporters

`exporters.memory.InMemoryMetricExporter` retains at most its configured number
of collections, copies input and output snapshots, reports a typed limit failure
when full and has idempotent shutdown. `exporters.console.ConsoleMetricExporter`
emits one JsonWriter-escaped structured metrics record only when it fits the
configured byte limit. This JSON is a diagnostic console format, not OTLP JSON.
Both exporters are synchronous and single-owner; neither creates a worker,
listener or network request.

### Observable gauges

Implement `api.metrics.GaugeCallback.read(deadline_ns)` and register it
with `meter.create_observable_gauge(name, unit, description, callback)`.
A callback returns one `GaugeObservation(value, attributes)` with a signed
64-bit value, or `None` to skip that collection. Each collection polls its
own callbacks. The supplied deadline is an absolute system monotonic time.

Use gauges on `SingleOwnerMeterProvider` with local, cooperative callbacks
that return promptly. Close the returned handle to release the callback,
or call `provider.close()` to close the single-owner provider and all its
gauges. Prometheus renders a gauge family and OTLP sends a timestamped
Gauge point with the exact integer value.

### Observable counters

Implement `api.metrics.SumCallback.read(deadline_ns)` and register it
with `meter.create_observable_counter(..., callback)` or
`meter.create_observable_up_down_counter(..., callback)`. Return
`SumObservation(value, start_time_ns, attributes)` with a signed 64-bit
absolute total and the positive Unix nanosecond timestamp when that
source started accumulating. Return `None` to skip this collection.
The monotonic counter requires nonnegative, nondecreasing totals within
one source epoch. The up/down counter accepts signed totals. Supply a new
source timestamp after a reset. Closing the returned handle unregisters
its callback. Both use the same single-owner callback lifecycle and
cooperative deadline as observable gauges.

### Trace and OTLP exporters

Trace snapshots use `exporters.interface.SpanExporter`. The SDK's one-shot
path is `export_ended_span(span, exporter)`. Use
`exporters.trace_memory.InMemorySpanExporter` for bounded full snapshots
or `exporters.trace_console.ConsoleSpanExporter` for allowlisted JSON
summaries. See the [trace exporter contract](exporter-support.md#trace-exporter-contract).

`otlp.config.OtlpRequestEncoder` selects a signal, protobuf encoding and
payload byte budget at construction. Call `encode_traces(spans)` or
`encode_metrics(collection, resource)` for the configured signal. Both
methods return a binary-safe `str` body. Binary attributes use
`AttributeValue.Bytes(bytes([0, 255]))` and retain their type and raw bytes
through those encoders.

For HTTP export, construct an `otlp.http_transport.OtlpHttpClient` for
the signal and endpoint. Supply optional `headers` to its constructor
for an HTTPS collector. Use `exporters.otlp_http.OtlpHttpSpanExporter`
with a span processor or `OtlpHttpMetricExporter` with
`CumulativeMetricReader.collect_and_export`. Both take an explicit
clock and record limit. The metric exporter also takes a Resource.
For externally selected endpoints, construct the client with
`endpoint_allowlist` containing the approved complete IP-literal URLs.
Set `compression=OtlpCompression.Gzip` to compress the HTTP request.
Identity encoding remains the default.

`exporters.prometheus.render_metrics` maps an immutable cumulative collection to
bounded Prometheus text exposition `0.0.4`. It covers Counter, UpDownCounter and
explicit Histogram output, and its golden fixture passes Prometheus `promtool`
3.16.0. `render_metrics_with_resource` may additionally emit one `target_info`
family, but only for an explicit, bounded Resource attribute allowlist; the base
renderer never promotes Resource attributes. Pinned OpenTelemetry UCUM units are
translated into name suffixes without rescaling measurements; unit suffixes
precede `_total`. An HTTP scrape listener remains application-owned.
`scrape_response` and `scrape_response_with_resource` are
pure `HttpRequest` → `HttpResponse` adapters with method/path/body validation and
generic error containment. They do not bind a port; listener exposure remains an
explicit application decision. NOX 2.2.38 supports
`nox.http.configure(bind_address="127.0.0.1")` for loopback.

`metrics.provider.ConcurrentMeterProvider(attribute_limits, metric_limits,
record_limits, lock_wait_ms=1000, max_scopes=256)` is the opt-in shared provider.
It implements the same recording contract and works with
`CumulativeMetricReader.collect(provider)`. Keep each reader, clock and exporter
owned by one caller. See [metrics ownership](metrics.md#concurrency-status).

`metrics.concurrency.AtomicCounterCell` is an internal concurrency proof for one
attribute-free counter series. Ten real workers recording 1,000 increments each
produce exactly 10,000 on QBE and LLVM. It uses public `nox.atomic`, rejects
negative values and overflow, and may be freed only after every worker joins.
This evidence does not make `SingleOwnerMeterProvider` thread-safe.

`sdk.config.PulseConfig` validates a non-empty service name and finite attribute,
event, link, span, histogram-boundary, metric-cardinality, aggregation-memory,
queue, batch, payload, timeout and retry limits. The only provider implementation
with full SDK lifecycle is `DisabledPulseProvider`; it rejects `enabled=True`
instead of pretending exporters or workers exist. Its flush is immediate and its
shutdown is idempotent. The separate metrics-only `SingleOwnerMeterProvider` is
collected explicitly by a reader and remains intentionally experimental; it has
no concurrent mutation or provider-owned exporter lifecycle.

## Compatibility policy

Everything is unstable before `v1.0.0`. Breaking changes still require a changelog
entry and tests. Exporter/network behavior is never triggered by module import.
