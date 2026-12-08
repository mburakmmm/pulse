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
from contextlib import contextmanager
from collections.abc import Iterator
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.166.0"
SERVICE = "pulse-collector-example"
SCOPE = "pulse.collector.example"
CONFIG = ROOT / "tests" / "fixtures" / "otlp_collector.yml"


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


def verify_metrics(path: Path, temporality: str) -> None:
    metrics = collector_items(path, "resourceMetrics", "scopeMetrics", "metrics")
    by_name = {metric["name"]: metric for metric in metrics}
    expected_temporality = 1 if temporality == "delta" else 2
    require(len(metrics) == 6, "Collector must receive exactly six metrics")
    for name, monotonic, total in [
        ("operations", True, 1),
        ("active", False, 0),
        ("observed.operations", True, 1),
        ("observed.active", False, 0),
    ]:
        metric = by_name[f"pulse.example.{name}"]
        require(metric["unit"] == "1", "metric count unit differs")
        aggregate = metric["sum"]
        require(aggregate["aggregationTemporality"] == expected_temporality, "sum temporality differs")
        require(aggregate.get("isMonotonic", False) is monotonic, "metric monotonicity differs")
        point = verify_point(aggregate)
        require(int(point["asInt"]) == total, "Collector integer sum differs")
        if temporality == "delta":
            require(int(point["startTimeUnixNano"]) < int(point["timeUnixNano"]), "delta interval is empty")
    duration = by_name["pulse.example.duration"]
    require(duration["unit"] == "ms", "duration unit differs")
    histogram = duration["histogram"]
    require(histogram["aggregationTemporality"] == expected_temporality, "histogram temporality differs")
    point = verify_point(histogram)
    buckets = [int(count) for count in point["bucketCounts"]]
    bounds = point["explicitBounds"]
    require(int(point["count"]) == sum(buckets) == 1, "histogram count differs")
    require(len(buckets) == len(bounds) + 1, "histogram bucket shape differs")
    measured = point["sum"]
    require(math.isfinite(measured) and measured >= 0, "sampled duration differs")
    if temporality == "delta":
        require("min" not in point and "max" not in point, "delta contains cumulative extrema")
        require(int(point["startTimeUnixNano"]) < int(point["timeUnixNano"]), "delta interval is empty")
    else:
        require(point["min"] == point["max"] == measured, "cumulative duration differs")
    bucket = next((i for i, bound in enumerate(bounds) if measured <= bound), len(bounds))
    require(buckets[bucket] == 1, "histogram sample is in the wrong bucket")
    elapsed = by_name["pulse.example.elapsed"]
    require(elapsed["unit"] == "ms", "gauge unit differs")
    gauge = elapsed["gauge"]
    require("aggregationTemporality" not in gauge, "gauge must not declare temporality")
    gauge_point, = gauge["dataPoints"]
    require("startTimeUnixNano" not in gauge_point and int(gauge_point["timeUnixNano"]) > 0, "invalid gauge point timestamp")
    require(int(gauge_point["asInt"]) >= 0, "gauge value is negative")
    require(attributes(gauge_point["attributes"]) == {"operation": {"stringValue": "collector-demo"}}, "gauge attributes differ")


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


def stop_process(process: subprocess.Popen) -> int:
    if process.poll() is None:
        process.terminate()
    try:
        return process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)
        raise


def build_probe(compiler: str, backend: str, source: str, binary: Path) -> None:
    subprocess.run(
        [compiler, "build", "--backend", backend, "-o", str(binary), source],
        cwd=ROOT, check=True, timeout=90,
    )


def collector_env(stage: Path, port: int) -> dict[str, str]:
    return dict(
        os.environ, PULSE_COLLECTOR_PORT=str(port), PULSE_COLLECTOR_TRACE_FILE=str(stage / "traces.jsonl"),
        PULSE_COLLECTOR_METRIC_FILE=str(stage / "metrics.jsonl"), PULSE_OTLP_ENDPOINT=f"http://127.0.0.1:{port}",
        NO_PROXY="127.0.0.1", no_proxy="127.0.0.1",
    )


@contextmanager
def running_collector(collector: str, env: dict[str, str], log: Path) -> Iterator[None]:
    try:
        with log.open("w", encoding="utf-8") as output:
            process = subprocess.Popen([collector, "--config", str(CONFIG)], env=env, stdout=output, stderr=subprocess.STDOUT)
            try:
                await_listener(process, int(env["PULSE_COLLECTOR_PORT"]))
                yield
            finally:
                exit_code = stop_process(process)
        require(exit_code == 0, "Collector shutdown failed")
    except Exception:
        print(log.read_text(encoding="utf-8", errors="replace")[-4000:])
        raise


def run_backend(collector: str, compiler: str, backend: str, stage: Path) -> None:
    stage.mkdir()
    binary = stage / "pulse-otlp-example"
    build_probe(compiler, backend, "examples/otlp_collector.nox", binary)
    for compression, temporality in (("identity", "cumulative"), ("gzip", "cumulative"), ("gzip", "delta")):
        capture = stage / f"{compression}-{temporality}"
        capture.mkdir()
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            env = collector_env(capture, reservation.getsockname()[1])
        env["PULSE_OTLP_COMPRESSION"] = compression
        env["PULSE_OTLP_METRIC_TEMPORALITY"] = temporality
        with running_collector(collector, env, capture / "collector.log"):
            subprocess.run([str(binary)], env=env, check=True, timeout=20)
        verify_spans(capture / "traces.jsonl")
        verify_metrics(capture / "metrics.jsonl", temporality)
        print(
            f"pulse Collector conformance: collector={VERSION} backend={backend} "
            f"traces=pass metrics=pass compression={compression} temporality={temporality}",
            flush=True,
        )


def await_outage(process: subprocess.Popen, marker: Path) -> None:
    started = time.monotonic()
    deadline = started + 85
    while time.monotonic() < deadline and process.poll() is None:
        if marker.exists():
            # The probe independently measures the outage with its monotonic clock.
            require(time.monotonic() - started >= 59.5, "outage ended before 60 seconds")
            return
        time.sleep(0.1)
    raise RuntimeError("outage probe did not finish its bounded retries and shutdown")


def verify_recovery(path: Path) -> None:
    recovered, = collector_items(path, "resourceSpans", "scopeSpans", "spans")
    require(recovered["name"] == "pulse.outage.recovered", "Collector received an unexpected span after recovery")
    require(
        attributes(recovered["attributes"]) == {"operation": {"stringValue": "pulse.outage.recovered"}},
        "recovered span contains unexpected attributes",
    )
    require(recovered["droppedAttributesCount"] == 2, "recovered span did not report both private attributes dropped")
    output = path.read_text(encoding="utf-8")
    for marker in ("pulse-outage-private-credential", "pulse-outage-private-body"):
        require(marker not in output, "private data reached the Collector file exporter")


def run_outage(collector: str, compiler: str, backend: str, stage: Path) -> None:
    stage.mkdir()
    binary = stage / "pulse-otlp-outage"
    build_probe(compiler, backend, "tests/integration/otlp_collector_outage.nox", binary)
    ready, recover = stage / "outage-ready", stage / "collector-ready"
    log = stage / "probe.log"
    with log.open("w", encoding="utf-8") as output:
        with socket.socket() as reservation:
            # Reserve the endpoint without accepting connections during the outage.
            reservation.bind(("127.0.0.1", 0))
            env = collector_env(stage, reservation.getsockname()[1])
            env.update(PULSE_OUTAGE_READY=str(ready), PULSE_OUTAGE_RECOVER=str(recover))
            process = subprocess.Popen([str(binary)], env=env, stdout=output, stderr=subprocess.STDOUT)
            try:
                await_outage(process, ready)
                reservation.close()
                with running_collector(collector, env, stage / "collector.log"):
                    recover.touch()
                    require(process.wait(timeout=20) == 0, "outage probe failed after Collector recovery")
                verify_recovery(stage / "traces.jsonl")
            except Exception:
                print(log.read_text(encoding="utf-8", errors="replace")[-4000:])
                raise
            finally:
                stop_process(process)
    print(log.read_text(encoding="utf-8").strip(), flush=True)
    print(f"pulse Collector outage: backend={backend} outage=60s bounded-retry=pass recovery=pass privacy=pass", flush=True)


def main() -> None:
    collector = os.environ.get("OTELCOL", "otelcol")
    compiler = os.environ.get("NOXC", "noxc")
    version = subprocess.check_output([collector, "--version"], text=True, timeout=10).strip()
    require(version == f"otelcol version {VERSION}", f"Expected Collector {VERSION}, got {version}")
    with tempfile.TemporaryDirectory(prefix="pulse-otelcol-") as directory:
        for backend in ("llvm", "qbe"):
            run_backend(collector, compiler, backend, Path(directory) / backend)
            run_outage(collector, compiler, backend, Path(directory) / f"{backend}-outage")


if __name__ == "__main__":
    main()
