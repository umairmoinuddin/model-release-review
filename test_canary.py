import unittest
from itertools import product
from canary.service import infer, policy, valid


class Canary(unittest.TestCase):
    def test_policy_parity(self):
        self.assertEqual(
            sum(
                infer(a, b, c) != policy(a, b, c)
                for a, b, c in product(range(61), range(61), range(2))
                if a % 5 or b % 5
            ),
            314,
        )

    def test_validation(self):
        self.assertTrue(valid([0, 15, 0]))
        for x in [[1, 0, True], [1.0, 5, 0], [1, 2, 3], [80, 8, 0], {}, []]:
            self.assertFalse(valid(x))
