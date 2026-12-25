"""Loopback demo. Serves only generated examples, never accepts health records."""
import hashlib
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

from model import FEATURES, ROOT, approved, cohort, predict


def load():
    raw = (ROOT / "model.json").read_bytes()
    report = json.loads((ROOT / "report.json").read_text())
    if hashlib.sha256(raw).hexdigest() != report["model_sha256"]:
        raise ValueError("Model checksum mismatch")
    data = json.loads(raw)
    if data["features"] != list(FEATURES) or not approved(report["metrics"]):
        raise ValueError("Model rejected")
    return data["weights"]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Avoid storing request paths.

    def do_GET(self):
        path = urlsplit(self.path).path
        mime = "application/json"
        if path == "/health":
            body = '{"ready":true}'
        elif path == "/demo":
            self.server.count += 1
            _, x, _ = next(self.server.samples)
            body = json.dumps({"synthetic": True,
                               "score": round(predict(self.server.weights, x), 6)})
        elif path == "/metrics":
            mime = "text/plain; version=0.0.4"
            body = f"# TYPE synthetic_scores_total counter\nsynthetic_scores_total {self.server.count}\n"
        else:
            self.send_error(404)
            return
        encoded = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def make_server(host="127.0.0.1", port=8080):
    weights = load()
    server = HTTPServer((host, port), Handler)
    server.weights = weights
    from itertools import cycle
    server.samples = cycle(cohort(2026))
    server.count = 0
    return server


if __name__ == "__main__":
    import os
    with make_server(os.getenv("BIND", "127.0.0.1")) as service:
        service.serve_forever()
