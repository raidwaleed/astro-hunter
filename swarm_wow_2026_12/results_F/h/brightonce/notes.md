# brightonce notes, start 07:22 UTC
Data: DR4 vari_summary (median G 6-12.5, MAD<12 mmag, >=15 transits, Abbe<0.75, BP-RP Pearson>0.6, one-sided excursion >40 mmag in G and seen in BP and RP), dips and brightenings with the same mirrored cuts. dips 7.9k+, ups 2.5k. Unflagged (not EB/LPV/YSO/Cep/RR) + EB with Abbe<.35 -> 7060 epoch light curves.
Epochs: datalink TIMES OUT; use bulk parquet at cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry, fetch.py ids.txt out.parquet (datafusion page index: ~0.1 s/star).
ASAS-SN: Sky Patrol v2 port 9006 unreachable from here; asas-sn.osu.edu gives 429 = FAILED CHECK. KELT list has 7.6M files w/o coordinates (kelt/).
07:38 epochs being fetched (600/min). First 600 stars: 31 "lone" runs (17 dip, 14 up): top ups look like Be outbursts (redder when brighter, G 11-12, in plane). an.py = lone-event finder, lone.csv.
07:42 2893 stars with light curves analysed: 336 loose lone runs (168 dip/168 up); strict (fill>=.99, >=8 transits each side, amp>8 sigma, dur<450 d): 35 dip, 75 up (ups = mostly Be outbursts, so up count is NOT a clean null). lq.csv
07:45 strict dips: eclipsers/Be-shell-like (blue) plus cool stars with strongly chromatic year-long lone dips: 2177632840950804352, 5998320612305338752, 158579233476358144, 2216991581954941056 (VSX type L), 5841719610693488640; MS: 3433422316988841856, 684194788538474368. dips.png
