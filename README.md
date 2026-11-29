# ---s-sketch-vibe-workflows-demo-New-repository-private-create-no-README

## Procedural Castle Generator

Generates deterministic castle layouts from a seed: moat, curtain walls, towers,
a gate with drawbridge, a central keep, and courtyard details.

### Usage

```bash
python castle.py [--seed SEED] [--size SIZE] [--style STYLE]
                 [--json FILE] [--out FILE] [--svg FILE] [--quiet] [--force]
```

- `--seed` — integer seed (default: 42); the same seed always produces the same castle
- `--size` — odd grid size, 21–301 (default: 41)
- `--style` — `standard`, `concentric`, `motte`, or `starfort` (default: `standard`)
- `--json` — also write a JSON description (features + map) to a file
- `--out` — also write the ASCII map to a file
- `--svg` — also write a colored top-down SVG map to a file
- `--svg3d` — also write a 3D isometric SVG view to a file (walls, towers, and keep are extruded; trees render as cones, keep roofs as pyramids)
- `--label` — caption text rendered under the 3D view (e.g., a location or address)
- `--quiet` — do not print the map to stdout
- `--force` — allow overwriting existing output files

Styles:

- **standard** — moat, curtain wall with towers, gate with drawbridge, central keep
- **concentric** — adds an inner curtain wall ring with its own towers and gate
- **motte** — motte-and-bailey: an earthen mound topped by a round tower keep, no moat
- **starfort** — curtain wall reinforced with diamond bastions at the four corners

All styles place courtyard buildings (a great hall and stables) where space allows.

Examples:

```bash
python castle.py --seed 7 --size 41
python castle.py --seed 21 --style concentric --svg castle.svg --quiet
python castle.py --seed 7 --style motte --svg3d castle3d.svg \
    --label "5613 Everitt Rd NW, Albuquerque, NM 87120"
```

### Tests

```bash
python -m unittest discover -s tests
```

### CI

GitHub Actions runs the test suite and a generator smoke test on every push and
pull request (see [`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

### Renders

Pre-rendered 3D views of the castle at 5613 Everitt Rd NW, Albuquerque, NM 87120
live in [`renders/`](renders/) (seed 7, size 41):

- [`castle-5613-everitt-rd-nw-87120.svg`](renders/castle-5613-everitt-rd-nw-87120.svg) — standard style
- [`castle-motte-5613-everitt-rd-nw-87120.svg`](renders/castle-motte-5613-everitt-rd-nw-87120.svg) — motte-and-bailey style

### Hardening

- Strict input validation: `--size` must be odd and between 21 and 301; `--seed` must be between 0 and 2^32-1
- Grid writes are bounds-checked; out-of-range coordinates raise an error instead of corrupting memory
- Output files are written atomically (temp file + rename); a crash mid-write never leaves a half-written map
- Existing files are never overwritten unless `--force` is passed; write errors exit with a non-zero status
- No network access, no `eval`/`exec`, no dependency on anything outside the Python standard library
