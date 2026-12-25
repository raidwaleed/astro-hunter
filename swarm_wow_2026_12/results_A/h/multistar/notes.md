# multistar notes (2026-12-25)
Plan: cached QLP light curves of 55.7k K/M dwarfs -> dips after removing smooth variability -> P1 (box search), remove folded template -> search residual for P2 -> null: flipped residuals + sector-shuffled -> blends (Gaia, DR4 epoch phot, TESScut) -> literature.
05:24 search running: ms2.py (P1 box search on 3 best sectors, template removal, gate on leftover dips, P2 search, scramble+flip nulls), scattered light masked. Top of list first.
Seen: TIC 411971698 = P1 2.862 d (is DR4 EB 5879253123765110528, 29" away) + 0.665 d -> blend suspected. TIC 271581074, 401708488: extra deep events were scattered light.
Published lists (Kostov x3, Zasche 2022, ZTF, triples 2024-26): none of their TICs is in the 55.7k sample.
Route B: Gaia DR4 EB x EB wide common-proper-motion pairs (ebq.py).
05:45 Blend check by DR4 EB + RR Lyrae periods within 95" (match.py): most two-period stars are two different stars in the TESS pixel. Resolved blends: 335292274, 336773020, 14459577, 429241087, 411971698(P1), 260200533/43093379 (RR Lyrae).
05:58 HOT: TIC 139843568 (G14.2 K7-M0, 252 pc, ipd_multi_peak 68, no bright neighbour): 0.3234 d modulation + 22% eclipses of long period (2077.375, 3161.715, partial 2051.658).
TIC 245359016 (G14.17 bprp 2.85 plx 9.33, LCC region, pre-MS?): 5-9% dips at 3061.0, 4088.7/4089.05 (double), 4109.2, 4116.6; none in s11 s37 s38 s102 -> young dipper or odd triple. TIC 57830249 = TWA 33 region known disc star, dips that vanished by s90.
Extra-dip list: extra.json; code extra.py. Null for P2 search in run_*.jsonl (scr, flip).
06:12 NOTE: VizieR CfA mirror database is DOWN (05:54 UTC: "database is not currently reachable"); tools.vizier_cone returns {} in that case instead of an error, so an empty 'vizier' from claims() is a FAILED check.
Full run: 9,728 stars; P2 hits z>5.5: 532; scrambled 267; flipped 576. After quality cut 82 hits; blends via DR4 EB/RRL periods; rest are scattered light, pulsators, rotators. No accepted double EB so far.
TIC 245359016 = 2MASS J13191890-4903597: WISE W3-W4=3.0, W1-W4=4.0 => disc; LCC distance 107 pc. Dipper with rare dips.
06:08 BEST SO FAR: TIC 446963308 = Gaia DR4 5820117746270830208, ra 233.3752 dec -69.3896, G14.28 bprp2.38 plx9.45 (106 pc), M3-ish: eccentric EB P=24.725183(11) d, primaries 6.5% (8 seen, linear to 2 min over 7 yr), secondaries 3% at phase 0.8705 (7 seen) -> e cos w ~0.58. VSX has it only as ROT. Not a double EB, but an unreported(?) nearby eccentric M-dwarf EB. diff image on target.
TIC 404335106: LCC-like young M star with changing 2.95 d dips (dipper). TIC 139843568: EB with P>=54.2 d (54.2176 or multiples 77.45, 98.58, 108.4...), 21% primary, 5% secondary, + 0.324 d rotation of low amplitude; ipd_multi_peak 68.
06:25 LEAD 1 TIC 446963308: DR4 rvs_two_body_orbit has P=24.712(10), e=0.537(99), w=355.7(12), K1=18.4(3.6), t_p=-8.88(71) d (ref J2017.5=BTJD 936.875 -> 928.0+-0.7; TESS eclipses at 926.70 sec and 929.90 pri bracket it). Independent confirmation. Companion looks tiny (k~0.26, R2~0.10 Rsun?).
139843568: DR4 resolves a companion 6462431685915010816 G15.70 plx3.45 similar PM within ~1" -> hierarchical triple (EB P>=54.2 d + bound companion).
06:20 TIC 446963308 is in DR4 nss_two_body_orbit (Orbital, P 24.708(12), e .645(127), i 83.2(5.6), a0 .293(21) mas) AND rvs_two_body_orbit -> binary LISTED by Gaia; eclipses not in vari_eclipsing_binary (0 rows), VSX = ROT only. s12 1646.926 dip is a PRIMARY (epoch -29), earlier label wrong.
139843568: P=54.22 fails if the s27 5% dip is its secondary (nothing at 1346.83, depth .0005). Then P>=77.45 d, or the 5% dip is something else.
06:15 null446: at 483 other phases of the 24.725 d period the largest median dip is 0.0045 (min-depth 0.0011) vs 0.053 primary, 0.021 secondary (detrended flux, dilutes true depth). P primaries alone 24.725187(18), secondaries alone 24.725101(36). M2 0.17(+-.025) from Gaia astrometric orbit, 0.14(+-.035) from RV.
245359016: known LCC member (sig Cen group), "evolved" disc (Luhman, J/AJ/163/25), rotation 2.4243 d and class II (Rebull, J/AJ/164/80), no dip column in either.
06:17 deleted my own TESScut cutouts (tc_*.fits, 743M folder was over the 300M limit); diff.py downloads them again when run.
