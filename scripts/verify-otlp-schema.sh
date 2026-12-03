#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root/fixtures/otlp/schema"
export LC_ALL=C

diff -u <(awk '{print $2}' SHA256SUMS | sort) <(find opentelemetry -type f -name '*.proto' -print | sort)
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c SHA256SUMS
else
  shasum -a 256 -c SHA256SUMS
fi
