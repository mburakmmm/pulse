# NOX compatibility audit

The current compiler pin is NOX 2.9.0. See the
[pin migration evidence](#pin-migration--nox-290) for local verification and
the [platform matrix](platform-support.md) for remote evidence.

## Selected baseline

| Item | Value | Evidence |
|---|---|---|
| Published NOX release | `2.9.0` | Official `v2.9.0` release |
| Exact source commit | `cb2ce843d2161ad12b8f2fc0193de20fbdeaebca` | Release tag and compiler build identity |
| Compiler build identity | same commit | `noxc version --build-info` |
| Audited compiler SHA-256 | `502905ef3340154eb65ef685b84f784a853d5135e0693a5a554ae5ccdb6f26a1` | Official macOS ARM64 release binary |
| Audited release archive SHA-256 | `085091f4d981417bad89130e69a03d29809d2e06f4057ca46e277094fd4f61ad` | Official macOS ARM64 archive |
| Compiler toolchain | Zig `0.16.0`, `aarch64-macos`, `ReleaseFast` | build-info output |
| Test installation | Isolated, checksum-verified release archives locally and in CI | Installed macOS ARM64 binary matches the official archive |
| Profile | `hosted` | Required for clock, network, filesystem and secure entropy |
| Locally tested backends | LLVM and QBE | 10-file smoke suite plus capability audits |
| CI targets | macOS ARM64, Linux x64, Linux ARM64, Windows x64 | See platform matrix for the tested revision |

## Verified public capabilities

| Capability | Exact public surface / observed behavior | Pulse decision |
|---|---|---|
| Package layout | repository-root modules import through dependency aliases; `__init__.nox` is not a Python-style facade | Keep `api/...`, `core/...` root modules |
| Build identity | `noxc version --build-info` returns exact commit | CI asserts version and commit, not version string alone |
| Types | classes, structural protocols, generic classes/functions, optionals, generic enums and exhaustive `match` compile | Use enum-based typed results/values; no `Any` shortcut |
| Wall clock | `nox.time.now_ns() -> int` | OTLP timestamps use real platform resolution |
| Monotonic clock | `nox.time.monotonic_ns() -> int` | Durations never use wall-clock subtraction |
| Clock precision | about 1 ns macOS/Linux, 100 ns Windows, 1 ms WebAssembly per pinned docs | Document actual target precision; never fabricate accuracy |
| Secure entropy | `nox.crypto.secure_random_hex(n_bytes)` | 16-byte trace IDs, 8-byte span IDs; reject all-zero |
| Numeric semantics | signed 64-bit `int`; binary64 `float`; NaN comparison parity across QBE/LLVM | Preserve integer paths and explicitly validate non-finite values |
| Binary strings | length-prefixed `str` preserves NUL/high bytes | Suitable for protobuf/HTTP bodies with explicit size limits |
| Byte bridges | `nox.bytes` supports list/Buffer/str conversions | Use public API; no private runtime ABI |
| JSON integer fidelity | `as_int`/`number_text` preserve int64 above 2^53; `JsonWriter.write_int` exact | Never route int64 through `as_number` |
| Protobuf | `nox.protobuf.Writer`/`Reader`, official wire types, nested/packed fields, byte-exact output | Use for OTLP after pinned-schema and independent-decoder gates |
| Gzip | byte-list compression/decompression round-trips exact bytes | Optional OTLP compression only after Collector integration |
| HTTP | binary POST, response headers, 3xx/5xx, gzip decode, timeout, method validation and TLS rejection pass | OTLP/HTTP primary transport; positive timeout and payload cap mandatory |
| UDP | `nox.udp`, POSIX only, bounded datagrams and timeout | Not required initially; platform-specific exporter only if later added |
| gRPC | h2c/TLS client, streaming, metadata, deadline, gzip, mTLS | Optional later; real Collector gate remains mandatory |
| Filesystem | atomic replace/append/binary I/O work; paths are unconstrained | Validate file exporter paths at the Pulse boundary |
| Environment | missing `getenv` raises `OsError` | Explicit safe config loader and precedence |
| Async | `spawn`/`await`, bounded channels and cancellation points | Explicit lifecycle; no indefinite exporter blocking |
| Threads/atomics | joined threads, atomics and `ThreadChannel` work; free after join | Ownership and shutdown order are explicit |
| TaskLocal | values release at fiber teardown; tasks do not inherit caller values | Explicit `TelemetryContext` remains the foundational API |

## Active design constraints and fallbacks

- Hosted QBE and LLVM support the M:N worker pool. Pulse still requires
  separate lifecycle and portability verification for background exporters.
- Both backends pass the targeted class, nested-dictionary and TaskLocal transfer
  probes. The shared provider uses the public scalar atomic handle and
  explicit post-join cleanup. See the provider concurrency gate in
  `scripts/run-phase2-tests.sh`.
- Module state is worker-local in `serve_multicore*` and `nox.thread.pool_run`.
  Plain hosted tasks can share heap-backed module values. Providers, readers
  and contexts are passed explicitly.
- TaskLocal values are not inherited by spawned tasks. Parent context handoff is
  explicit even though the old teardown leak is fixed.
- NOX 2.3.0 introduced growable fiber stacks on Unix and an 8 MiB hosted
  stack on Windows. Pulse still bounds parsing depth, input size and allocation.
- The optional float, imported enum iteration and pass-only formatter regressions
  pass on 2.2.70. The limitation register retains the original reproducers.
- Redirected `nox.terminal.write_raw()` has an exact-byte regression on the core
  matrix. Golden helpers continue to use portable `print`.
- `nox.http.request` buffers bodies. Pulse enforces request/response payload caps,
  positive deadlines and a credential-safe redirect policy.
- `nox.http.configure(bind_address="127.0.0.1")` selects IPv4 loopback before
  serving. The application owns its listener and access controls.
- `nox.http.serve(port, handler, max_connections)` counts accepted connections.
  Handler teardown requires quiescence. The graceful shutdown path uses a
  configured drain deadline.
- NOX 2.2.63 fixes match arm bindings, field context managers and cancellation
  while awaiting a channel receive. The portable suite runs all three probes.
- gRPC permits one active call/stream per connection and has no client-side read
  timeout. OTLP/gRPC remains optional until those lifecycle constraints are tested.
- No Zig/NNI glue is approved for the initial primitives; current required runtime
  features are public NOX APIs.

## Historical local evidence — NOX 2.1.64, 2026-11-16

| Command | Result |
|---|---|
| isolated `noxc version --build-info` | `2.1.64`, commit `be3458c...`, Zig `0.16.0`, ARM64 macOS ReleaseFast |
| `bash scripts/run-smoke.sh llvm` | 10/10 tests; check/build/run pass |
| `bash scripts/run-smoke.sh qbe` | 10/10 tests; check/build/run pass |
| `bash scripts/run-type-capability-audit.sh` | historical fixes pass; pass-only class, optional-float and imported-enum-payload defects are reproduced; QBE/LLVM containment builds pass |
| `bash scripts/run-runtime-capability-audit.sh llvm` | NaN parity, NUL and JSON escaping pass |
| `bash scripts/run-runtime-capability-audit.sh qbe` | NaN parity, NUL and JSON escaping pass |
| `bash scripts/run-http-capability-audit.sh llvm` | binary/status/header/redirect/gzip/timeout/TLS/method gates pass |
| `bash scripts/run-http-capability-audit.sh qbe` | same gates pass |
| `bash scripts/run-backend-transfer-audit.sh` | LLVM wider transfers pass; QBE restrictions remain explicit |
| `bash scripts/run-phase1-tests.sh llvm` | 12 Phase 1 modules, 11 regression unit files, security, seeded property and canonical golden fixture pass |
| `bash scripts/run-phase1-tests.sh qbe` | same Phase 1 gates pass |
| `bash scripts/run-phase2-tests.sh llvm` | single-owner provider, cumulative reader, memory/console exporters, aggregation properties, 10×1,000 worker counter, cardinality and 100k-label stress gates pass |
| `bash scripts/run-phase2-tests.sh qbe` | same Phase 2 gates pass |
| `bash scripts/run-phase3-tests.sh llvm` | pure Prometheus text 0.0.4 renderer, pinned unit suffix translation without value scaling, bounded Resource allowlist/`target_info`, handler behavior, real HTTP scrape, portable golden and terminal-redirect audit pass |
| `bash scripts/run-phase3-tests.sh qbe` | same Phase 3 renderer, handler and real scrape gates pass |
| `PROMTOOL=<official-3.16.0> bash scripts/run-prometheus-conformance.sh` | checksum-verified independent Prometheus parser accepts the text 0.0.4 golden fixture |
| `PROMTOOL=<official-3.16.0> bash scripts/run-prometheus-scrape-integration.sh llvm|qbe` | real NOX HTTP response has correct media type, exact values, privacy and graceful shutdown; promtool accepts the received body |
| `bash scripts/run-examples.sh llvm` | compiling single-owner metrics example passes with exact real totals |
| `bash scripts/run-examples.sh qbe` | same example and assertions pass |
| `bash scripts/run-ci-core.sh` | both backends, architecture/privacy/property/golden/stress/example/package-import gates pass |

`modern_stdlib_smoke_test.nox` directly exercises nanosecond clocks, exact JSON
int64 parsing, generic enums/match, byte bridges, gzip and protobuf encoding/decoding.
Importing gRPC/UDP proves the public modules type-checks; it is deliberately not
reported as Collector or network interoperability.

## Remote evidence — 2026-11-16

[GitHub Actions CI run #12](https://github.com/mburakmmm/pulse/actions/runs/43823208141)
passed on commit `6cf77920778029c927566c98edb5b268ede83a10`:

- portable QBE and LLVM core suite on macOS ARM64, Linux x64, Linux ARM64 and
  Windows x64;
- runtime, type/compiler-limit, HTTP/TLS and backend-transfer audits on macOS
  ARM64, Linux x64 and Linux ARM64;
- cumulative reader, bounded memory/console exporters, aggregation properties,
  privacy, 100,000-label stress and atomic 10×1,000 counter gates on both
  backends in every portable core target;
- Prometheus text 0.0.4 renderer/golden gates, bounded allowlisted `target_info`,
  Resource privacy tests and compiling example on QBE and LLVM for every core
  target;
- real NOX HTTP server/client scrape integration on QBE and LLVM for all four
  core targets, plus checksum-verified promtool 3.16.0 parsing of the golden and
  both received HTTP bodies on Linux x64;
- `NOX-IO-001` reproduced as an expected Windows LLVM/QBE capability failure,
  with the portable golden-output containment passing on both backends;
- final `CI success` job requiring every claimed matrix gate.

The Windows result is a portable core claim only. It does not imply that the
Unix-only HTTP/TLS or backend-transfer harnesses ran on Windows.

Phase 3 [CI run #9](https://github.com/mburakmmm/pulse/actions/runs/43744840230)
first exposed the redirected `write_raw` failure. Run #12 preserves that evidence
with a minimal expected-failure probe and proves the portable renderer/scrape
containment across the full matrix.

## Unit translation evidence — 2026-11-20

[GitHub Actions CI run #13](https://github.com/mburakmmm/pulse/actions/runs/44791381303)
passed on commit `8d01f51e6d1a6adb816c0e8cf5c24ac4830f17ec`. The pinned
OpenTelemetry unit table, annotation removal, rate naming, unit-before-type suffix
ordering, exact unscaled values and post-translation collision rejection passed
the portable QBE/LLVM core suite on macOS ARM64, Linux x64, Linux ARM64 and
Windows x64. The independent Linux x64 promtool 3.16.0 job accepted the updated
golden fixture; all three capability jobs and the final required-gates job also
passed. No new NOX compiler or runtime limitation was observed in this slice.

## Concurrent metrics evidence — 2026-11-22

The opt-in provider keeps the single-owner API available unchanged. On isolated
NOX 2.2.38, commit `7f879fe0ecb972dc9994ee1e8f420d4aaa0cdd9a`,
`bash scripts/run-ci-core.sh` passed locally on QBE and LLVM with `PROMTOOL`
set to the official 3.16.0 binary. The provider concurrency executable passed
ten consecutive runs per backend with `NOX_POOL_WORKERS=4`.

Three recording workers each run 1,000 iterations across a counter, an up/down
counter and a histogram. A checkpoint forces the first scrape after a histogram
write and before any recorder can finish. The test checks exact totals, cumulative histogram
invariants, finite series cardinality, lock timeout recovery and post-join
cleanup. A separate real loopback integration serves a detached provider
snapshot and independently validates the response with promtool. The
[limitation register](nox-limitations.md) records the context-manager codegen
and top-level HTTP lifecycle reproducers. Protocol pins remain unchanged.

[CI run #17](https://github.com/mburakmmm/pulse/actions/runs/45024714272)
passed all nine jobs on commit `443b49f4dd120d79da2e59db482aabffddafe6a3`.
The shared-provider and scrape gates passed on QBE and LLVM on macOS ARM64,
Linux x64, Linux ARM64 and Windows x64. Independent Prometheus conformance
passed on Linux x64. OTLP Collector coverage was deferred in that run.

## Recording tracing evidence — 2026-11-23

`NOXC="$(command -v noxc)" bash scripts/run-ci-core.sh` passed locally on
macOS ARM64 with QBE and LLVM on NOX 2.2.38, source commit
`7f879fe0ecb972dc9994ee1e8f420d4aaa0cdd9a`. The compiler build identity was
verified before testing. Each backend passed 15 unit files, the two privacy
test files and both compiling examples.

`tests/unit/tracing_lifecycle_test.nox` checks parent ID validation, local
child identity, ended parent context, idempotent end, one-shot snapshot
delivery, defensive attribute copies, drop counts and clock regression.
The recording path has a single-owner contract. The
[NOX limitation register](nox-limitations.md) tracks the top-level optional
narrowing reproducer. Collector conformance remains deferred. The independent
promtool check ran in CI. The local run exercised the real scrape without
promtool because the binary was unavailable.

[CI run #18](https://github.com/mburakmmm/pulse/actions/runs/45118374787)
passed all nine jobs for `57f023d898eb1f72461e23665547e36683c494a2`.
The lifecycle test and tracing example ran under QBE and LLVM on macOS ARM64,
Linux x64, Linux ARM64 and Windows x64. The independent Prometheus 3.16.0
conformance job passed on Linux x64.

## Span details evidence

On NOX 2.2.38, the `tracing_details_test.nox` fixture builds and runs
under QBE and LLVM. It checks status precedence and descriptions, wall and
explicit event times, insertion order, malformed links, no-op and ended span
behavior, defensive copies, sensitive keys, per-record limits and the shared
span byte budget. The fixture also runs as part of `bash scripts/run-ci-core.sh`.
No new NOX compiler or runtime limitation was observed in this slice.

[CI run #19](https://github.com/mburakmmm/pulse/actions/runs/45119476289)
passed all nine jobs for `100724067f329bf586b85986965a5336d49b16b4`.
The span details regression passed under QBE and LLVM on macOS ARM64,
Linux x64, Linux ARM64 and Windows x64. The independent Prometheus 3.16.0
job passed on Linux x64. Trace exporter conformance remains deferred.

## Trace metadata and cancellation evidence

The metadata regression builds and runs on NOX 2.2.38 QBE and LLVM and verifies
Resource/scope copies, sensitive metadata filtering, shared byte accounting,
type-only exception events and cleanup on failure or early return. The
`NOXC="$(command -v noxc)" bash scripts/run-ci-core.sh` suite passed locally
on macOS ARM64 for both backends. The
task-await cancellation regression completed 20 consecutive local runs per
backend with `NOX_POOL_WORKERS=4`. The empty-channel cancellation reproducer
exits with the runtime deadlock diagnostic on both backends. See
[`NOX-ASYNC-001`](nox-limitations.md#nox-async-001--cancelling-a-task-waiting-on-an-empty-channel-can-deadlock).

[CI run #20](https://github.com/mburakmmm/pulse/actions/runs/45131489631)
passed all nine jobs for `f31f1f7de9517b1e1944abb85543abe0bfb8a6eb`.
Both new regressions ran on QBE and LLVM on macOS ARM64, Linux x64,
Linux ARM64 and Windows x64. Independent Prometheus conformance also passed.
Trace exporters and Collector conformance remain deferred.

## Local trace exporter evidence

NOX 2.2.38 QBE and LLVM built and ran the trace exporter regression and
the updated `hello_traces.nox` example on macOS ARM64.
`NOXC="$(command -v noxc)" bash scripts/run-ci-core.sh` passed on both
backends with 19 unit files per backend. The regression
checks one-shot SDK export, defensive copies, count and shared byte
limits, sanitized diagnostics, exact allowlisted JSON, sink recovery and
same-instance reentrancy. The NOX checker rejects using one name for
different match-payload types across arms. The minimal example is recorded
under [`NOX-TYPE-003`](nox-limitations.md#nox-type-003--match-arms-share-the-checker-scope-for-payload-bindings).

[CI run #21](https://github.com/mburakmmm/pulse/actions/runs/45132965158)
passed all nine jobs for `18b6be8e080e6c5654d592df212214e758c4c26b`.
The trace exporter and example passed under QBE and LLVM on macOS ARM64,
Linux x64, Linux ARM64 and Windows x64. The independent Prometheus 3.16.0
gate passed on Linux x64. Local trace JSON is diagnostic output. OTLP
encoding and Collector conformance remain deferred.

## Traceparent and project hook evidence

The traceparent regression builds and runs under QBE and LLVM with the
checksum-verified NOX 2.2.70 release on macOS ARM64. It checks version handling,
invalid headers, sampled-bit normalization, remote context, duplicate header
rejection and overwrite behavior.

The project hook policy passed its Python unit tests and direct checks with
RTK 1.2.1. Codex hook discovery and activation are separate from testing a
handler directly. See [agent tooling](agent-tooling.md) for trust review.

[CI run #23](https://github.com/mburakmmm/pulse/actions/runs/45762058875)
passed all nine jobs for `30844e3675cda184dc2d5c766ed6b18e45104f32`.
The traceparent and NOX framework regressions passed under QBE and LLVM
on macOS ARM64, Linux x64, Linux ARM64 and Windows x64. The Unix capability
jobs also passed the hook policy suite.

## Tracestate evidence

The paired W3C propagator and bounded tracestate parser passed regression tests
under QBE and LLVM on macOS ARM64 with the checksum-verified NOX 2.2.70 release.
The tests cover grammar, ordering, limits, preservation of a valid parent on
invalid state, duplicate fields and atomic injection on carrier overflow.

[CI run #24](https://github.com/mburakmmm/pulse/actions/runs/46146922607)
passed all nine jobs for `ba5faccf1204a527fcb6c9b920eace5ac76f58fe`.
The portable suite exercised QBE and LLVM on macOS ARM64, Linux x64,
Linux ARM64 and Windows x64.

## Baggage evidence

The Baggage codec, carrier policy and trace-context regressions built and ran
on macOS ARM64 with QBE and LLVM using the checksum-verified NOX 2.2.70 release.
The tests cover percent encoding, malformed UTF-8, member and wire limits,
ordered duplicates, and destination-specific filtering.

The [NUL comparison reproducer](nox-limitations.md#nox-str-002--string-equality-treats-nul-as-end-of-string)
fails the expected equality check on 2.2.70 and works on 2.2.107 on both backends.
Pulse uses byte length for empty header members and validates allowlist tokens
before comparing them.

[CI run #25](https://github.com/mburakmmm/pulse/actions/runs/46147965946)
passed all nine jobs for `826e996b0ac4b8147436b4a2bd6da929a8e994c7`.
The portable suite passed on QBE and LLVM across macOS ARM64, Linux x64,
Linux ARM64 and Windows x64.

## W3C propagation conformance evidence

The curated W3C fixtures run with the unit suite. The property suite adds
384 seeded cases for round-trips and canonicalization. The fuzz suite adds
704 seeded cases covering arbitrary wire bytes, raw control bytes and
padding that exceeds the raw header caps. See the
[fixture provenance](../fixtures/w3c/README.md) for the selected cases.

[CI run #26](https://github.com/mburakmmm/pulse/actions/runs/46173369982)
passed all nine jobs for `e761cddc3ce712f4cc631c47dce8e3692111fddd` on
NOX 2.2.70. The core matrix exercised QBE and LLVM on four platforms.
The same fixtures, property tests and fuzz cases passed on both backends
with NOX 2.2.107 on macOS ARM64.

The initial fixture runner used a nested guard for the
[optional elif narrowing issue](nox-limitations.md#nox-type-004--an-elif-guard-does-not-narrow-an-optional-argument).
The 2.2.126 pin supports the direct `elif` branch.

## Historical release audit — NOX 2.2.107

On 2026-11-28, the installed macOS ARM64 compiler reported the
[latest published release](https://github.com/mburakmmm/nox-lang/releases/tag/v2.2.107)
version and the exact tag commit `37e80cf9f0e273da4f612da0bb1f1c01c9473c6f`.
The installed executable SHA-256 was
`020e9a9e335c89231873b6047950e8ba28f7c6267814be326b3622adc7bd53a7`.
The [2.2.70–2.2.107 comparison](https://github.com/mburakmmm/nox-lang/compare/v2.2.70...v2.2.107)
identifies the NUL fix in the 2.2.77 tag. The hosted QBE and module-state
corrections reflect behavior that predates the current Pulse pin.

| Check | Local result |
|---|---|
| `run-smoke.sh`, `run-nox-framework-regressions.sh` | QBE and LLVM passed. Smoke includes TaskLocal child isolation. |
| `run-type-capability-audit.sh`, `run-backend-transfer-audit.sh` | QBE and LLVM passed, including historical formatter/codegen fixtures and class/TaskLocal transfer. |
| `run-runtime-capability-audit.sh`, `run-http-capability-audit.sh` | QBE and LLVM passed, including embedded binary bytes, NaN, binary HTTP, timeout and untrusted TLS rejection. |
| `nul_string_comparison.nox.txt` | Both backends reported `3 / False` on 2.2.107 and `3 / True` on 2.2.70. |
| `optional_raise_narrowing.nox.txt` and `TaskLocal[int]` | `noxc check` reports `OptionalNotNarrowed` and `TypeMismatch` respectively on 2.2.107. |
| `http_serve_return_order.nox.txt` | Both 2.2.107 backends returned `serve-returned` over loopback. |
| Upstream `divergence_pool_run.nox` and `mn_shared_list.nox` | Both backends passed on both pins. The shared-list output matches the upstream golden with four configured workers. |

At the time of this audit the four-platform CI matrix used 2.2.70.

## Pin migration — NOX 2.9.0

The macOS ARM64 installation reports `2.9.0`, commit `cb2ce843d2161ad12b8f2fc0193de20fbdeaebca`
and Zig `0.16.0`. Its binary SHA-256 matches the independently downloaded,
checksum-verified [official archive](https://github.com/mburakmmm/nox-lang/releases/tag/v2.9.0).
The [exact tag comparison](https://github.com/mburakmmm/nox-lang/compare/v2.2.126...v2.9.0)
covers the release history summarized below.

| Source range | Pulse-relevant changes |
|---|---|
| 2.2.127–2.2.225 | NOX code generator, module loader and CLI progressively replaced the Zig compiler. The published compiler switched to the NOX driver in 2.2.216. The range also improved fiber wakeups, binary string handling and JSON depth diagnostics. |
| 2.3.0–2.4.1 | Growable Unix fiber stacks and larger Windows stacks. The compiler source moved entirely to NOX while the runtime remains Zig. |
| 2.5.0–2.8.0 | Module constants, generic loader fidelity and re-exports improved. Compiler builds moved to `build.nox`. CI can read structured identity with `noxc version --json`. |
| 2.8.1 | Direct async call await, optional ternaries, imported protocol defaults, optional assignment narrowing, enum defaults and enum alternatives. Packed fixed-width protobuf helpers are available. |
| 2.8.2–2.8.5 | Streaming HTTP gained `connect_ip`, `ca_file` and repeated-header preservation. Cooperative task timeouts, process handles and filesystem helpers landed. Follow-up releases repaired Linux x64 QBE bootstrap and Windows release tooling. |
| 2.9.0 | Public pool sizing and `nox.atomic.Event` provide tools for future workers. HTTP multicore configuration changed, and HTTP/3 peer addresses require OpenSSL 4.0 or newer. Pulse continues using its existing worker ownership and explicit context handoff. |

The framework probes build and execute on LLVM and QBE. The HTTP audit
verifies an explicit IP override while preserving the HTTP authority and
tests real same-name duplicate `Retry-After` headers over the wire. A
separate local probe used NOX `stream(connect_ip="127.0.0.1", ca_file=...)`
with a loopback certificate for `pulse-collector.invalid`. Both backends
accepted that URL hostname and rejected `wrong.invalid` on the same
address with the same trusted certificate. The Pulse transport uses NOX's
default trust store. The metric encoder uses `Writer.packed_fixed64` and `Writer.packed_doubles`
with the same serialized-byte budget. LLVM and QBE both emit the exact
vendored protoc fixture bytes. The package probe exercises a dependency
alias and lockfile on both backends. The checksum-verified Collector
0.166.0 accepts cumulative and delta metrics and verifies recovery after
a 60-second outage on both backends.

Locally, `bash scripts/run-ci-core.sh` passed on macOS ARM64. Each
backend executed 10 smoke, 35 unit, 2 security, 3 property and 1 fuzz files,
plus the focused gates, process-hop integration, examples and package import.

[CI #64](https://github.com/mburakmmm/pulse/actions/runs/48776957878)
passed the independent protobuf and Collector checks and exposed a
`Retry-After` regression in the core suite. The parser now rejects CRLF
as malformed while treating NOX's LF-joined values as duplicate hints.
[CI #65](https://github.com/mburakmmm/pulse/actions/runs/48777628784)
passed all ten jobs for `2c74f944dc513751cbbd3563f46e61c79376df92`
after the fix, including four-platform core, Unix capability audits,
independent protobuf, Collector and promtool.

## Pin migration — NOX 2.2.126

The [2.2.107–2.2.126 source comparison](https://github.com/mburakmmm/nox-lang/compare/v2.2.107...v2.2.126)
includes the 2.2.114 `elif` narrowing fix, the 2.2.117 module-level raising
guard fix, and continued self-hosting and Windows build work.
Pulse uses the published compiler's default checker and code generator.

The official macOS ARM64 archive passed SHA-256 verification. The standalone
probes printed `value` for `elif` narrowing, `7` for the raising guard, and
`3 / False` for NUL-aware equality on QBE and LLVM. All three probes now run
in the portable core suite. Byte-aware equality exposed a signed-zero mismatch
in Pulse's metric series keys. Pulse canonicalizes signed zero in both scalar
and array float keys.

The local macOS ARM64 core suite passed with QBE and LLVM, including the
downstream package alias probe. The runtime, type, backend-transfer and
HTTP/TLS capability audits also passed locally.

[CI run #27](https://github.com/mburakmmm/pulse/actions/runs/46459120337)
passed all nine jobs for `228b96d171f2f660ce532db76f262015b1b78a9a`.
QBE and LLVM passed on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

The loopback probe still returns `serve-returned` on both backends.
`TaskLocal[int]` still reports `TypeMismatch`. These behaviors remain
documented in the [limitation register](nox-limitations.md).

## Phase 5 context isolation and process propagation

On macOS ARM64 with the pinned NOX 2.2.126 release, two overlapping request
tasks retained distinct context and parent chains in ten runs per backend
with four configured workers. The real loopback client and server passed
on QBE and LLVM. The server received only the allowed Baggage entry.
The response carried the propagated trace context, and its headers and
metrics output satisfied the Baggage privacy assertions.

[CI run #28](https://github.com/mburakmmm/pulse/actions/runs/46465182665)
passed all nine jobs for `e2c368de8261accf2f0aea8075dbf8d475c8f9e1`. The
QBE and LLVM core runs on all four platforms included the isolation test,
the loopback process test and the compiling HTTP example.

## Head sampling evidence

On NOX 2.2.126, the QBE and LLVM sampling unit tests cover finite ratio
validation, independent SHA-256 vectors, both ratio endpoints, and the
root, local and remote branches of ParentBased. They check that dropped
spans retain a valid outbound context and that record-only snapshots stay
local. The existing trace lifecycle and export suites cover the provider
path without a configured sampler.

The [optional conditional expression reproducer](nox-limitations.md#nox-type-005--conditional-expressions-reject-optional-branch-types)
reports `TypeMismatch`. ParentBased selects optional delegates through
ordinary branches.

The [optional protocol argument reproducer](nox-limitations.md#nox-type-006--an-omitted-optional-protocol-argument-fails-inference)
fails type inference for an imported factory when its optional sampler is
omitted. The legacy factory keeps its original signature. The separate
sampling factory takes a required sampler and is exercised by the unit tests.

[CI run #30](https://github.com/mburakmmm/pulse/actions/runs/46489194183)
passed all nine jobs for `1e5da1e38e788125d944aa60aa2dc7e399af2a63`.
QBE and LLVM passed on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## Simple span processor evidence

NOX 2.2.126 built and ran the synchronous processor tests with QBE and LLVM
on macOS ARM64. The tests check timeout delivery, monotonic elapsed time,
fixed diagnostics, partial export classification, cancellation propagation,
record-only filtering, reentrant calls and repeated shutdown.
The full local core suite passed on both backends. Remote verification for
the processor commit is tracked in
[CI run #31](https://github.com/mburakmmm/pulse/actions/runs/46586054863).
All nine jobs passed for `31adfcaceec24485d93ddf97769f4339eb41bf99`,
including the portable QBE and LLVM core matrix.

## Bounded span queue evidence

The full local core suite passed with QBE and LLVM on NOX 2.2.126. The
queue unit test checks FIFO wraparound, record and byte limits including
the active batch, drop-newest accounting, defensive copies, and duplicate,
stale and foreign batch completions. Remote verification is tracked in
[CI run #32](https://github.com/mburakmmm/pulse/actions/runs/46592769289).
All nine jobs passed for `7bfb4a31286755323f418ca744bcca28d7b80073`,
including the QBE and LLVM core matrix.

## Caller-driven batch export evidence

The batch, simple and queue unit tests built and ran with the pinned
NOX 2.2.126 release on macOS ARM64 using QBE and LLVM. They cover both
poll thresholds, FIFO order, the per-export timeout, sanitized partial
results, admission during an exporter callback and releasing a batch
after cancellation.

The full local core suite passed on both backends.
Remote verification is tracked in
[CI run #33](https://github.com/mburakmmm/pulse/actions/runs/46918663073).
All nine jobs passed for `207be46e7ec077ee6e56d78e8f7b0a84e299f672`.

## Batch flush and shutdown evidence

With pinned NOX 2.2.126 on macOS ARM64, batch lifecycle tests passed on
QBE and LLVM. They verify the captured FIFO boundary when callbacks admit
new spans, remaining timeout budgets across exports, restoration when the
deadline expires before handoff, and cleanup after shutdown failure or
cancellation.

The full local core suite passed on both backends.
[CI run #34](https://github.com/mburakmmm/pulse/actions/runs/46928289296)
passed all nine jobs for `be07fba6007e6f17b54d0314f642af78405138a1`.
QBE and LLVM passed on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## Hosted span worker evidence

The worker tests on macOS ARM64 with NOX 2.2.126 use four configured
workers. The concurrent shutdown and cancellation cases completed ten
consecutive runs on each backend. The tests exercise admission during a
paused export, in-flight accounting, join timeout, cancellation cleanup
and successful drain. The
[async method await probe](nox-limitations.md#nox-async-002--direct-await-of-an-async-method-call-requires-a-task)
records the required spawn-and-await call shape.

The full local core suite and all nine jobs in
[CI run #35](https://github.com/mburakmmm/pulse/actions/runs/47044929644)
passed for `5198ffc5af94cbd355c3c1feaa85d6e831ce58f0`. The core jobs
exercise the worker with QBE and LLVM on all four platforms.

## Hosted worker flush evidence

On NOX 2.2.126, the worker test exercises a flush across an active batch
and queued records, concurrent admission after the barrier, overlapping
flush calls, exporter failure and deadline expiry. The final test passed
ten consecutive times per backend on macOS ARM64 with four configured
workers. Scheduling reads the monotonic clock under the queue lock, so
a new flush cannot be evaluated against an earlier clock observation.

The local core suite and all nine jobs in
[CI run #37](https://github.com/mburakmmm/pulse/actions/runs/47046061967)
passed. Remote evidence covers `32492ceb560b4e47f4398047f1b1541d8528dd2e`
with QBE and LLVM on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## Batch retry and diagnostics evidence

[CI run #38](https://github.com/mburakmmm/pulse/actions/runs/47050978848)
passed all nine jobs for `4f7ce8d56f2f95ceafd52d6539e873499509bec5`.
QBE and LLVM cover bounded retry, lease ownership, admission during a
paused exporter, cancellation, shutdown and post-join diagnostics on
all four platforms.

## OTLP reference schema and fixtures

The [vendored schemas and reference payloads](../fixtures/otlp/README.md)
include the trace and metrics service schemas and their complete import
closure. The portable gate verifies the SHA-256 manifest. Independent
`protoc 36.2` checks the trace and metrics fixture bytes, decodes them and
rejects truncated request messages.

The upstream trace schema contains mixed LF and CRLF line endings. Git
preserves the vendored bytes, and all six schema checksums and both
fixtures passed in a clean checkout. The local macOS ARM64 core suite
also passed on QBE and LLVM with NOX 2.2.126.

[CI run #41](https://github.com/mburakmmm/pulse/actions/runs/47132250232)
passed the independent OTLP fixture job and the Linux x64, Linux ARM64
and Windows x64 core jobs for `a7e74cbd5c7610556f0d375e0c2814d422906d1c`.

### Pulse trace request encoding

On NOX 2.2.126 for macOS ARM64, QBE and LLVM produced identical binary
requests. The independent `protoc 36.2` gate decoded both and matched
the bytes generated from a separate text fixture. It covers signed
int64 values, raw IDs, high-byte and NUL preservation, and exact
fixed-width timestamps. The clock supplies integer nanoseconds and
the encoder preserves those values at the clock's original resolution.
[CI #43's Linux x64 OTLP job](https://github.com/mburakmmm/pulse/actions/runs/47137302423/job/144363141160)
verified both backends against the same independent reference.
[CI #43](https://github.com/mburakmmm/pulse/actions/runs/47137302423)
passed all ten jobs for `655a5f79dc0716f4abf49e998b738337620b92b1`,
including the QBE and LLVM core suites on Linux x64, Linux ARM64,
macOS ARM64 and Windows x64.

The encoder consumes recorded snapshots. It emits one resource and
scope envelope per exportable span in input order, preserving each
span's metadata. The configured byte limit includes every envelope
and the length prefixes. HTTP transport is pending.

The public NOX `bytes` type preserves embedded NUL and high bytes.
`len(value)` provides the byte length and indexing returns an integer
byte for the public protobuf writer's `list[int]` API. On the pinned
NOX toolchain, the trace fixture verifies populated and empty
`AnyValue.bytes_value` fields, with the populated value read from a copied
recording span. The metrics edge fixture independently verifies a binary
histogram dimension.
[CI #46's independent OTLP job](https://github.com/mburakmmm/pulse/actions/runs/47165374652/job/144463893920)
verified these cases on Linux x64 with LLVM and QBE.
[CI #46](https://github.com/mburakmmm/pulse/actions/runs/47165374652)
passed all ten jobs for `a134815966b4c71fd9b41ccf8ada8ce5c479ee21`,
including the LLVM and QBE core suites on Linux x64, Linux ARM64,
macOS ARM64 and Windows x64.

### Pulse metrics request encoding

One request uses the supplied Resource and preserves metric order.
Consecutive instruments with matching scope metadata share a scope
envelope. Case-insensitive name collisions within a scope are rejected
at encoding time. Registered instruments without recorded points do
not emit a metric. Manual data points with sensitive, duplicate or
empty attribute keys are rejected to preserve series identity.

Counter and UpDownCounter use cumulative Sum with signed fixed-width
values. Histograms validate shape, totals and bounds. Histogram sums are
omitted for negative observations or unknown extrema. An explicit empty
histogram carries a zero sum and no extrema. Histogram buckets and
boundaries use the protobuf unpacked representation as documented in
[the NOX limitation register](nox-limitations.md#nox-cap-protobuf-002--no-packed-fixed-width-writer-helpers).
Both backends emit identical bytes, and `protoc 36.2` decodes them to the
independent metrics fixtures.
[CI #45's Linux x64 OTLP job](https://github.com/mburakmmm/pulse/actions/runs/47162520420/job/144453635460)
verified the reference and edge fixtures with LLVM and QBE.
[CI #45](https://github.com/mburakmmm/pulse/actions/runs/47162520420)
passed all ten jobs for `4ffe1b34e3ab5b0ab68815869c76b79800518f0e`,
including the QBE and LLVM core suites on Linux x64, Linux ARM64,
macOS ARM64 and Windows x64.

## OTLP/HTTP loopback evidence

On pinned NOX 2.2.126, the QBE and LLVM HTTP capability probes send
independent trace and metrics protobuf fixtures through the public HTTP
client. The loopback receiver compares the request bytes and media types.
The same audit verifies redirect rejection, bounded slow requests and
untrusted TLS rejection. The injected transport tests cover HTTP status,
partial success, malformed response fields and byte limits.

[CI #47](https://github.com/mburakmmm/pulse/actions/runs/47310635284)
passed ten jobs for `efe66dd9dd9da25d8f29c64996de12328957aeaa`.
The live HTTP audit passed on Linux x64, Linux ARM64 and macOS ARM64.
The injected transport tests passed on those platforms and Windows x64
as part of the QBE and LLVM core suites.

On pinned NOX 2.2.126, the streaming transport accepts an exact 64 KiB
response and rejects the next byte before the receiver finishes sending
the body. The same cap applies after gzip decoding. A real fragmented
response preserves NUL and high bytes through explicit byte assembly. A
slow body cannot renew the original read budget, and slow HTTP 503
bodies are closed after classifying the headers.

[CI #48](https://github.com/mburakmmm/pulse/actions/runs/47312732750)
passed all ten jobs for `95a4c890a3d62e0aed87e7c029a8b8e365eaad59`.
Real stream tests passed on macOS ARM64, Linux x64 and Linux ARM64.
The injected transport and configuration tests also passed on Windows
x64 as part of the QBE and LLVM core suites.

## OTLP exporter and HTTPS header evidence

Pinned NOX 2.2.126 passed the endpoint and header tests and the
synchronous exporter tests on QBE and LLVM. The cases exercise
case-insensitive header validation, caller and transport mutations,
redirect rejection and sanitized failure results. The span tests run
through the batch processor. The metric tests run through the cumulative
reader. Both check record limits and impossible partial-success counts.
The full local macOS ARM64 core suite passed on both backends.

[CI #49](https://github.com/mburakmmm/pulse/actions/runs/47363794887)
independently verified the protobuf fixtures and passed the Linux x64,
Linux ARM64 and Windows x64 core suites for
`bc463494144555322a46bb1abedadb3a080db5ca`.

## OTLP Retry-After evidence

Pinned NOX 2.2.126 passed QBE and LLVM tests for delay seconds, the three
HTTP date forms, malformed and overlong values, and safe handling of
visible duplicate header names. The HTTP loopback audit verified
`Retry-After` on a real 429 response. Injected transport and clock tests
cover the span exporter, local jitter, the remaining attempt deadline,
and flush and shutdown behavior when the receiver delay cannot fit.
[CI #50](https://github.com/mburakmmm/pulse/actions/runs/47366395581)
passed all ten jobs for `4412d3089914b49fa345bffdbf5a9b88b565f92e`.
The QBE and LLVM core suites passed on all four platforms. The live
Retry-After audit passed on macOS ARM64, Linux ARM64 and Linux x64.

## OpenTelemetry Collector loopback evidence

On macOS ARM64, checksum-verified Collector 0.166.0 accepted trace and
metrics requests sent by the Pulse example built with NOX 2.2.126 on
LLVM and QBE. The check reads the Collector file export and compares
resource and scope metadata, parent/child trace and span IDs, span events,
cumulative counter semantics, point attributes and histogram buckets.
The Collector listens on IPv4 loopback and shuts down after each backend.
The macOS archive SHA-256 is
`9109647af93b40ed737d21c7f7e00d82abbf1726d73a53f1ce65411006648c79`.
The Linux x64 archive SHA-256 is
`b2feb1185c156dc9def40d800afe58977bc2c85b2560274147a4f631f3e0deda`.
[Official Collector release](https://github.com/open-telemetry/opentelemetry-collector-releases/releases/tag/v0.166.0)

[CI #51's Linux x64 Collector job](https://github.com/mburakmmm/pulse/actions/runs/47521039798/job/145677235100)
verified both signals with LLVM and QBE after the independent protobuf gate.
The [full workflow](https://github.com/mburakmmm/pulse/actions/runs/47521039798)
passed all ten jobs for `c65a094250a45bb274dec17531f25c45e1bf707e`,
including core suites on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## Collector outage and recovery

The Collector conformance harness reserves an IPv4 loopback port without
listening for at least 60 seconds per backend. The probe drives the
caller-owned trace batch processor with the real NOX HTTP transport and
checks queue record and byte limits, lease release, retry attempts, and
flush and shutdown outcomes. Once the Collector starts, the same
processor exports a fresh span. The Collector file output contains the
recovered span and reports two dropped private attributes.
On macOS ARM64 with NOX 2.2.126, the measured outages lasted 60.930
seconds on LLVM and 60.996 seconds on QBE. Each run completed 160 failed
batches and 160 bounded retries before recovering.

[CI #53's Linux x64 Collector job](https://github.com/mburakmmm/pulse/actions/runs/47522550651/job/145681912034)
measured 60.208 seconds on LLVM and 60.242 seconds on QBE. Each run
reported 478 failed batches and 478 retries, then delivered the
recovered span with private attributes filtered.
The [full CI workflow](https://github.com/mburakmmm/pulse/actions/runs/47522550651)
passed all ten jobs for `1f7edcb633067e381137acd9d2338a8689a8da82`,
including core suites on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## OTLP endpoint allowlist evidence

On pinned NOX 2.2.126, QBE and LLVM passed exact IPv4 and IPv6 URL
matching, route and port mismatch rejection, hostname rejection,
and prevention of credential forwarding after endpoint mutation.
The real loopback transport probe uses the strict allowlist for
the trace endpoint.

[CI #55](https://github.com/mburakmmm/pulse/actions/runs/47523709253)
passed all ten jobs for `38d9bedf937c1603cd140bb9f048c304318e7940`.
The QBE and LLVM core suites passed on four platforms. The strict
loopback and live Collector gates also passed.

## OTLP gzip request evidence

With NOX 2.2.126 on macOS ARM64, the HTTP loopback audit decoded gzip
requests with Python's independent gzip reader and compared both signals
byte for byte with the pinned protobuf fixtures. Collector 0.166.0 stored
the expected traces and metrics for both identity and gzip on LLVM and QBE.
Gzip uses the public whole-buffer API. Pulse limits its protobuf input to
4 MiB and checks the configured byte budget before and after compression.

[CI #56](https://github.com/mburakmmm/pulse/actions/runs/47524908992)
passed all ten jobs for `f31184bc5343d4b66709d955605bf9b2d070663c`.
The core suite ran on four platforms. The Linux x64 Collector job also
verified both signals with identity and gzip, and 60 seconds of exporter
outage and recovery on each backend.

## Metric views

On macOS ARM64 with NOX 2.2.126, the view tests passed on LLVM and QBE.
They cover provider configuration snapshots, selector conflicts, attribute
filtering before cardinality routing, drop aggregation and Prometheus output.
Three writers and a concurrent scraper verify that a custom histogram keeps
its bucket boundaries and exact totals while labels are filtered.
An independent protoc 36.2 decode of the view test collection verified
custom bounds, filtered totals and omitted private data. The two backends
produced identical protobuf bytes.

[CI #57](https://github.com/mburakmmm/pulse/actions/runs/47549590915)
passed all ten jobs for `a2a630617f8fdd3eab2be074238374c4c16b95c2`.
The view and concurrency tests ran on LLVM and QBE in the macOS ARM64,
Linux x64, Linux ARM64 and Windows x64 core suites.

## Metric SDK diagnostics

The diagnostic snapshot and concurrency tests passed with NOX 2.2.126
on macOS ARM64 on both backends. The tests verify saturating provider-local
counters, detached read snapshots, rejection of caller-supplied overflow
markers, real overflow points in the Prometheus output, and a diagnostic
read inside a failing exporter. That fixture observed exactly one export
call. The concurrent provider test compares the provider and instrument
overflow counts after all recorders join.

[CI #58](https://github.com/mburakmmm/pulse/actions/runs/47566126892)
passed all ten jobs for `725c72bcf9f5155c921fef0c683585049885aa0b`.
The core suite passed on LLVM and QBE across macOS ARM64, Linux x64,
Linux ARM64 and Windows x64. Prometheus and real Collector conformance
also passed.

## Independent cumulative metric readers

With NOX 2.2.126 on macOS ARM64, both backends verified that independently
timed Prometheus and OTLP snapshots share the provider epoch and preserve
the same counter and histogram totals. The tests cover a late reader,
clock rollback, a failing exporter, a timed-out collection, detached
snapshots and a replacement provider with a new epoch.
Collector 0.166.0 accepted the default wall-clock epoch for LLVM and QBE
in both identity and gzip modes.

[CI #59](https://github.com/mburakmmm/pulse/actions/runs/47567048475)
passed all ten jobs for `0c47e100b7fe51391255069dee4eee5bb9f007bb`,
including both backends on macOS ARM64, Linux x64, Linux ARM64 and Windows x64.

## Independent delta metric readers

With the pinned NOX 2.2.126 on macOS ARM64, both backends passed the
independent checkpoint tests for counters, up/down counters and histograms.
The tests exercise exact interval replay, fresh measurements after a failed
export, terminal partial success, reentrant rejection, signed subtraction
overflow and separate scope and series identities. The cumulative scrape
retains the full counter total and rejects delta collections.

Collector 0.166.0 verified delta temporalities, timestamps, sums and
histogram buckets in its file export for both backends. The conformance
script also checks cumulative identity and gzip requests.

[CI #60](https://github.com/mburakmmm/pulse/actions/runs/47668117394)
passed all ten jobs for `3fab4c351b151cda7f328375aebc4a574d92188e`.
LLVM and QBE passed the core suite on macOS ARM64, Linux x64, Linux ARM64
and Windows x64. The Linux x64 Collector job verified gzip delta export
for both backends alongside the cumulative protobuf fixtures.

## Observable gauge callbacks

With pinned NOX 2.2.126 on macOS ARM64, LLVM and QBE passed registration,
per-reader sampling, re-entry rejection, cancellation cleanup, handle
replacement, provider shutdown, privacy and series-budget tests.
The late-callback test verifies that the cooperative deadline discards
overdue observations and that the next collection recovers.

Collector 0.166.0 verified a signed-integer OTLP Gauge point with a
collection timestamp and without an aggregation temporality or a start
timestamp. This check runs with both cumulative and delta metric readers.

[CI #62](https://github.com/mburakmmm/pulse/actions/runs/47670284983)
passed all ten jobs for `154af13a338493d4eac9d3ac788c8ca2d4a7fc3e`.
The four-platform core matrix, type capability audit, Prometheus gate
and Linux x64 Collector gate passed.

## Observable counters

With pinned NOX 2.2.126 on macOS ARM64, LLVM and QBE passed both
observable sum tests. They cover signed and monotonic totals, absolute
source timestamps, delta checkpoints, timely and delayed resets, invalid
input and attribute redaction. The existing gauge lifecycle tests passed
through the shared callback path.

Collector 0.166.0 verified both observable OTLP Sum points, including
monotonicity, value, source timestamp ordering and aggregation temporality,
for LLVM and QBE. The conformance run exercises cumulative identity, gzip
cumulative and gzip delta export.

[CI #65](https://github.com/mburakmmm/pulse/actions/runs/48777628784)
re-verified the observable sum suite on the NOX 2.9.0 core matrix and
the real Linux x64 Collector.

## Remaining audit work

- System-trusted TLS success and isolated hostname mismatch in the CI matrix.
- Optional gRPC and UDP integration only if Pulse elects to support those exporters.

See [`nox-limitations.md`](nox-limitations.md) for closed historical defects and
the active design limits that remain binding.
