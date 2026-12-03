# Experimental tracing core

The recording provider supports explicit parent context and a one-shot ended
span snapshot. Each provider, tracer and span has a single owner. Applications
can pass copies of span context between operations. The existing no-op API
remains available.

Use the base `Tracer.start_span` for internal spans. Use a
`RecordingTracer.start_recording_span` to choose a `SpanKind`. Both return
spans that implement `end()` and `take_snapshot()`. The latter transfers
the snapshot to the caller. No queue or network I/O is involved.

`RecordingTracerProvider` accepts an injected clock and ID source for
deterministic tests. Use `new_recording_tracer_provider` for system time and
secure random IDs. A recording child reuses its parent's trace ID, flags and
tracestate and gets a new local span ID. Root flags default to unsampled until
the sampling phase. W3C header and tracestate parsing are separate work. Pass
only application-owned or already validated context into this recording API.
The retained opaque tracestate is capped at 512 bytes.

A span uses wall time for start and end timestamps and monotonic time for
duration. Clock regressions clamp the wall end to the start and a regressed
monotonic duration to zero. `end()` is idempotent. `take_snapshot()` returns
an ended snapshot once and never returns an open span's data. Span context
remains available after ending.

Span names are bounded to 255 bytes. Use static operation names or route
templates. Attributes use the existing sensitive-key filter and deep value
copies. The budget includes a fixed metadata estimate plus configured string
and attribute bytes. Dropped writes leave the previous value unchanged.
Treat the provider's limit objects as read-only.

## Status, events and links

Status starts at `Unset`. `set_status` ignores attempts to set `Unset`,
replaces an earlier `Error` with the latest error, and treats `Ok` as final.
Only `Error` can retain an optional description. Supply a predefined, safe
description. Pulse does not derive one from exceptions or request data.
Descriptions over 255 bytes or outside the span byte budget are omitted.

`add_event` preserves recording order. It uses the current wall clock by
default. An explicit nonnegative timestamp can fall outside the interval
of the span. Event names must be 1–255 bytes.

`add_link` copies an existing context and rejects malformed IDs or tracestate
over 512 bytes. Full tracestate validation remains part of W3C propagation.
These links are added after span creation. Links supplied to head sampling
remain Phase 6 work.

Each event and link uses its own count and byte limits for attributes. Only
the first configured number of input entries are considered. Retained keys
are sorted and sensitive keys and invalid values are dropped. Snapshots
report attribute drops per event or link, and dropped events and links per
span. Existing records are kept when a later one exceeds its limit.

Span attributes, event and link records, and the error description share
the estimated span byte budget. The estimate includes fixed charges for
records and their retained string and attribute bytes. Ended and no-op
spans ignore all detail operations.

Status and event semantics follow the
[pinned OpenTelemetry trace API](https://github.com/open-telemetry/opentelemetry-specification/blob/18c5c1706e346fec3bdb5e135a6e3a78f461e586/specification/trace/api.md).

## Resource and safe exception records

Supply an optional `Resource` to `RecordingTracerProvider` or
`new_recording_tracer_provider`. For layered configuration use
`resource_from_layers`, which gives explicit configuration priority over
environment and safe defaults. An omitted Resource is empty. The provider
copies and filters Resource data at configuration time. Each snapshot owns
independent Resource and scope copies. Their retained attribute bytes count
toward the span budget. Metadata that cannot fit rejects span creation.
Use dedicated service metadata values and keep the tracer's internal state
read-only.

`record_exception(ExceptionKind.ValueError)` adds an `exception` event
with only `exception.type`. The caller classifies a caught error as
`ValueError`, `CancelledError` or generic `Exception`. The method accepts
no raw exception, message, argument or stack trace. It does not assign span
status. If the event cannot retain the type within its limits, it is dropped
and counted. This explicit method follows the event name and type key in the
[pinned exception conventions](https://github.com/open-telemetry/semantic-conventions/blob/fb30ca17193b551473b1f43c315482918ab6987c/docs/exceptions/exceptions-spans.md).

End spans in `finally` around the work they describe. Early returns, caught
errors and cancellation during both task-await and channel receive are covered
by tests. NOX 2.2.63 fixed the blocked receive wakeup. See
[`NOX-ASYNC-001`](nox-limitations.md#nox-async-001--cancelling-a-task-waiting-on-an-empty-channel-can-deadlock).
Local in-memory and console exporters are available. See the
[trace exporter contract](exporter-support.md#trace-exporter-contract) and
[`hello_traces.nox`](../examples/hello_traces.nox). Sampling, processors and
OTLP export remain open.

## Traceparent propagation

`tracing.traceparent` parses W3C Trace Context 2021 `traceparent` values
and returns a remote `SpanContext`. It requires lowercase hexadecimal
fields and nonzero IDs. Version `00` is exactly 55 bytes, and `ff` is
invalid. For newer versions Pulse reads the known prefix and ignores
extensions after a dash. The entire input is capped at 512 bytes. The
formatter outputs version `00` and only emits the sampled bit.

`extract_traceparent(headers)` looks up the header case-insensitively and
trims HTTP space or horizontal tab at the edges of the field after checking
its raw byte limit. `parse_traceparent` expects a bare value.
Future-version extension bytes are opaque within an ASCII field.
Control bytes other than horizontal tab and comma-combined fields are rejected.
`inject_traceparent(context, headers, overwrite=False)` keeps existing
headers unless explicitly asked to replace a single matching entry. It
preserves the spelling when replacing an entry. Both operations reject
ambiguous case-variant duplicates. The carrier is limited to 256 entries.
An invalid or absent header returns no parent. Injection of an invalid
context raises `TelemetryError` before mutation.

Use `tracing.propagators.extract_trace_context(headers)` and
`inject_trace_context(context, headers, overwrite=False)` to propagate
`traceparent` and `tracestate` together.

Tracestate accepts up to 512 wire bytes and 32 list members. It validates
simple keys and tenant-qualified keys, rejects duplicate keys, and preserves
member order and opaque value bytes. Empty members and surrounding HTTP
spaces or tabs are removed. Repeated physical header lines can be provided
as one comma-joined value in wire order. Case-variant dictionary entries
have ambiguous order and are discarded during extraction.

Malformed or oversized tracestate is discarded as a whole while a valid
traceparent is still usable. Tracestate without a valid parent is ignored.
Pair injection preserves both existing headers by default. Explicit
overwrite preserves header spelling, rejects ambiguous entries, and removes
stale tracestate if a new parent has no valid state. A byte-identical
traceparent leaves existing state untouched, including its original spacing.
The operation checks carrier capacity before writing. This SDK does not log
opaque state values.

See the [pinned W3C specification](https://www.w3.org/TR/2021/REC-trace-context-1-20211123/#tracestate-header).

## W3C Baggage

`tracing.baggage.parse_baggage(header)` decodes an ordered list of
`BaggageEntry` values with optional properties. The codec preserves duplicate
entries, property order, and the distinction between a bare property and an
empty property value. Malformed syntax or percent escapes reject the header.
Invalid UTF-8 in decoded values is replaced with U+FFFD.
`format_baggage(entries)` validates tokens and emits an ASCII header.
Both operations enforce 64 members and 8192 wire bytes. Keys and values share
that byte budget. Formatting fails if percent encoding would exceed it.

`tracing.propagators.extract_baggage(headers)` returns an empty list for an
absent header and `None` for malformed or ambiguous input. Combine repeated
physical header lines in wire order before constructing the dictionary.

Call `inject_baggage(entries, outgoing_headers)` for an untrusted destination.
This removes every spelling of an existing Baggage header. For a trusted
destination, pass a case-sensitive list of approved keys as the third argument.
Only the first entry for each allowed key is forwarded. Properties are removed
because they can carry additional untrusted data. The caller must also approve
the values for that destination before forwarding. If injection returns
`False`, the carrier is unchanged and should not be sent.

Baggage is handled explicitly, independently of trace-context extraction.
Pulse does not automatically copy it into metrics, span attributes, or logs.

## Explicit HTTP context

The [HTTP instrumentation example](../examples/http_instrumentation.nox)
extracts an incoming parent, starts a server span, then passes its context
to an outbound client span. It uses route templates for span names and
ends spans in `finally`. The example prepares headers locally.

The core suite holds two request spans open together, then checks each
outbound trace ID, parent span ID, sampled bit and vendor state. A separate
loopback test launches two NOX executables. It verifies that a Baggage
allowlist applies to the receiving service and that the default outbound
policy keeps Baggage out of an unrelated carrier and metric labels.

Pulse uses explicit context handoff. A task-local current-span API is
deferred while its inheritance, restoration and cancellation semantics
remain outside this phase's coverage.

## Head sampling

Pass a `Sampler` as the first argument to `new_sampling_tracer_provider`,
or as the final argument to `RecordingTracerProvider` when supplying a clock
and ID source. `start_span` applies the sampler.
`RecordingTracer.start_span_with_kind` applies it when instrumentation
supplies an explicit span kind. Existing providers without a sampler and
explicit `start_recording_span` calls retain their original behavior.

| Sampling decision | Records data | Outgoing sampled flag | Export |
|---|---|---|---|
| `Drop` | No | Clear | No snapshot is produced |
| `RecordOnly` | Yes | Clear | Snapshot available for local inspection |
| `RecordAndSample` | Yes | Set | Snapshot eligible for export |

Dropped spans carry a valid local context with a new span ID and retain the
incoming trace ID and vendor state. Root spans generate a trace ID. Sampling
decisions leave caller-owned context intact. The ended-span export helper
consumes a record-only snapshot and returns success without invoking an
exporter. The built-in memory and console exporters also skip such snapshots
when passed directly.

`AlwaysOn` and `AlwaysOff` select the endpoints. `ParentBased` delegates
root spans to its required root sampler and respects local and remote parent
flags by default. Each of the four parent cases accepts an override.

`TraceIdRatioBased` validates a finite probability from 0 to 1. Pulse
interprets the first 13 hex digits of SHA-256 over the lowercase ASCII trace
ID as a 52-bit bucket and compares it with `floor(ratio * 2^52)`. Increasing
the probability preserves earlier selections. The ratio sampler ignores the
parent flag. Use it as the root delegate of `ParentBased` to preserve upstream
decisions. This is Pulse's deterministic mapping for OpenTelemetry's legacy
ratio sampler. Other SDKs may use different mappings. [Pinned OpenTelemetry trace SDK specification](https://github.com/open-telemetry/opentelemetry-specification/blob/18c5c1706e346fec3bdb5e135a6e3a78f461e586/specification/trace/sdk.md#traceidratiobased)

## Simple span processor

`SimpleSpanProcessor(exporter, clock, timeout_ms)` is a caller-owned,
synchronous processor. After ending a span, take its snapshot and pass it to
`on_end(snapshot)` if present. Record-only snapshots skip the exporter.
The processor rejects reentrant submissions and accepts a positive timeout.

A `TimedSpanExporter` must bound its own blocking operations using the
supplied timeout. The in-memory span exporter implements this contract
with bounded local work. The processor measures elapsed monotonic time
and reports a late result as a timeout. A late completion may already
have reached the exporter. The processor cannot interrupt a custom
exporter that ignores its budget.

Failure results preserve the error kind and use fixed diagnostic text.
Caller cancellation propagates. Flush has no queued work, and shutdown
closes processor admission. The caller retains responsibility for the
exporter's own flush and shutdown. Keep the processor on one owner.

## Bounded span queue

`BatchSpanQueue` copies eligible snapshots into an owner-local FIFO using
the runtime queue record and byte limits. Full queues drop the newest
snapshot and increment `dropped_full`. Invalid snapshots increment
`dropped_invalid`. Record-only snapshots skip admission.

`take_batch` transfers a batch of up to `max_batch_records` snapshots to
the consumer. The queue keeps charging the batch's records and estimated
owned bytes until `complete_batch(batch)`. One batch can be active.
Completion checks the originating queue and lease number, then clears
the batch's snapshot list. Use the snapshots until completion and release
any aliases at that boundary. Queue and batch bookkeeping fields belong
to the queue owner.

Queue admission performs bounded local work.

## Caller-driven batch processor

`BatchSpanProcessor(exporter, clock, limits)` accepts ended snapshots
through `on_end`. Admission copies into the queue without invoking the
exporter. The owner calls `poll()` to submit up to one batch when the
configured record threshold is met or when the oldest queued record has
waited for `scheduled_delay_ms`. A newer record does not reset the timer.
`None` means no batch was attempted.

The `TimedSpanBatchExporter` receives the configured timeout in milliseconds
and owns its blocking I/O deadlines. The processor measures elapsed
monotonic time and classifies late completion as a timeout. Success,
failure, partial rejection and cancellation all release the active lease.
The exporter may already have sent a batch when its result arrives late.
Failure and partial results use fixed diagnostic text. An exporter must
release any references to the supplied snapshots before returning.

The owner supplies the poll cadence on both QBE and LLVM.

`force_flush()` captures the number of records waiting at entry and skips
the scheduled delay for that FIFO prefix. An exporter callback can admit
new spans within the queue budget. Those spans remain for a later poll or
flush. Each export receives the smaller of the normal exporter timeout
and the remaining whole milliseconds of the flush budget. If the budget
expires before the exporter is called, the leased records return to the
front of the queue with their original timestamps and byte charge.

`shutdown()` closes admission before draining with the configured shutdown
timeout. Unattempted records are discarded and counted in
`dropped_shutdown` after timeout or cancellation. Cleanup releases the
active lease before releasing the remaining queue. Calls after closure
report `Closed` for admission, `Shutdown` for flush and `AlreadyShutdown`
for repeated shutdown. A reentrant lifecycle call during an ordinary export
returns `Timeout` and leaves that export in progress.

The lifecycle methods report `Failed` if a batch failed or was partially
rejected and the overall deadline did not expire. A failed or timed-out
export attempt releases the batch. If an exporter already sent it, the
processor's timeout cannot retract it. The exporter remains responsible for
its I/O timeout and lifecycle.

### Worker-driven batch export

`start_worker_batch_span_processor(exporter, limits)` opts into a hosted
NOX task. It uses the same bounded FIFO and timed batch exporter. The worker
checks the queue periodically. `on_end` attempts the queue lock once and
returns `Busy` on contention. Export happens after releasing that lock.
The active batch stays charged to the queue until its lease is released.

`force_flush()` captures the active batch and queued FIFO prefix under
the queue lock. The worker bypasses the scheduled delay for that prefix
and caps new attempts by the remaining flush budget. Later arrivals
keep their normal scheduling. One flush owns the barrier at a time.
An overlapping flush returns `Timeout`. A failed attempt within the
prefix yields `Failed`. A timeout leaves unattempted records queued and
allows an already active export to finish.

Call `await (spawn processor.shutdown())` to close admission and wait for
the worker. Concurrent shutdown calls return `Timeout` while another
caller owns the join. A wait timeout leaves the worker and its resources
alive. A later shutdown call can finish joining it. The original shutdown
deadline limits all further export attempts.

After the worker and all calling tasks have finished, call
`release_after_join()` to release the private atomics. The method rejects
release before the worker finishes. The caller owns the exporter and its
cleanup. The worker path uses a hosted scheduler with multiple workers.
The caller-driven processor provides explicit polling for single-owner
applications.

### Batch retry and diagnostics

Both batch processors can retry exporter results classified as `Timeout`
or `Unavailable`. Each retry holds the original batch lease and reuses its
record and byte charge. Permanent failures, partial acceptance and a
known successful transmission completed after its timeout stop the loop.
An exporter-reported timeout can represent an unknown delivery outcome,
so retry may produce duplicate spans with the same IDs.

The retry limit counts attempts after the first call. The total elapsed
budget, including backoff, is capped by `retry_elapsed_ms` and any
applicable flush or shutdown deadline. Backoff starts at 100 ms, doubles
to a base cap of 2,000 ms and uses bounded jitter of ±20%. The worker checks
for shutdown during backoff before starting another attempt. A flush
published after dispatch waits within its own budget while the active
export sequence keeps the budget assigned at dispatch. The exporter
still owns the actual I/O timeout. HTTP status and `Retry-After` mapping
belong to the transport.

Read `diagnostics()` on the caller-driven processor or
`diagnostics_after_join()` on a joined worker. The snapshot includes retry
attempts, failed batches, rejected spans from partial replies and queue
drops by cause. Reading diagnostics starts no export.

See the [pinned W3C Baggage Candidate Recommendation Snapshot](https://www.w3.org/TR/2024/CR-baggage-20240530/).
