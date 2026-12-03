#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

bash scripts/check-import-boundaries.sh
bash scripts/check-private-abi.sh
bash scripts/verify-otlp-schema.sh

for backend in llvm qbe; do
  bash scripts/run-smoke.sh "$backend"
  bash scripts/run-nox-framework-regressions.sh "$backend"
  bash scripts/run-phase1-tests.sh "$backend"
  bash scripts/run-phase2-tests.sh "$backend"
  bash scripts/run-phase3-tests.sh "$backend"
  "${NOXC:-noxc}" test --backend "$backend" tests/conformance/otlp_trace_test.nox
  "${NOXC:-noxc}" test --backend "$backend" tests/conformance/otlp_metrics_test.nox
  NOX_POOL_WORKERS=4 "${NOXC:-noxc}" test --backend "$backend" tests/concurrency/trace_context_isolation_test.nox
  NOX_POOL_WORKERS=4 "${NOXC:-noxc}" test --backend "$backend" tests/concurrency/span_worker_test.nox
  bash scripts/run-trace-propagation-integration.sh "$backend"
  bash scripts/run-examples.sh "$backend"
done

bash scripts/verify-package-import.sh

printf 'pulse core CI: LLVM=pass QBE=pass phase3-renderer=pass trace-propagation=pass package-import=pass\n'
