#!/usr/bin/env python3
"""Loopback-only HTTP fixture for the NOX client capability audit."""

from __future__ import annotations

import gzip
import io
import socketserver
import ssl
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class LoopbackHTTPServer(ThreadingHTTPServer):
    def server_bind(self) -> None:
        socketserver.TCPServer.server_bind(self)
        self.server_name = "127.0.0.1"
        self.server_port = self.server_address[1]


class CapabilityHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        return

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        return self.rfile.read(length)

    def _send(self, status: int, body: bytes, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def _otlp_stream(
        self, status: int, length: int, parts: tuple[tuple[bytes, float], ...], encoding: str | None = None
    ) -> None:
        self._read_body()
        self.send_response(status)
        self.send_header("Content-Type", "application/x-protobuf")
        self.send_header("Content-Length", str(length))
        if encoding:
            self.send_header("Content-Encoding", encoding)
        self.end_headers()
        for part, delay in parts:
            if delay:
                time.sleep(delay)
            try:
                self.wfile.write(part)
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return

    def do_POST(self) -> None:
        if self.path == "/otlp-throttled":
            self._read_body()
            self._send(429, b"", {"Retry-After": "2"})
            return
        if self.path == "/otlp-duplicate-retry":
            self._read_body()
            self.send_response(429)
            self.send_header("Retry-After", "1")
            self.send_header("Retry-After", "2")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/otlp-pinned-address":
            self._read_body()
            expected_host = f"pulse-collector.invalid:{self.server.server_port}"
            status = 200 if self.headers.get("Host") == expected_host else 400
            self._send(status, b"", {"Content-Type": "application/x-protobuf"})
            return
        if self.path == "/otlp-fragmented":
            self._otlp_stream(200, 9, ((b"\x12\x02\x00\xff\x0a\x03", 0), (b"\x08\x80", 0.03), (b"\x01", 0.03)))
            return
        if self.path == "/otlp-exact-limit":
            # An unknown length-delimited protobuf field occupying 64 KiB.
            body = b"\x12\xfc\xff\x03" + b"\xff" * 65532
            self._otlp_stream(200, len(body), ((body, 0),))
            return
        if self.path == "/otlp-oversized":
            self._otlp_stream(200, 131072, ((b"A" * 65537, 0), (b"A" * 65535, 2)))
            return
        if self.path == "/otlp-oversized-gzip":
            body = gzip.compress(b"A" * 65537)
            self._otlp_stream(200, len(body), ((body, 0),), "gzip")
            return
        if self.path == "/otlp-trickle":
            self._otlp_stream(200, 60, ((b"\x10", 0.0),) + ((b"\x01", 0.035), (b"\x10", 0.035)) * 29 + ((b"\x01", 0.035),))
            return
        if self.path == "/otlp-slow-error":
            self._otlp_stream(503, 1, ((b"A", 2),))
            return
        if self.path in ("/v1/traces", "/v1/metrics", "/gzip/v1/traces", "/gzip/v1/metrics"):
            signal = self.path.rsplit("/", 1)[1]
            expected = (Path(__file__).resolve().parents[2] / "fixtures" / "otlp" / f"{signal}.pb").read_bytes()
            body = self._read_body()
            coding = self.headers.get("Content-Encoding")
            if self.path.startswith("/gzip/") and coding == "gzip":
                try:
                    with gzip.GzipFile(fileobj=io.BytesIO(body)) as compressed:
                        body = compressed.read(len(expected) + 1)
                except (OSError, EOFError):
                    self._send(400, b"")
                    return
            matches = (
                body == expected
                and coding == ("gzip" if self.path.startswith("/gzip/") else None)
                and self.headers.get("Content-Type") == "application/x-protobuf"
                and self.headers.get("Accept") == "application/x-protobuf"
            )
            self._send(200 if matches else 400, b"", {"Content-Type": "application/x-protobuf"})
            return
        if self.path == "/otlp-redirect":
            self._read_body()
            self._send(307, b"", {"Location": "/v1/traces"})
            return
        if self.path == "/otlp-slow":
            self._read_body()
            time.sleep(0.25)
            self._send(200, b"", {"Content-Type": "application/x-protobuf"})
            return
        if self.path != "/echo":
            self._send(404, b"not-found")
            return
        body = self._read_body()
        self._send(
            201,
            body,
            {
                "Content-Type": "application/octet-stream",
                "X-Seen-Method": self.command,
                "X-Seen-Probe": self.headers.get("X-Pulse-Probe", ""),
            },
        )

    def do_GET(self) -> None:
        if self.path == "/binary":
            self._send(200, bytes((65, 0, 255, 66)), {"Content-Type": "application/octet-stream"})
        elif self.path == "/redirect":
            self._send(302, b"redirect-not-followed", {"Location": "/final"})
        elif self.path == "/final":
            self._send(200, b"redirect-followed")
        elif self.path == "/status":
            self._send(503, b"temporarily-unavailable", {"Retry-After": "1"})
        elif self.path == "/gzip":
            self._send(200, gzip.compress(b"gzip-decoded"), {"Content-Encoding": "gzip"})
        elif self.path == "/slow":
            time.sleep(0.25)
            self._send(200, b"too-late")
        else:
            self._send(404, b"not-found")


def main() -> None:
    if len(sys.argv) not in (2, 4):
        raise SystemExit("usage: http_capability_server.py <port-file> [<certificate> <private-key>]")
    server = LoopbackHTTPServer(("127.0.0.1", 0), CapabilityHandler)
    if len(sys.argv) == 4:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(sys.argv[2], sys.argv[3])
        server.socket = context.wrap_socket(server.socket, server_side=True)
    Path(sys.argv[1]).write_text(str(server.server_port), encoding="ascii")
    server.serve_forever(poll_interval=0.05)


if __name__ == "__main__":
    main()
