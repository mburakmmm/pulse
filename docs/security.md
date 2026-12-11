# Security and privacy baseline

Pulse exports bounded metrics and traces. Applications own their
listeners and choose OTLP destinations.

## Default-deny data policy

Pulse must not capture request/response bodies, Authorization or Cookie headers, API keys, passwords, DSNs, SQL bind values, result rows, raw query strings, user IDs, email addresses, IP addresses, health data or stack arguments by default.

Automatic instrumentation uses allowlists. Redaction, dropping, hashing, masking or truncation occurs before data enters a queue. Hashing personal data is not described as anonymization.

Tracing filters Resource and scope attributes, including metadata supplied
through a direct `Resource` constructor. `record_exception` stores a
predefined type and accepts no raw error message, arguments or stack trace.
Applications supply their own safe values for general-purpose attributes.

## Trust boundaries

- Incoming `traceparent`, `tracestate` and baggage are untrusted and bounded.
- Export endpoints and redirects are SSRF-relevant configuration.
- OTLP headers and endpoint credentials never appear in diagnostics.
- TLS certificate verification is enabled by default; no silent insecure fallback.
- Applications own the Prometheus listener and access control. Configure
  `nox.http.configure(bind_address="127.0.0.1")` before serving local-only metrics.
  Require an explicit bind address and deployment access controls for remote scrapers.
- Prometheus Resource promotion is disabled in `render_metrics()`. The explicit
  `render_metrics_with_resource()` path emits only configured allowlist keys,
  rejects sensitive keys and bounds the allowlist to 32 labels.
- The scrape adapter rejects non-GET methods and request bodies, disables caching,
  bounds configured paths/request targets, emits `nosniff` and returns generic
  renderer failures without internal details.
- Native code has operating-system authority; no NNI is approved without an ADR.

## OTLP endpoint and DNS policy

Treat the configured Collector endpoint and its headers as application
configuration. For a destination influenced by external input, give
`OtlpHttpClient` an `endpoint_allowlist` populated from trusted settings.
Each entry is a complete URL with a canonical IPv4 or bracketed IPv6
literal. Pulse checks the final signal endpoint against the list after
applying endpoint precedence and before any HTTP call. The match covers
the scheme, address, port and path. Use separate allowlists and client
instances for credential sets with different trust boundaries.

The literal-only allowlist keeps DNS names out of externally selected
destinations. With a trusted hostname, NOX resolves DNS during stream
opening. The deploying application owns the DNS trust boundary and
network egress policy for that mode. A fully trusted injected transport
also owns its connection routing. An application can configure a canonical
`connect_ip` on the built-in transport to dial a trusted address and preserve
hostname-based HTTP authority and NOX TLS certificate checks. Treat that
address as trusted configuration and bind the transport to one destination.

Redirects fail permanently. An existing client's endpoint is bound at
construction. Create a new client to change the endpoint or credentials.
Plain HTTP requires explicit opt-in, and custom headers require HTTPS.

## Required malicious-input coverage

- Malformed and oversized trace headers and baggage.
- High-cardinality labels before allocation.
- Poisoned resource attributes and invalid UTF-8.
- Redirects, bad TLS, timeouts, retry storms and partial OTLP success.
- Concurrent flush/shutdown and slow exporters.
- Synthetic credential sentinels across spans, metrics, payloads and diagnostics.

## Reporting rule

Never put real credentials, production payloads or customer telemetry in tests, issues, logs or screenshots. Use obvious synthetic sentinels and verify that they do not cross the intended boundary.

