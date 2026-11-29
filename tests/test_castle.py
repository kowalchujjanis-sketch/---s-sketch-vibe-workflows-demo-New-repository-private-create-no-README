import io
import os
import tempfile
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
        with self.assertRaises(ValueError):
            castle.Castle(401, 1)

    def test_seed_validation(self):
        with self.assertRaises(ValueError):
            castle.Castle(31, -1)
        with self.assertRaises(ValueError):
            castle.Castle(31, 2**32)

    def test_put_bounds_check(self):
        c = castle.Castle(31, 1)
        with self.assertRaises(ValueError):
            c._put(31, 0, "x")
        with self.assertRaises(ValueError):
            c._put(0, -1, "x")
        c._put(0, 0, "x")
        self.assertEqual(c.grid[0][0], "x")

    def test_write_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "map.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("original")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = castle.main(["--seed", "1", "--out", path])
            self.assertEqual(rc, 1)
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "original")
            with redirect_stdout(io.StringIO()):
                rc = castle.main(["--seed", "1", "--out", path, "--force"])
            self.assertEqual(rc, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertNotEqual(fh.read(), "original")

    def test_write_bad_directory(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = castle.main(["--seed", "1", "--out", "/nonexistent-dir/map.txt"])
        self.assertEqual(rc, 1)

    def test_style_validation(self):
        with self.assertRaises(ValueError):
            castle.Castle(31, 1, "fortress")

    def test_styles_differ(self):
        maps = {
            style: castle.Castle(41, 5, style).build().render()
            for style in castle.STYLES
        }
        self.assertEqual(len(set(maps.values())), len(castle.STYLES))
        self.assertNotIn(castle.TILES["moat"], maps["motte"])
        self.assertIn(castle.TILES["mound"], maps["motte"])
        self.assertIn(castle.TILES["keep"], maps["standard"])

    def test_starfort_has_bastions(self):
        standard = castle.Castle(41, 5, "standard").build()
        starfort = castle.Castle(41, 5, "starfort").build()
        self.assertGreater(
            len(starfort.features["towers"]), len(standard.features["towers"])
        )
        self.assertIn([4, 4], starfort.features["towers"])
        self.assertIn([36, 36], starfort.features["towers"])

    def test_courtyard_buildings(self):
        rendered = castle.Castle(41, 5, "standard").build().render()
        self.assertIn(castle.TILES["hall"], rendered)
        self.assertIn(castle.TILES["stable"], rendered)
        motte = castle.Castle(41, 5, "motte").build().render()
        self.assertIn(castle.TILES["hall"], motte)

    def test_svg_export(self):
        c = castle.Castle(31, 9, "concentric").build()
        svg = c.to_svg()
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertGreater(svg.count("<rect"), 100)
        self.assertIn('#4a7fb5', svg)

    def test_svg_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "castle.svg")
            with redirect_stdout(io.StringIO()):
                rc = castle.main(["--seed", "2", "--svg", path, "--quiet"])
            self.assertEqual(rc, 0)
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
            self.assertIn("<svg", content)
            self.assertIn("</svg>", content)

    def test_svg3d_export(self):
        c = castle.Castle(31, 9, "standard").build()
        svg = c.to_svg_3d("Test Label")
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertGreater(svg.count("<polygon"), 500)
        self.assertIn("Test Label", svg)
        self.assertNotIn("<script", svg)

    def test_svg3d_label_escaping(self):
        c = castle.Castle(31, 9, "motte").build()
        svg = c.to_svg_3d("<b>&amp;</b>")
        self.assertIn("&lt;b&gt;&amp;amp;&lt;/b&gt;", svg)

    def test_svg3d_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "castle3d.svg")
            with redirect_stdout(io.StringIO()):
                rc = castle.main(["--seed", "4", "--svg3d", path, "--quiet"])
            self.assertEqual(rc, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("<polygon", fh.read())

    def test_quiet_suppresses_stdout(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = castle.main(["--seed", "3", "--size", "25", "--quiet"])
        self.assertEqual(rc, 0)
        self.assertEqual(buf.getvalue(), "")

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
