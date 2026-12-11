# Changelog

All notable changes to Pulse will be recorded here. The project is pre-release and its public API is not stable.

## [Unreleased]

### Changed

- Pin NOX 2.9.0 at its release commit for all four CI targets. Exercise
  direct async await, optional flow and protocol defaults on QBE and LLVM.
- Encode OTLP histogram counts and bounds as packed protobuf fields with
  exact serialized-byte budgeting.

- Extend `InstrumentKind` with observable counter and up/down counter
  variants. Their data continues to use the existing typed sum snapshots.

- Extend the metric model with `InstrumentKind.ObservableGauge` and
  `MetricData.Gauge`. Update exhaustive matches over either enum to handle
  the new variant.

- Use the recording provider's creation time as the shared cumulative
  start timestamp. Each reader tracks its own successful snapshot time.
  Pass `start_time_ns` when using a deterministic clock.

- Pin NOX 2.2.126 and exercise the upstream optional narrowing and NUL
  comparison fixes on QBE and LLVM.

- Re-audited the NOX limitation register against 2.2.107 and corrected the
  hosted QBE scheduler, module-state scope and upstream status of NUL comparison.
- HTTP traceparent extraction accepts surrounding optional whitespace within
  the raw byte limit and rejects control bytes and comma-combined fields in
  future-version suffixes.

### Fixed

- Suppress early OTLP retries when the receiver repeats the same
  `Retry-After` header name.
- Normalize signed zero in scalar and array metric series keys.
- Reserve `otel.metric.overflow` for SDK-generated metric points.

### Added

- Support an explicit canonical IP address for the built-in OTLP streaming
  transport while preserving the endpoint authority.
- Add single-owner observable counters and up/down counters with absolute
  totals, explicit source epochs and independent delta checkpoints.

- Add optional integer ObservableGauge callbacks to the single-owner meter
  provider with registration handles, cooperative deadlines, privacy
  filtering and Prometheus, console and OTLP output.

- Add independent delta readers for counters, up/down counters and explicit
  histograms. Failed attempts preserve the pending interval. OTLP/HTTP
  exports the selected temporality and Prometheus requires cumulative input.

- Expose bounded provider-local metric diagnostics through a separate
  typed snapshot without registering or exporting diagnostic streams.

- Configure bounded metric views at provider creation with instrument and
  scope selectors, attribute allowlists, custom histogram buckets and drop
  aggregation.

- Add optional head sampling with AlwaysOn, AlwaysOff, deterministic
  TraceIdRatioBased and configurable ParentBased policies.
- Add synchronous simple span processing with exporter timeout budgets and
  sanitized failure results.
- Add a bounded FIFO span queue with drop-newest admission, defensive copies
  and explicit batch lease completion.
- Add a caller-driven batch processor with record and time thresholds,
  timed export calls and lease cleanup after failures or cancellation.
- Add a FIFO flush barrier and deadline-bounded shutdown with reported drops.
  The lifecycle result enums now include `Failed` for export failures.
- Add opt-in hosted batch export with bounded admission, export outside the
  queue lock, deadline-aware shutdown and explicit release after join.
- Add a bounded worker flush barrier covering active and queued spans
  admitted before the barrier.
- Add bounded batch retries with exponential backoff, jitter and monotonic
  deadlines, plus non-recursive export diagnostics.
- Vendor the pinned OTLP trace and metrics schemas and verify independent
  protobuf request fixtures with protoc 36.2.
- Encode bounded OTLP trace requests with exact timestamps and raw trace,
  span and parent IDs. Verify Pulse's LLVM and QBE output with protoc
  and preserve the known parent locality through span snapshots.
- Encode cumulative OTLP metrics for Counter, UpDownCounter and explicit
  Histogram. Preserve signed integer totals and timestamps and verify
  both backends with independent protobuf decoding.
- Add bounded immutable byte attributes with OTLP `AnyValue.bytes_value`
  support. Reject binary Prometheus labels and hide binary values in
  diagnostic metrics JSON.
- Validate the OTLP signal, protobuf encoding and byte budget before a
  request encoder can be used.
- Add an injectable OTLP/HTTP client with signal routing, deadline and
  request bounds, redirect rejection and sanitized partial success.
- Read OTLP/HTTP responses in bounded chunks and check elapsed time
  before each read. Close the stream on success, rejection and timeout.
- Add synchronous OTLP/HTTP exporters for timed span batches and
  cumulative metrics, plus explicit, bounded HTTPS headers.
- Honor OTLP/HTTP `Retry-After` in the bounded span batch retry
  scheduler. `ExportResult` adds a `RetryAfter(delay_ms)` variant.
  Exhaustive callers need a branch for it.
- Add the Collector example and verify its trace and metric records
  with the pinned OpenTelemetry Collector 0.166.0 distribution.
- Exercise a 60-second Collector outage with real HTTP attempts and
  verify bounded trace batch retries, queue release, and recovery.
- Add exact IP-literal OTLP endpoint allowlists and bind each client's
  validated destination before sending headers or payloads.
- Add opt-in OTLP/HTTP gzip request compression with pre-compression
  and wire-size limits and a real Collector round-trip test.

- Add an explicit HTTP instrumentation example and test concurrent context
  isolation, two-process propagation and Baggage privacy on QBE and LLVM.

- Adapted W3C propagation vectors and deterministic property and fuzz tests
  for traceparent, tracestate and Baggage on QBE and LLVM.

- Bounded W3C tracestate validation and paired trace-context extraction and injection.
- Bounded W3C Baggage codec and explicit outbound allowlists with forwarding disabled by default.

- Bounded W3C `traceparent` parsing, formatting and case-insensitive header injection.
- Pulse-scoped Codex hooks for RTK enforcement, graph-aware discovery and subagent guidance.

- Bounded in-memory trace snapshots and allowlisted JSON console summaries with
  typed failures, defensive reads and one-shot ended-span export.

- Defensive Resource and instrumentation scope snapshots with shared span budget accounting.
- Typed exception events that retain only `exception.type`, with early-return,
  error and task-cancellation cleanup coverage.

- OpenTelemetry span status precedence and bounded event and link snapshots
  with defensive copies, per-record drop counts and shared span byte limits.

- Experimental single-owner tracing with explicit parents, span kinds,
  injected clocks and IDs, bounded attributes and one-shot local snapshots.

- Opt-in concurrent cumulative metrics with bounded lock waiting, scope
  cardinality, defensive scrape snapshots and explicit post-join cleanup.
- A three-recorder and one-scraper gate for duplicate registration, overflow
  aggregation, histogram snapshot consistency, timeout and stale handles.

- A professional repository landing page with an honest capability matrix,
  quick start, architecture, roadmap and verification instructions.
- MIT licensing for use, modification and redistribution of Pulse.
- Contributor, security, support and conduct policies; CODEOWNERS, structured
  issue forms, pull-request checklist and GitHub Actions dependency updates.
- A four-target core CI matrix for macOS ARM64, Linux x64, Linux ARM64 and
  Windows x64 using checksum-verified official NOX release archives.
- SHA-pinned `actions/checkout` v6.1.0, avoiding the retired Node.js 20 action
  runtime.
- Event-scoped workflow concurrency so superseded push and pull-request runs are
  canceled independently without cross-event queue blocking.
- Separate Unix capability jobs for runtime divergence, compiler limitations,
  HTTP/TLS behavior and backend transfer semantics, with explicit skipped and
  unsupported scope summaries.
- A compiling `hello_metrics.nox` example and a portable core-suite entry point
  that execute under both LLVM and QBE.
- Cross-platform filesystem smoke paths and Windows executable discovery for
  build/run and golden-test harnesses.
- Portable core scripts that use baseline `find`/`git grep` instead of assuming
  `rg` exists on every runner, plus CRLF-normalized golden text comparison on
  Windows.
- Source-boundary guards restricted to Git-tracked Pulse files so an extracted
  checksum-verified NOX toolchain cannot be mistaken for project-private ABI
  usage.
- Package-resolution smoke metadata aligned with the manifest's `0.1.0`
  version.
- Evidence-gated Phase 0 roadmap.
- Initial NOX manifest, package-layout probe and LLVM/QBE smoke harness.
- Compatibility, architecture, standards and security audit documents.
- Exact OpenTelemetry specification, OTLP protobuf, semantic-convention, W3C propagation and Prometheus exposition pins.
- Runtime capability probes for numeric fidelity, binary strings, JSON, environment access, task cancellation, channels, threads and atomics.
- Filesystem atomic/append/binary round-trip and type-system capability probes.
- TaskLocal isolation/non-inheritance smoke coverage and a central NOX limitation register with upstream-ready reproducers.
- Loopback HTTP capability harness covering binary bodies, headers, redirects, non-2xx, gzip and deadlines on QBE/LLVM.
- Self-signed TLS rejection and backend-specific class/TaskLocal transfer matrices.
- CI guards for framework leaf-import direction and forbidden private NOX runtime ABI usage.
- ADRs for typed attribute values with int64 fidelity and deterministic clock/ID/transport/sink test seams.
- Conservative count-plus-byte resource defaults and memory-budget invariants in ADR-0005.
- Concurrency ownership and QBE fallback decision in ADR-0002.
- NOX baseline refresh to published `2.1.64` with checksum-verified isolated compiler and exact build provenance; the system compiler was not changed.
- Positive regressions for formatter, minimum int, NaN parity, NUL byte and HTTP method/body validation fixes.
- QBE/LLVM smoke coverage for generic enums, nanosecond clocks, exact JSON int64, public protobuf, gzip and byte bridges.
- ADR-0006 selecting enum-based typed telemetry values now that NOX supports exhaustive generic enums.
- Phase 1 typed errors/results, bounded attribute snapshots, resource/scope merge, nanosecond clock seam and secure IDs.
- Explicit no-op metrics/tracing API providers with parent-context preservation and no import-time I/O.
- Phase 1 API and telemetry data-model documentation plus QBE/LLVM unit coverage.
- Bounded queue/batch/payload/timeout/retry configuration and an honest disabled provider with idempotent lifecycle.
- A separate two-backend default-privacy security suite wired into CI.
- Seeded two-backend property checks for bounded attribute snapshots and fixed-width deterministic IDs.
- NOX 2.1.52→2.1.64 upgrade analysis covering JSON bounds, zero-copy FFI trust, gzip changes and isolated regression evidence.
- Validated record budgets for events, links, span snapshots and histogram boundaries.
- Validated metric budgets for per-instrument/provider cardinality and total aggregation memory.
- A two-backend canonical attribute golden fixture covering deterministic order, escaping, homogeneous arrays, int64 fidelity and sensitive-key dropping.
- Phase 2 exact Counter/UpDownCounter aggregation with checked signed-64-bit overflow behavior.
- Finite, strictly increasing explicit-boundary Histogram aggregation with lower-bucket exact-boundary semantics and defensive snapshots.
- Public no-op `UpDownCounter` and `Histogram` contracts, without pretending a recording MeterProvider exists.
- Type-tagged binary canonical attribute-series identities using the public NOX protobuf writer; this internal key is not OTLP.
- Provider-wide series/estimated-byte reservation and a hard per-instrument point limit with a pre-reserved `otel.metric.overflow=true` aggregation.
- Cumulative bounded Counter storage with deterministic defensive snapshots and no measurement loss during cardinality overflow.
- A QBE/LLVM stress gate proving 100,000 unique attribute sets remain bounded to 1,000 points while preserving an exact total of 100,000.
- OpenTelemetry-aligned instrument name/unit validation, configurable description bounds and a case-insensitive duplicate/conflict registry with first-seen casing.
- Bounded cumulative UpDownCounter and Histogram series storage with the same provider budget and overflow guarantees as Counter.
- An experimental single-owner recording MeterProvider/Meter connecting all three synchronous instruments, scopes and duplicate descriptors without claiming thread safety.
- Transactional instrument creation: failure to reserve mandatory overflow storage leaves no partial registry entry.
- A deterministic cumulative metric reader with injected-clock timestamps and
  defensive collection snapshots.
- Bounded in-memory and structured console metric exporters with typed failure,
  output limits and idempotent lifecycle behavior.
- QBE/LLVM aggregation property coverage and a real 10-worker × 1,000-increment
  atomic counter proof with join-before-free ownership.
- An experimental bounded Prometheus text exposition `0.0.4` renderer with
  deterministic name/label escaping, exact counter values, gauge mapping,
  cumulative histogram buckets, `+Inf == count` validation and QBE/LLVM golden
  coverage. The fixture passes checksum-verified Prometheus `promtool` 3.16.0.
- Pinned OpenTelemetry Prometheus unit suffix translation for known UCUM atoms,
  annotations and rates, with unit-before-`_total` ordering, collision checks and
  no measurement rescaling.
- Explicit Prometheus `target_info` rendering from a maximum 32-key Resource
  allowlist, with default-off promotion, sensitive-key rejection, deterministic
  labels, collision checks and inclusion in the output-byte bound.
- The compiling metrics example now renders a real cumulative collection with an
  allowlisted service name; QBE and LLVM assert its Prometheus families and values.
- A pure Prometheus scrape-response adapter with strict path/method/body handling,
  correct text 0.0.4 headers, no-store/nosniff policy and generic failure
  containment, plus real QBE/LLVM NOX server/client integration and promtool
  validation of the received body.

### Changed

- Pin NOX 2.2.70 and add portable regressions for match bindings, field context
  managers and cancellation of a blocked channel receiver.

- Pin CI and contributor builds to NOX 2.2.38 and its exact release commit.
- Bind the real Prometheus scrape fixture explicitly to IPv4 loopback.
- Require positive compiler, transfer and redirected terminal regressions for
  capabilities that were restricted on the previous NOX pin.

- Historical NOX 2.1.0 workarounds were retired after 2.1.64 regression verification.
- A formatter defect still present in NOX 2.1.64 for pass-only classes is recorded as `NOX-FMT-004`; Pulse uses real method bodies as containment.
- TaskLocal non-inheritance, QBE cooperative scheduling, worker-local module state and bounded fiber stacks remain explicit design constraints.
- OTLP/protobuf support remains unimplemented and unclaimed until pinned-schema mapping, independent decoding and Collector integration pass.
- The manifest advances to `0.1.0` after the common-primitives local gate; active work moves to the unreleased `v0.2.0` metrics core.
- The manifest advances to `0.2.0` after the bounded cumulative metrics local
  and four-platform remote gates; active work moves to the unreleased `v0.3.0`
  Prometheus MVP.
- `NOX-CODEGEN-001` records that optional float class fields type-check but fail executable codegen on 2.1.64; histograms use an explicit `has_min_max` representation.
- `NOX-CODEGEN-002` records that direct list iteration through an imported enum
  snapshot payload type-checks but fails QBE/LLVM codegen; concrete-typed helper
  dispatch is the verified containment.
- `NOX-IO-001` records that redirected `nox.terminal.write_raw()` fails with
  `TerminalError` on Windows x64. A two-backend platform probe preserves the
  evidence, while golden helpers use portable `print` output.
- `NOX-HTTP-004` records that public NOX HTTP servers cannot select a bind address
  and bind wildcard interfaces. Pulse exposes a pure handler and leaves listener
  exposure/lifecycle to the application.

### Fixed

- Golden fixtures normalize both expected and actual line endings, allowing the
  full portable QBE/LLVM core suite to pass on Windows as well as Unix targets.
- The Prometheus golden helper no longer depends on raw terminal output, which
  fails when redirected on NOX 2.1.64 for Windows x64.

### Security

- Resource attributes are never promoted by the base Prometheus renderer. The
  explicit `target_info` path requires a bounded allowlist and rejects sensitive
  keys; no network listener or OTLP exporter is enabled.

