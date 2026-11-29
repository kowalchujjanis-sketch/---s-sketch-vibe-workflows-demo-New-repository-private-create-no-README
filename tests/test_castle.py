import io
import unittest
from contextlib import redirect_stdout

import castle


class TestCastle(unittest.TestCase):
    def test_deterministic_seed(self):
        a = castle.Castle(31, 123).build().render()
        b = castle.Castle(31, 123).build().render()
        self.assertEqual(a, b)

    def test_different_seeds_vary(self):
        a = castle.Castle(31, 1).build().render()
        b = castle.Castle(31, 2).build().render()
        self.assertNotEqual(a, b)

    def test_size_validation(self):
        with self.assertRaises(ValueError):
            castle.Castle(20, 1)
        with self.assertRaises(ValueError):
            castle.Castle(22, 1)

    def test_structure(self):
        c = castle.Castle(31, 7).build()
        self.assertTrue(c.features["towers"])
        self.assertEqual(len(c.features["keep"]), 4)
        self.assertEqual(len(c.features["gate"]), 2)
        self.assertIn(castle.TILES["keep"], c.render())
        self.assertIn(castle.TILES["moat"], c.render())
        self.assertIn(castle.TILES["drawbridge"], c.render())

    def test_main_prints_map(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            castle.main(["--seed", "3", "--size", "25"])
        out = buf.getvalue()
        self.assertEqual(len(out.strip().splitlines()), 25)


if __name__ == "__main__":
    unittest.main()
