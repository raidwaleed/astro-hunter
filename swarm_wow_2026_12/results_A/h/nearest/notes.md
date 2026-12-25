# nearest hunter notes
- Sample: GCNS (DR3) plx>66.66 + 10 pc sample; matched to TIC (plx>60) and SPOC 2-min file lists S1-S109: 935 TICs, 4858 star-sectors. Gaia DR4 gaia_source parallax query failed/timeouts.
- lc/ = 10-min bins of 2-min PDCSAP after flare masking (dl.py)
- 06:40 real.jsonl and flip.jsonl searches started (hunt.py): P 0.3-14 d, 2 passes per star; controls recovered in test: LTT 1445 A b,c, GJ 367 b (at 2P)
- rvp.py: 138 known P<60 d planets within 16.5 pc folded at their period: all 30+ known transiters recovered down to 160 ppm (HD 101581 b,c); no RV-only planet shows a credible dip (HD 69830 S99 event = pointing jitter at sector end)
- 06:52 real search with 2 workers, then flip automatically. top.py ranks; tces.csv = all SPOC TCEs of sample stars (132 tables); below P 0.6 d real and flip give same signals (rotation harmonics): need period not near flip's.
