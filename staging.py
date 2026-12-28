"""Disposable, loopback-only canary. Tokens and state expire with the process."""

import json
import secrets
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from review import decision, evaluate, examples, fingerprint


class Stage:
    def __init__(self, report, now=time.monotonic):
        self.report = report
        self.now = now
        self.tokens = {
            secrets.token_urlsafe(32): user for user in (report["owner"], "reviewer-b")
        }
        self.grant = None

    def modify(self, token, action, key):
        user = self.tokens.get(token)
        if not user:
            return 401
        if user == self.report["owner"]:
            return 403
        if key != fingerprint(self.report):
            return 409
        if action == "withdraw":
            self.grant = None
            return 200
        if action != "approve":
            return 400
        event = dict(decision(self.report, action), reviewer=user)
        if evaluate(self.report, [event], {"reviewer-b"})["state"] != "ALLOW_CANARY":
            return 422
        self.grant = (key, self.now() + 60)
        return 200

    def active(self):
        if self.grant:
            key, expiry = self.grant
            if self.now() < expiry and key == fingerprint(self.report):
                return self.report["candidate"]
            self.grant = None
        return "stable"


def probe():
    stage = Stage(examples()[1])
    owner, reviewer = stage.tokens

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(stage.active().encode())

        def do_POST(self):
            header = self.headers.get("Authorization", "")
            token = header[7:] if header.startswith("Bearer ") else ""
            code = stage.modify(token, self.path[1:], self.headers.get("If-Match"))
            self.send_response(code)
            self.end_headers()

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:

            def call(token, action):
                client = HTTPConnection(*server.server_address, timeout=3)
                try:
                    client.request(
                        "POST" if action else "GET",
                        "/" + action,
                        headers={
                            "Authorization": "Bearer " + token,
                            "If-Match": fingerprint(stage.report),
                        },
                    )
                    response = client.getresponse()
                    return response.status if action else response.read().decode()
                finally:
                    client.close()

            return [
                call("", ""),
                call("", "approve"),
                call(owner, "approve"),
                call(reviewer, "approve"),
                call("", ""),
                call(reviewer, "withdraw"),
                call("", ""),
            ]
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    print(json.dumps(probe()))
