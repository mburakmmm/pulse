# Metrics implementation status

The `v0.3.0` development line includes the opt-in concurrent recording
provider, the single-owner provider, a cumulative reader and bounded exporters.

## Canonical series identity

`metrics.series.canonical_series_key` encodes the already-sorted `AttributeSet`
with the public `nox.protobuf.Writer`. Every entry is length-delimited and carries
an explicit scalar/array type tag. Integers use signed zig-zag encoding and floats
use the writer's bit-preserving double field. This private binary identity is not
OTLP and is never exposed as an exporter payload.

The encoder rejects unsorted or duplicate keys. Caller dictionaries first pass
through the bounded, sensitive-key-dropping snapshot boundary, so dictionary
insertion order cannot change series identity. Scalar types, homogeneous array
types and embedded NUL strings cannot collide. NOX 2.1.64 treats positive and
negative floating zero as the same value, and Pulse follows that runtime equality.

## Cardinality and memory budgets

The configured per-instrument cardinality is a hard metric-point limit that includes
the overflow point. An instrument configured for `N` points reserves the synthetic
`otel.metric.overflow=true` aggregation first and can create at most `N-1` regular
series. The overflow point is omitted from snapshots until used.

Provider-wide series and estimated aggregation-byte budgets are checked before a
new regular aggregation object is allocated. If either the instrument or provider
limit is reached, the measurement is recorded exactly once in the already-reserved
overflow aggregation. Starting another instrument fails before recording if its
mandatory overflow aggregation cannot be reserved.

The current byte estimate charges the exact canonical-key and snapped-attribute
sizes plus a conservative fixed aggregation allowance. It is a safety estimate,
not a measured heap-size or performance claim; Phase 12 will calibrate representation
overhead. The exact series-count cap remains authoritative regardless of that future
calibration.

## Implemented storage

Instrument descriptors validate the pinned OpenTelemetry name grammar (ASCII letter
first; then alphanumeric, `_`, `.`, `-`, `/`; maximum 255 bytes), case-sensitive
ASCII units up to 63 bytes, and a configurable opaque description byte bound. The
default description ceiling is 4 KiB and configuration cannot reduce support below
1,023 bytes.

Instrument identity is case-insensitive for the name and also includes kind, unit
and description. Identical registrations reuse the first-seen descriptor and name
casing. The same normalized name with different identifying metadata is retained as
a functional distinct descriptor and increments a conflict diagnostic. This policy
is connected to the single-owner recording `Meter` and tested through the public
base instrument contracts.

`CounterStorage` provides cumulative integer Counter series with:

- negative-addition rejection before series allocation;
- exact signed-64-bit totals with wraparound prevention;
- pre-allocation cardinality and provider-budget routing;
- record-boundary sensitive attribute dropping;
- deterministic, defensive cumulative snapshots;
- saturated dropped-attribute diagnostics;
- overflow measurement diagnostics without retaining rejected keys.

UpDownCounter and explicit-boundary Histogram use the same bounded series and
overflow routing as Counter. Histogram series defensively copy their boundaries and
charge boundary/bucket state to the estimated aggregation-byte budget.

`SingleOwnerMeterProvider` owns one provider-wide `MetricBudget`, returns stable
meters for identical instrumentation scopes and keeps distinct scopes isolated.
Identical instruments share storage; conflicting identifying metadata remains
functional in separate storage. If mandatory overflow storage cannot fit, instrument
creation fails before the registry is mutated. An empty scope name returns a working
no-op meter through the base API.

The provider intentionally has no global singleton, worker, reader, exporter,
or implicit export loop. It is not safe for concurrent use and MUST remain confined
to one owner until a general concurrent provider is implemented and tested.

## Cumulative collection

Both recording providers capture the cumulative start timestamp at creation.
Tests and applications using an injected clock can pass `start_time_ns` with a
nonnegative wall timestamp from that clock before recording begins. Pulse uses
one provider epoch for all its cumulative instruments. First-measurement
timestamps per series are deferred.

`CumulativeMetricReader` samples its clock once per collection and uses the
later of that observation, its last successful snapshot timestamp and
the provider epoch. All metrics in the snapshot share the resulting start and
collection timestamps. Each reader tracks its own last snapshot and shares
the provider's cumulative totals. Export outcomes leave those totals intact.
A replacement provider starts an empty aggregation with its own epoch, so its
first counter value reflects observations since restart.

The collection model snapshots instrumentation scope, descriptor metadata,
attributes, points, histogram boundaries and bucket counts. The bounded in-memory
exporter copies again on ingress and egress, has a finite collection capacity and
returns a typed limit failure instead of growing indefinitely. Its flush is
immediate and shutdown is idempotent.

## Delta collection

Each `DeltaMetricReader` retains one committed snapshot and at most one
pending interval with its ending snapshot. These snapshots are sized by the
bound provider's instrument and series limits and use memory in addition to
its live aggregation budget. Use one reader per export destination and keep
the number of readers bounded in the application.
After a failure, the next call offers the same pending interval. Pulse
returns the exporter's result and leaves retry scheduling to the caller.
A transport failure can leave delivery ambiguous, so retries may deliver
the interval more than once. OTLP partial success is terminal and reports
rejected points without replaying the accepted points.

Delta counters and histogram buckets use exact integer differences.
Up/down intervals retain signed values and reject arithmetic overflow.
Unchanged cumulative points are omitted. Histogram sums are differences
of binary64 cumulative sums, subject to floating-point rounding. After a
negative observation in a series, its delta sums are absent. Delta
histogram extrema are absent because cumulative extrema cannot recover the
interval range. The first interval starts at the provider epoch. New
series included later use the reader's interval start.

## Metric exporters

The console exporter renders deterministic structured JSON with `JsonWriter`,
preserving signed 64-bit integers and escaping caller text. Sensitive attributes
cannot reappear because they are removed before aggregation. Output is rejected
before printing when it exceeds the configured byte limit. The format is for safe
diagnostics and is not described as OTLP JSON.

The first Phase 3 slice adds a pure bounded Prometheus text `0.0.4` renderer over
the same immutable cumulative collection. It produces counter/gauge/histogram
families and cumulative histogram buckets without performing I/O. External parser
acceptance is independently verified. Resource promotion remains default-off; an
explicit maximum-32-key allowlist can produce one deterministic `target_info`
family and rejects sensitive keys. Pinned OpenTelemetry unit words, annotations,
rates and suffix ordering are translated into family names without changing
recorded values. The application owns the listener and chooses its bind address.
See `docs/prometheus.md`.

## Observable instrument lifecycle

An integer observable gauge has one callback and at most one point per
collection. Each cumulative or delta collection polls independently and
copies the observation after applying attribute view filters and redaction.
There is no cached point for an empty, late or failed callback. Delta
readers replay a pending point as part of an existing failed export.

Registrations use the provider's existing series and byte budgets.
Closing a handle releases its callback and keeps the descriptor's
reservation until provider close. The same descriptor can be registered
again after closing its previous handle. Views with drop aggregation and
no-op meters leave the callback idle. The concurrent provider rejects
observable gauge registration.

Gauge polling runs synchronously on the collecting caller, outside the
collection gate. The round has a cooperative 50 ms monotonic budget.
Callbacks receive the deadline, and Pulse discards late results and skips
remaining callbacks when the deadline is exhausted. A callback that
blocks can still delay its caller until it returns, so the supported
contract requires trusted, nonblocking callbacks. Recursive collection and
provider close during callback execution fail immediately. Cancellation
propagates and releases the collection guard. Other callback errors and
missed deadlines increment the appropriate `gauge_callback_failures`
or `sum_callback_failures` diagnostic.

Observable counters and up/down counters each yield one absolute
tally for a source and attribute set. Cumulative readers preserve the
source's timestamp. Delta readers difference compatible samples within
the same source epoch. A reset inside the next interval starts a new
delta at the source's new timestamp. An observation with an older epoch
and unavailable baseline establishes the next checkpoint. This covers
sources that predate the reader and resets discovered late. A decrease
within one monotonic source epoch or a backwards source timestamp
fails delta preparation and preserves its previous checkpoint. The
Prometheus renderer uses cumulative totals. OTLP/HTTP supports both
temporalities.

## Concurrency status

`ConcurrentMeterProvider` uses one atomic gate across meter registration,
instrument registration, recording and defensive collection snapshots. Each
operation enters once and leaves in `finally`. Individual measurements are
atomic with respect to a snapshot. Multiple measurements across instruments
remain separate operations. Rendering and exporting run after leaving the gate.

The lock acquisition budget defaults to 1,000 ms and accepts 1–60,000 ms.
Contention past that budget raises `TelemetryError` before mutation. The gate
does not promise fairness or a hard real-time deadline. Scope count defaults to
256 and accepts 1–4,096. Each scope identity field is limited to 1,024 bytes.
Existing metric and attribute budgets apply under the same gate.

Share the provider, meters and instruments through their methods. Treat their
internal mutable state and input limits as read-only. Callers own reader, clock,
exporter and snapshot objects. Give each simultaneous scraper its own reader
or call `cumulative_snapshot` with an application-provided collection time
to reuse the provider epoch. The lower-level `collection_snapshot(start, time)`
accepts both timestamps from the caller.

Stop and join all instrument users and scrapers before calling
`close_after_join()` from the owner. Close frees the shared atomic, drops the
provider's meter references and is idempotent. Stale instrument operations
reject with `TelemetryError`. `SingleOwnerMeterProvider` remains available with
no native lock or explicit close requirement.

## Evidence

`scripts/run-phase2-tests.sh` runs the same unit, property, concurrency and stress
gates on QBE and LLVM.
The stress fixture records 100,000 unique attribute sets, verifies a hard limit of
1,000 metric points, and verifies that the cumulative total remains exactly 100,000.
