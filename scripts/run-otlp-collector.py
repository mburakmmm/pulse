#!/usr/bin/env python3
"""Run Pulse against the pinned Collector and verify the Collector's JSON output."""

from __future__ import annotations

import json
import math
import os
import re
import socket
import subprocess
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.166.0"
SERVICE = "pulse-collector-example"
SCOPE = "pulse.collector.example"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def attributes(entries: list[dict]) -> dict:
    return {entry["key"]: entry["value"] for entry in entries}


def collector_items(path: Path, group: str, scope_group: str, field: str) -> list[dict]:
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        for resource in json.loads(line)[group]:
            require(
                attributes(resource["resource"]["attributes"])["service.name"] == {"stringValue": SERVICE},
                "Collector resource service.name differs from the example",
            )
            for group_entry in resource[scope_group]:
                require(group_entry["scope"]["name"] == SCOPE, "Collector scope name differs")
                require(group_entry["scope"]["version"] == "0.2.0", "Collector scope version differs")
                items.extend(group_entry[field])
    return items


def verify_spans(path: Path) -> None:
    spans = collector_items(path, "resourceSpans", "scopeSpans", "spans")
    by_name = {span["name"]: span for span in spans}
    require(len(spans) == 2, "Collector must receive exactly two spans")
    root = by_name["pulse.example.operation"]
    child = by_name["pulse.example.measure"]
    require(root["kind"] == 2 and child["kind"] == 1, "Collector span kinds differ")
    trace_id = root["traceId"]
    require(re.fullmatch(r"[0-9a-f]{32}", trace_id) is not None and int(trace_id, 16) != 0, "invalid Collector trace ID")
    require(child["traceId"] == root["traceId"], "child belongs to a different trace")
    for span in spans:
        span_id = span["spanId"]
        require(re.fullmatch(r"[0-9a-f]{16}", span_id) is not None and int(span_id, 16) != 0, "invalid Collector span ID")
        require(0 < int(span["startTimeUnixNano"]) <= int(span["endTimeUnixNano"]), "invalid Collector span timestamps")
    require(not root.get("parentSpanId"), "root has an unexpected parent")
    require(child["spanId"] != root["spanId"] and child["parentSpanId"] == root["spanId"], "wrong Collector parent span ID")
    require(
        int(root["startTimeUnixNano"]) <= int(child["startTimeUnixNano"])
        <= int(child["endTimeUnixNano"]) <= int(root["endTimeUnixNano"]),
        "child span timestamps are outside the parent span",
    )
    require(attributes(child["attributes"])["operation"] == {"stringValue": "collector-demo"}, "span attribute differs")
    require([event["name"] for event in child["events"]] == ["operation.completed"], "span event differs")


def verify_metrics(path: Path) -> None:
    metrics = collector_items(path, "resourceMetrics", "scopeMetrics", "metrics")
    by_name = {metric["name"]: metric for metric in metrics}
    require(len(metrics) == 3, "Collector must receive exactly three metrics")
    for name, monotonic, total in [("operations", True, 1), ("active", False, 0)]:
        metric = by_name[f"pulse.example.{name}"]
        require(metric["unit"] == "1", "metric count unit differs")
        aggregate = metric["sum"]
        require(aggregate["aggregationTemporality"] == 2, "sum temporality is not cumulative")
        require(aggregate.get("isMonotonic", False) is monotonic, "metric monotonicity differs")
        point = verify_point(aggregate)
        require(int(point["asInt"]) == total, "Collector integer sum differs")
    duration = by_name["pulse.example.duration"]
    require(duration["unit"] == "ms", "duration unit differs")
    histogram = duration["histogram"]
    require(histogram["aggregationTemporality"] == 2, "histogram temporality is not cumulative")
    point = verify_point(histogram)
    buckets = [int(count) for count in point["bucketCounts"]]
    bounds = point["explicitBounds"]
    require(int(point["count"]) == sum(buckets) == 1, "histogram count differs")
    require(len(buckets) == len(bounds) + 1, "histogram bucket shape differs")
    measured = point["sum"]
    require(math.isfinite(measured) and measured >= 0 and point["min"] == point["max"] == measured, "sampled duration differs")
    bucket = next((i for i, bound in enumerate(bounds) if measured <= bound), len(bounds))
    require(buckets[bucket] == 1, "histogram sample is in the wrong bucket")


def verify_point(aggregate: dict) -> dict:
    point, = aggregate["dataPoints"]
    require(0 < int(point["startTimeUnixNano"]) <= int(point["timeUnixNano"]), "invalid Collector metric timestamps")
    require(attributes(point["attributes"]) == {"operation": {"stringValue": "collector-demo"}}, "metric attributes differ")
    return point


def await_listener(process: subprocess.Popen, port: int) -> None:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and process.poll() is None:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("Collector did not start its loopback receiver")


def stop_collector(process: subprocess.Popen) -> int:
    if process.poll() is None:
        process.terminate()
    try:
        return process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)
        raise


def run_backend(collector: str, compiler: str, backend: str, stage: Path) -> None:
    stage.mkdir()
    binary = stage / "pulse-otlp-example"
    subprocess.run(
        [compiler, "build", "--backend", backend, "-o", str(binary), "examples/otlp_collector.nox"],
        cwd=ROOT, check=True, timeout=90,
    )
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    trace_file, metric_file = stage / "traces.jsonl", stage / "metrics.jsonl"
    env = dict(
        os.environ, PULSE_COLLECTOR_PORT=str(port), PULSE_COLLECTOR_TRACE_FILE=str(trace_file),
        PULSE_COLLECTOR_METRIC_FILE=str(metric_file), PULSE_OTLP_ENDPOINT=f"http://127.0.0.1:{port}",
        NO_PROXY="127.0.0.1", no_proxy="127.0.0.1",
    )
    log = stage / "collector.log"
    config = ROOT / "tests" / "fixtures" / "otlp_collector.yml"
    try:
        with log.open("w", encoding="utf-8") as output:
            process = subprocess.Popen([collector, "--config", str(config)], env=env, stdout=output, stderr=subprocess.STDOUT)
            try:
                await_listener(process, port)
                subprocess.run([str(binary)], env=env, check=True, timeout=20)
            finally:
                exit_code = stop_collector(process)
        require(exit_code == 0, "Collector shutdown failed")
        verify_spans(trace_file)
        verify_metrics(metric_file)
    except Exception:
        print(log.read_text(encoding="utf-8", errors="replace")[-4000:])
        raise
    print(f"pulse Collector conformance: collector={VERSION} backend={backend} traces=pass metrics=pass", flush=True)


def main() -> None:
    collector = os.environ.get("OTELCOL", "otelcol")
    compiler = os.environ.get("NOXC", "noxc")
    version = subprocess.check_output([collector, "--version"], text=True, timeout=10).strip()
    require(version == f"otelcol version {VERSION}", f"Expected Collector {VERSION}, got {version}")
    with tempfile.TemporaryDirectory(prefix="pulse-otelcol-") as directory:
        for backend in ("llvm", "qbe"):
            run_backend(collector, compiler, backend, Path(directory) / backend)


if __name__ == "__main__":
    main()
