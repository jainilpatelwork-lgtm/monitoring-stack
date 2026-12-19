"""Expose ping and TCP check results as Prometheus metrics."""
import json
import os
import socket
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def check_tcp(host, port, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check_ping(host, timeout=3):
    try:
        result = subprocess.run(["ping", "-c", "1", host], capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def probe(target):
    """Return (target, is_up, duration_in_seconds)."""
    start = time.perf_counter()
    if target["type"] == "tcp":
        is_up = check_tcp(target["host"], target["port"])
    elif target["type"] == "ping":
        is_up = check_ping(target["host"])
    else:
        raise ValueError(f"Unknown check type: {target['type']}")
    return target, is_up, time.perf_counter() - start


def escape(value):
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def render(results):
    """Format results in the Prometheus text format."""
    up = ["# HELP target_up 1 if the check succeeded, 0 if not.", "# TYPE target_up gauge"]
    duration = [
        "# HELP target_check_duration_seconds Time taken by the check.",
        "# TYPE target_check_duration_seconds gauge",
    ]
    for target, is_up, seconds in results:
        labels = f'name="{escape(target["name"])}",type="{escape(target["type"])}"'
        up.append(f"target_up{{{labels}}} {int(is_up)}")
        duration.append(f"target_check_duration_seconds{{{labels}}} {seconds:.4f}")
    return "\n".join(up + duration) + "\n"


class Handler(BaseHTTPRequestHandler):
    targets = []

    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        with ThreadPoolExecutor(max_workers=10) as pool:
            body = render(pool.map(probe, self.targets)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    with open(os.environ.get("CONFIG", "config.json")) as file:
        Handler.targets = json.load(file)["targets"]
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()


if __name__ == "__main__":
    main()
