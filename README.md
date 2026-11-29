# ---s-sketch-vibe-workflows-demo-New-repository-private-create-no-README

## Procedural Castle Generator

Generates deterministic castle layouts from a seed: moat, curtain walls, towers,
a gate with drawbridge, a central keep, and courtyard details.

### Usage

```bash
python castle.py [--seed SEED] [--size SIZE] [--json FILE] [--out FILE]
```

- `--seed` — integer seed (default: 42); the same seed always produces the same castle
- `--size` — odd grid size, at least 21 (default: 41)
- `--json` — also write a JSON description (features + map) to a file
- `--out` — also write the ASCII map to a file

Example:

```bash
python castle.py --seed 7 --size 41
```

### Tests

```bash
python -m unittest discover -s tests
```

### Hardening

- Strict input validation: `--size` must be odd and between 21 and 301; `--seed` must be between 0 and 2^32-1
- Grid writes are bounds-checked; out-of-range coordinates raise an error instead of corrupting memory
- Output files are written atomically (temp file + rename); a crash mid-write never leaves a half-written map
- Existing files are never overwritten unless `--force` is passed; write errors exit with a non-zero status
- No network access, no `eval`/`exec`, no dependency on anything outside the Python standard library
