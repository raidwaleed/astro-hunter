# Separate check of two fast-spin candidates (25 December 2026)

`spin.py` was written without the hunt's code. It downloads Minor Planet Center magnitudes (Gaia's own left out) and JPL Horizons geometry,
fits each telescope and filter separately, and searches for a double-peaked light curve near the claimed period.
Run: `python3 -I spin.py <number> <empty folder> <period in hours>`. Results are in `output.txt`.

| Asteroid | Points | Period found | log10 p | Next best period | Scrambled data |
|---|---|---|---|---|---|
| (28874) Michaelchen | 2323 | 1.73515 h | -64 | -26 | -5 |
| (86464) 2000 CU62 | 875 | 2.10833 h | -54 | -25 | -5 |

Limits: it searched only near the claimed period, and it uses the same public magnitudes as the hunt. Two brightness peaks per turn are assumed;
with one peak the turn would be half as long, with four twice as long. Both are unconfirmed candidates.
