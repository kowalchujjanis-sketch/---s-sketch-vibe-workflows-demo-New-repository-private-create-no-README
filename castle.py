#!/usr/bin/env python3
"""Procedural castle layout generator.

Generates deterministic castle layouts from a seed: curtain walls, towers,
a gate with drawbridge, a moat, a central keep, and courtyard structures.

Usage:
    python castle.py [--seed SEED] [--size SIZE] [--json FILE] [--out FILE]
                      [--force]
"""

import argparse
import json
import os
import random
import sys
import tempfile

MIN_SIZE = 21
MAX_SIZE = 301
MAX_SEED = 2**32 - 1

TILES = {
    "ground": ".",
    "moat": "~",
    "wall": "#",
    "tower": "O",
    "gate": "=",
    "drawbridge": "-",
    "keep": "K",
    "roof": "^",
    "path": ":",
    "well": "o",
    "tree": "T",
    "banner": "*",
    "mound": "%",
}

SVG_COLORS = {
    "ground": "#7c9a5a",
    "moat": "#4a7fb5",
    "wall": "#8a8a8a",
    "tower": "#6b6b6b",
    "gate": "#a08050",
    "drawbridge": "#b08d57",
    "keep": "#9b7653",
    "roof": "#b04a3a",
    "path": "#cbb994",
    "well": "#5588aa",
    "tree": "#3f7d3f",
    "banner": "#d4b02a",
    "mound": "#a8926a",
}

STYLES = ("standard", "concentric", "motte")

CELL = 10



class Castle:
    def __init__(self, size, seed, style="standard"):
        if size < MIN_SIZE or size > MAX_SIZE or size % 2 == 0:
            raise ValueError(
                f"size must be an odd number between {MIN_SIZE} and {MAX_SIZE}"
            )
        if seed < 0 or seed > MAX_SEED:
            raise ValueError(f"seed must be between 0 and {MAX_SEED}")
        if style not in STYLES:
            raise ValueError(f"style must be one of: {', '.join(STYLES)}")
        self.size = size
        self.seed = seed
        self.style = style
        self.rng = random.Random(seed)
        self.grid = [[TILES["ground"] for _ in range(size)] for _ in range(size)]
        self.features = {"towers": [], "keep": None, "gate": None}

    def _put(self, x, y, tile):
        if not (0 <= x < self.size and 0 <= y < self.size):
            raise ValueError(f"tile ({x}, {y}) outside {self.size}x{self.size} grid")
        self.grid[y][x] = tile

    def _rect(self, x0, y0, x1, y1, tile, filled=False):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if filled or y in (y0, y1) or x in (x0, x1):
                    self._put(x, y, tile)

    def build(self):
        if self.style == "motte":
            self._build_curtain_wall()
            self._build_towers()
            self._build_gate()
            self._build_motte()
            self._build_courtyard()
            return self
        self._build_moat()
        self._build_curtain_wall()
        self._build_towers()
        self._build_gate()
        self._build_keep()
        if self.style == "concentric":
            self._build_inner_wall()
        self._build_courtyard()
        return self


    def _build_moat(self):
        m = 1
        w = self.size - 2
        self._rect(m, m, w, w, TILES["moat"])
        self._rect(m + 2, m + 2, w - 2, w - 2, TILES["ground"])

    def _build_curtain_wall(self):
        c = 4
        w = self.size - 5
        self._rect(c, c, w, w, TILES["wall"])
        self._rect(c + 1, c + 1, w - 1, w - 1, TILES["ground"])

    def _build_towers(self):
        c = 3
        w = self.size - 4
        step = max(6, (w - c) // 3)
        self.features["towers"] = []
        for x in range(c, w + 1, step):
            for y in (c, w):
                self._rect(x, y, x + 1, y + 1, TILES["tower"], filled=True)
                self.features["towers"].append([x, y])
        for y in range(c + step, w - step + 1, step):
            for x in (c, w):
                self._rect(x, y, x + 1, y + 1, TILES["tower"], filled=True)
                self.features["towers"].append([x, y])

    def _build_gate(self):
        mid = self.size // 2
        g = (mid, self.size - 5, self.size - 4)
        self._put(g[0], g[1], TILES["gate"])
        self._put(g[0], g[1] - 1, TILES["gate"])
        for dy in range(3):
            self._put(g[0], g[2] + dy, TILES["drawbridge"])
        self.features["gate"] = [g[0], g[1]]
        for dy in range(self.size - 2, self.size - 1):
            for dx in (-1, 0, 1):
                self._put(g[0] + dx, dy, TILES["path"])

    def _build_keep(self):
        mid = self.size // 2
        k = 7
        half = k // 2
        x0, y0 = mid - half, mid - half
        x1, y1 = mid + half, mid + half
        self._rect(x0, y0, x1, y1, TILES["keep"])
        self._rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, TILES["roof"])
        self._put(mid, y0, TILES["banner"])
        self._put(x0 - 1, y0 - 1, TILES["tower"])
        self._put(x1 + 1, y0 - 1, TILES["tower"])
        self._put(x0 - 1, y1 + 1, TILES["tower"])
        self._put(x1 + 1, y1 + 1, TILES["tower"])
        self.features["keep"] = [x0, y0, x1, y1]

    def _build_inner_wall(self):
        c = 9
        w = self.size - 10
        self._rect(c, c, w, w, TILES["wall"])
        self._rect(c + 1, c + 1, w - 1, w - 1, TILES["ground"])
        mid = self.size // 2
        self._put(mid, w, TILES["gate"])
        for x, y in ((c, mid), (w, mid), (mid, c)):
            self._rect(x - 1, y - 1, x, y, TILES["tower"], filled=True)
            self.features["towers"].append([x - 1, y - 1])

    def _build_motte(self):
        mid = self.size // 2
        self._circle(mid, mid, 9, TILES["mound"])
        self._circle(mid, mid, 5, TILES["keep"])
        self._circle(mid, mid, 3, TILES["roof"])
        self._put(mid, mid, TILES["banner"])
        for x, y in ((mid - 4, mid - 4), (mid + 4, mid - 4), (mid - 4, mid + 4), (mid + 4, mid + 4)):
            self._put(x, y, TILES["tower"])
        self.features["keep"] = [mid - 5, mid - 5, mid + 5, mid + 5]

    def _circle(self, cx, cy, r, tile):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self._put(x, y, tile)

    def _build_courtyard(self):
        mid = self.size // 2
        self._put(mid + self.rng.randint(-2, -1), mid + self.rng.randint(3, 5), TILES["well"])
        for _ in range(self.rng.randint(3, 6)):
            x = self.rng.randint(6, self.size - 7)
            y = self.rng.randint(6, self.size - 7)
            if self.grid[y][x] == TILES["ground"]:
                self._put(x, y, TILES["tree"])
        for x in range(mid - 1, mid + 2):
            for y in range(self.size // 2 + 4, self.size - 6):
                if self.grid[y][x] == TILES["ground"]:
                    self._put(x, y, TILES["path"])

    def render(self):
        return "\n".join("".join(row) for row in self.grid)

    def to_svg(self):
        reverse = {v: k for k, v in TILES.items()}
        px = self.size * CELL
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" '
            f'viewBox="0 0 {self.size} {self.size}">'
        ]
        for y, row in enumerate(self.grid):
            for x, tile in enumerate(row):
                name = reverse[tile]
                if name == "ground":
                    continue
                parts.append(
                    f'<rect x="{x}" y="{y}" width="1" height="1" '
                    f'fill="{SVG_COLORS[name]}"/>'
                )
        parts.append("</svg>")
        return "".join(parts)

    def to_dict(self):
        return {
            "seed": self.seed,
            "size": self.size,
            "style": self.style,
            "tiles": {v: k for k, v in TILES.items()},
            "features": self.features,
            "map": self.render(),
        }


def _write_file(path, data, force):
    if os.path.exists(path) and not force:
        raise FileExistsError(f"refusing to overwrite existing file: {path}")
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".castle-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(data)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description="Procedural castle generator")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--size", type=int, default=41)
    parser.add_argument("--json", help="write a JSON description to this file")
    parser.add_argument("--out", help="write the ASCII map to this file")
    parser.add_argument("--svg", help="write a colored SVG map to this file")
    parser.add_argument(
        "--style", choices=STYLES, default="standard",
        help="castle style (default: standard)"
    )
    parser.add_argument(
        "--force", action="store_true", help="allow overwriting existing output files"
    )
    parser.add_argument(
        "--quiet", action="store_true", help="do not print the map to stdout"
    )
    args = parser.parse_args(argv)

    try:
        castle = Castle(args.size, args.seed, args.style).build()
    except ValueError as exc:
        parser.error(str(exc))

    rendered = castle.render()
    try:
        if args.out:
            _write_file(args.out, rendered + "\n", args.force)
        if args.json:
            _write_file(args.json, json.dumps(castle.to_dict(), indent=2) + "\n", args.force)
        if args.svg:
            _write_file(args.svg, castle.to_svg(), args.force)
    except (FileExistsError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if not args.quiet:
        print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
