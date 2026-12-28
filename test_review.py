import unittest
from review import evaluate, decision, examples, fingerprint


class Checks(unittest.TestCase):
    def setUp(self):
        self.base, self.r, self.unsafe = examples()
        self.log = [decision(self.r, "approve")]

    def state(self, r):
        return evaluate(r, self.log, {"reviewer-b"})["state"]

    def test_hold(self):
        for r in (self.base, self.unsafe):
            self.log = [decision(r, "approve")]
            self.assertEqual(self.state(r), "HOLD")

    def test_retraction(self):
        self.assertEqual(self.state(self.r), "ALLOW_CANARY")
        self.log.append(decision(self.r, "withdraw"))
        self.assertEqual(self.state(self.r), "WITHDRAWN")

    def test_stale(self):
        self.r["metrics"]["correct"] = 15
        self.assertEqual(self.state(self.r), "PENDING")

    def test_self(self):
        self.r["owner"] = "reviewer-b"
        self.log = [decision(self.r, "approve")]
        with self.assertRaises(ValueError):
            self.state(self.r)

    def test_unknown(self):
        self.log[0]["reviewer"] = "guest"
        with self.assertRaises(ValueError):
            self.state(self.r)

    def test_reject_malformed(self):
        for n in [True, -1, 17, 2.1]:
            self.r["metrics"]["correct"] = n
            with self.assertRaises(ValueError):
                self.state(self.r)

    def test_order(self):
        self.assertEqual(
            fingerprint(self.r), fingerprint(dict(reversed(list(self.r.items()))))
        )
