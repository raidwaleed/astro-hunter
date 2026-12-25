# Separate check of seven fast-spin candidates (25 December 2026)

`spin.py` was written without the hunt's code. It downloads Minor Planet Center magnitudes (Gaia's own left out) and JPL Horizons geometry,
fits each telescope and filter separately, and searches for a double-peaked light curve near the claimed period.
Run: `python3 -I spin.py <number> <empty folder> <period in hours>`. Results are in `output.txt`.

| Asteroid | Points | Period found | log10 p | Next best period | Scrambled data |
|---|---|---|---|---|---|
| (28874) Michaelchen | 2323 | 1.73515 h | -64 | -26 | -5 |
| (86464) 2000 CU62 | 875 | 2.10833 h | -54 | -36 at 2.10850 h, the other sense; else -25 | -5 |
| (69235) 1978 VS3 | 1104 | 1.85419 h | -39 | -20 | -7 |
| (157240) 2004 RE100 | 852 | 2.02186 h | -26 | -17 | -5 |
| (230476) 2002 TA3 | 578 | 2.05229 h | -38 | -25 | -6 |
| (89518) 2001 XH62 | 1232 | 2.08710 h | -21 | -9 | -5 |
| (64185) 2001 TT67 | 1357 | 2.11393 h | -25 | -15 | -5 |

"Next best" is the strongest rival period in either sense of rotation; "scrambled" is the strongest of three shuffles.

## When each is best placed in 2027 (JPL Horizons)

| Asteroid | Brightest | V | Declination | Swing | Good window |
|---|---|---|---|---|---|
| Michaelchen | 6 July | 18.7 | -20 | 0.20 mag | 10 June to 5 August |
| 1978 VS3 | 19 April | 19.1 | -15 | 0.27 mag | 18 March to 13 May |
| 2000 CU62 | 4 October | 19.3 | +7 | 0.39 mag | 12 September to 3 November |
| 2001 TT67 | 18 October | 18.3 | +10 | 0.13 mag | 26 September to 13 November |
| 2001 XH62 | 1 January | 19.2 | +19 | 0.13 mag | to 23 January |
| 2004 RE100 | 23 April | 20.1 | -3 | 0.14 mag | 10 March to 2 June |
| 2002 TA3 | 7 April | 20.2 | -7 | 0.38 mag | 18 March to 29 April |

A caution: dense photometry by Novakovic and Gutierrez (2025, arXiv 2509.06533) confirmed only 4 of 14 earlier fast-spin candidates.

Limits: it searched only near the claimed period, and it uses the same public magnitudes as the hunt. Two brightness peaks per turn are assumed;
with one peak the turn would be half as long, with four twice as long. Both are unconfirmed candidates.
