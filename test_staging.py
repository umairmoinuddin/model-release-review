import unittest

from staging import Stage, examples, fingerprint, probe


class Staging(unittest.TestCase):
    def test_rollback(self):
        self.assertEqual(probe(), ["stable", 401, 403, 200, "aliases", 200, "stable"])

    def test_stale(self):
        t = 0
        s = Stage(examples()[1], lambda: t)
        _, reviewer = s.tokens
        key = fingerprint(s.report)
        self.assertEqual(s.modify(reviewer, "approve", key), 200)
        t = 60
        self.assertEqual(s.active(), "stable")
        s.modify(reviewer, "approve", key)
        s.report["candidate"] = "changed"
        self.assertEqual(s.active(), "stable")
        self.assertEqual(s.modify(reviewer, "approve", key), 409)

    def test_veto(self):
        s = Stage(examples()[2])
        _, reviewer = s.tokens
        self.assertEqual(s.modify(reviewer, "approve", fingerprint(s.report)), 422)
