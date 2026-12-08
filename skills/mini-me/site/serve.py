#!/usr/bin/env python3
"""Local mini-me site server — regenerates from data/*.md on each page refresh."""

from __future__ import annotations

import argparse
import importlib
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import generate  # noqa: E402

OUT = generate.OUT
_lock = threading.Lock()


def rebuild() -> None:
    with _lock:
        importlib.reload(generate)
        generate.main()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(OUT), **kwargs)

    def do_GET(self) -> None:
        path = unquote(urlparse(self.path).path)
        # Rebuild on HTML navigations / refresh (not every CSS/asset hit).
        if path == "/" or path.endswith(".html") or path == "":
            try:
                rebuild()
            except Exception as exc:  # noqa: BLE001 — show in response
                body = f"Rebuild failed:\n{exc}\n".encode()
                self.send_response(500)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), fmt % args))


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve mini-me site; rebuild on refresh")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    rebuild()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"mini-me site → {url}")
    print("Refresh any page to regenerate from data/*.md. Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()


if __name__ == "__main__":
    main()
