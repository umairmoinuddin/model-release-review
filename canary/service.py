"""Ephemeral two-service integration lab. Serve only on an isolated test network."""

import json
import math
import os
import secrets
import time
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

NET = json.loads(Path(__file__).with_name("weights.json").read_text())


def infer(a, b, c):
    w, u, v, t = NET["params"]

    def layer(x, W, B):
        return [
            bias + sum(i * j for i, j in zip(row, x, strict=True))
            for row, bias in zip(W, B, strict=True)
        ]

    hidden = [math.tanh(z) for z in layer([a / 60, b / 60, c], w, u)]
    scores = layer(hidden, v, t)
    return NET["labels"][scores.index(max(scores))]


def policy(a, b, c):
    if a > b:
        return "REVIEW"
    if c:
        return "REVIEW" if b > 15 else "DUPLICATES"
    return "SOURCE" if a > 15 else "REPORT" if b > 15 else "HEALTHY"


def valid(body):
    return (
        type(body) is list
        and len(body) == 3
        and all(type(x) is int and 0 <= x <= 60 for x in body)
        and body[2] <= 1
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.send(200 if self.path == "/health" else 404, {"version": VERSION})

    def do_POST(self):
        start = time.monotonic()
        if self.path != "/route":
            return self.send(404, {})
        auth = self.headers.get("Authorization", "")
        if VERSION == "gateway":
            if not auth.startswith("Bearer "):
                return self.send(401, {})
            try:
                claims = jwt.decode(
                    auth[7:],
                    PUBLIC_KEY,
                    algorithms=["RS256"],
                    audience="routing-lab",
                    issuer=ISSUER,
                    options={"require": ["exp", "sub", "iat", "aud", "iss"]},
                )
            except jwt.InvalidTokenError:
                return self.send(401, {})
            if claims["sub"] != "system:serviceaccount:default:probe":
                return self.send(403, {})
        elif not secrets.compare_digest(auth.encode(), ("Bearer " + KEY).encode()):
            return self.send(401, {})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 128:
                raise ValueError
            m = json.loads(self.rfile.read(size))
            if not valid(m):
                raise ValueError
        except ValueError:
            return self.send(400, {})
        span = uuid4().hex[:16]
        if VERSION == "gateway":
            trace = uuid4().hex
            conn = HTTPConnection("router", 8080, timeout=2)
            try:
                conn.request(
                    "POST",
                    "/route",
                    json.dumps(m),
                    {
                        "traceparent": f"00-{trace}-{span}-01",
                        "Authorization": "Bearer " + DOWNSTREAM,
                    },
                )
                response = conn.getresponse()
                data = json.loads(response.read())
                if (
                    response.status != 200
                    or data.get("trace") != trace
                    or data.get("parent") != span
                ):
                    raise ValueError
                data["gateway_ms"] = round((time.monotonic() - start) * 1000, 3)
                return self.send(200, data)
            except (OSError, HTTPException, ValueError, AttributeError):
                return self.send(503, dict(trace=trace, route="REVIEW"))
            finally:
                conn.close()
        parts = self.headers.get("traceparent", "").split("-")
        if len(parts) != 4:
            return self.send(400, {})
        rule = policy(*m)
        proposal = infer(*m) if VERSION == "neural" else rule
        data = dict(
            version=VERSION,
            trace=parts[1],
            parent=parts[2],
            span=span,
            proposal=proposal,
            route=proposal if proposal == rule else "REVIEW",
            router_ms=round((time.monotonic() - start) * 1000, 3),
        )
        print(json.dumps(data), flush=True)
        self.send(200, data)


if __name__ == "__main__":
    VERSION = Path("/version").read_text().strip()
    KEY = os.environ["SERVICE_KEY"]
    if VERSION == "gateway":
        import jwt

        trusted = json.loads(KEY)
        ISSUER = trusted["issuer"]
        keys = jwt.PyJWKSet.from_dict(trusted["jwks"]).keys
        if len(keys) != 1:
            raise RuntimeError("Expected a fresh single-key lab cluster")
        PUBLIC_KEY = keys[0].key
    DOWNSTREAM = os.environ.get("ROUTER_KEY")
    if (
        not KEY
        or VERSION not in ["gateway", "stable", "neural"]
        or (VERSION == "gateway" and not DOWNSTREAM)
    ):
        raise ValueError
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
