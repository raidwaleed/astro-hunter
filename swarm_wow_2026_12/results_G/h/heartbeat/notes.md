# heartbeat notes
- 07:27 UTC. Route: DR4 nss_two_body_orbit SB orbits with e>0.3, K/sigK>8, G<13.5, P 1.5-400 d -> predicted tide -> TESS QLP at predicted periastron.
- Known lists loaded (known_tics.json): 2611.37910 (688), 2407.14421, 2506.14869v2, 2508.01156, 2608.12474, 2407.18621, 2012.11559, 1606.02723, 2408.01019; VSX type HB (lit/vsx_hb.tsv).
- FAILED/NOT DONE CHECK: GitHub macrogrants/skydex PR #79 ("Gaia DR4 periastron heartbeats: 131-binary timing study") and PR #1216 ("Six extreme-eccentricity heartbeat and eclipsing binaries").
  Seen only as web search titles/snippets. Direct fetch gave HTTP 403 "GitHub access to this repository is not enabled for this session"; not pursued another way.
  SAME METHOD AS OURS: any lead here may already be in those PRs. Someone with access must compare.
- 07:44 UTC. 90,520 DR4 SB orbits fetched (sb.csv). Statistic: joint linear fit of tidal basis (1/r^3 x [1,cos2v,sin2v]) + quadratic per TESS orbit, scanned over periastron phase (scan.py, run.py). The tide's own omega is compared with Gaia's.
- CONTROLS: 130 published heartbeat stars with DR4 e>0.3: strongest peak at Gaia periastron in 81 (12 by chance), 71 also with matching omega. Same windows at 4 wrong phases: 9,2,3,1 (omega ok 4,1,0,0). ctrl_out.csv
- TARGETS batch 1 (290 with TESS): 59 at periastron (19 by chance), 44 with omega; wrong phases 20,16,14,13 (omega ok 4,8,7,2). targ_out.csv
- 07:47 UTC. Best so far (plots p1.png, p2.png): TIC 131133986 (P 141.9 d, e 0.79, one passage in S37), TIC 139103312 (6% pulse, B star, P 13.4 d), TIC 295686780 (1.4%, P 18.8 d, f(M) 0.41), TIC 66521826 (P 37.2 d giant), TIC 219518407 (P 31.7 d e 0.68), TIC 256326226 (P 33 d, eclipse), TIC 423084399 (P 244 d, dip at periastron).
- 07:48 UTC. Batch 3 (295 with TESS): 38 at periastron (14.4 chance), 27 with omega; wrong phases 14,13,16,13 (omega ok 4,2,7,3). New best: TIC 158406087 (P 39.54 d, e 0.815, 0.7% spike, several sectors), TIC 27529113 (P 239.6 d, e 0.74, two passages, eclipse), TIC 175146262 (G 5.3). p3.png
