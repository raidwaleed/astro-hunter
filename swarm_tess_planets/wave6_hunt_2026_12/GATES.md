# Wave 6: selection and gates, written before the targets were searched (2026-12-21)

**Why this set.** QLP full-frame light curves are public to sector 105 (TESS-SPOC ones to 86). The
K/M-dwarf searches found online use TESS-SPOC (arXiv 2612.26493: within 200 pc and at least five
such sectors; Zenodo 24290801 and 24848635: M dwarfs within 110 pc) or primary-mission images only (T16: Cycle 1;
NEMESIS). Not covered by them: K and M dwarfs out to 400 pc whose newest data are sectors 100-105.

**Selection** (`select_targets.py`): in a QLP list of S100-S105; Gaia DR3 parallax > 2.5 mas at
> 15 sigma, BP-RP 1.25-4.2, M_G > 6.5; 9 < T < 14; RUWE < 2.5, no non-single-star solution, no
radial-velocity binary; no TOI or CTOI; at least two QLP sectors. All QLP sectors (1-105) of a star are used.
Searched in order of expected signal, as far as time allows.

**Search** (`search.py`): 10-minute bins, 0.9 d biweight, periods 0.5-14 d, durations 0.4-1.25 of a
central transit of the host.

**Gates** (`gates.py`): set on known planets of the pilot, none tuned on targets.

**Then, by hand or script, for every survivor:** ephemeris pile-ups shared between stars; catalogue
and literature match; TESSCut difference image with Gaia neighbours; half and double period;
Gaia DR4 multiplicity and radial velocities; plots read one by one.
