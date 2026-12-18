import random
import unittest

from .. import puzzles


class TestPuzzles(unittest.TestCase):
    def test_pumphouse_code(self) -> None:
        code = puzzles.get_pumphouse_code(random.Random())
        self.assertEqual(len(code), 4)
        for c in code:
            self.assertIn(c, [-90, 0, 90, 180])
        self.assertNotEqual(code, [180, 0, 0, 90])
