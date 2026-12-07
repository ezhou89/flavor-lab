"""Hosted HTTP wrapper for the Flavor MCP tools (stdlib only, no deps).

ChatGPT has no native MCP support. This tiny server exposes the same
tools as plain JSON-over-HTTP so the OpenAPI spec in ../openapi/ can be
imported as a GPT Action against a deployed instance.

Deploy anywhere Python runs (Railway, Fly.io, any VPS):

    python3 hosted/app.py            # listens on $PORT or 8000

Endpoints (POST, JSON body, JSON response):
    /health, /pairing, /top-pairings, /surprise-pairing, /breakdown,
    /gaps, /coffee/matrix, /coffee/roast-ladder, /coffee/extraction-ladder,
    /coffee/species-contrast, /coffee/mocha-pairing, /coffee/pairing

Data comes from the same shipped bundles as the MCP server
(src/flavor_mcp/data/); nothing here is mocked. Set FLAVOR_MCP_DATA_DIR
to point at a different data directory.
"""
from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from flavor_mcp.data import Store  # noqa: E402

STORE = Store()


def _pairing(body):
    a = STORE.resolve(body["ingredient_a"])
    b = STORE.resolve(body["ingredient_b"])
    if a is None:
        return {"error": f"Unmapped — no FlavorDB entity for {body['ingredient_a']!r}"}
    if b is None:
        return {"error": f"Unmapped — no FlavorDB entity for {body['ingredient_b']!r}"}
    return STORE.pairing(a[0], b[0])


def _top_pairings(body):
    r = STORE.resolve(body["ingredient"])
    if r is None:
        return {"error": f"Unmapped — no FlavorDB entity for {body['ingredient']!r}"}
    return STORE.top_pairings(r[0], max(1, min(int(body.get("n", 10)), 50)))


def _coffee_pairing(body):
    return STORE.coffee_pairing(body["ingredient"])


ROUTES = {
    ("POST", "/pairing"): _pairing,
    ("POST", "/top-pairings"): _top_pairings,
    ("POST", "/surprise-pairing"): lambda b: STORE.surprise_pairing(b.get("seed")),
    ("POST", "/breakdown"): lambda b: STORE.breakdown(
        b["ingredients"], float(b.get("servings", 1))),
    ("POST", "/gaps"): lambda b: STORE.gaps(max(1, min(int(b.get("limit", 20)), 100))),
    ("POST", "/coffee/matrix"): lambda b: {
        "matrix": STORE.coffee["matrix"], "db_counts": STORE.coffee["db_counts"],
        "gate": STORE.coffee["gate"]},
    ("POST", "/coffee/roast-ladder"): lambda b: STORE.coffee["tests"]["roast_ladder"],
    ("POST", "/coffee/extraction-ladder"): lambda b: STORE.coffee["tests"]["extraction_ladder"],
    ("POST", "/coffee/species-contrast"): lambda b: STORE.coffee["tests"]["species_contrast"],
    ("POST", "/coffee/mocha-pairing"): lambda b: {
        "mocha": STORE.coffee_pairing("Cocoa"),
        "context": {
            "coffee_tea": STORE.coffee_pairing("Tea"),
            "coffee_peanut": STORE.coffee_pairing("Peanut"),
            "coffee_tomato": STORE.coffee_pairing("Tomato"),
        },
        "from_matrix": STORE.coffee["tests"]["mocha_pairing"]},
    ("POST", "/coffee/pairing"): _coffee_pairing,
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep stdout clean
        pass

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/health"):
            self._send(200, {"status": "ok", "server": "flavor-mcp-http",
                             "tools": sorted({p for _, p in ROUTES})})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        handler = ROUTES.get(("POST", self.path.rstrip("/")))
        if handler is None:
            self._send(404, {"error": f"no such endpoint: {self.path}"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, OSError) as e:
            self._send(400, {"error": f"bad JSON body: {e}"})
            return
        try:
            self._send(200, handler(body))
        except (ValueError, TypeError, KeyError) as e:
            self._send(400, {"error": str(e)})


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"flavor-mcp HTTP wrapper on :{port} (data: {STORE.dir})")
    server.serve_forever()


if __name__ == "__main__":
    main()
