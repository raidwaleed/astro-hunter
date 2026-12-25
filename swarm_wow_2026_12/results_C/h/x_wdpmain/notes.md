Own recheck of Gaia DR4 4223502720986764672 (RA 302.89939 Dec -2.22795), fresh downloads.
ZTF (SNAD copy, 1353 points, g r i): orbit 3.7344 h. Blind search of 12,059,361 frequencies (100-1200 per day): best period 244.2175 s, power 0.242; next best unrelated peak 0.037.
Same period in g, r, i separately and in both time halves (244.2174, 244.2177). Star 6.0" away at the same period: nothing (0.004-0.007).
Sidebands at the orbital frequency: -1 0.039, +1 0.025; double frequency 0.029.
SNAD times are already corrected to the Sun; my first run corrected twice and the power fell to 0.038 (m2.py). m3.py is the right version. A signal that sharpens only with the right correction is from the sky, not the camera.
Gaia CCD data (490 points, 56 transits):
 g2.py median-subtracted: no signal, but injected 22% pulses also vanish in that method, so it is not a test.
 g3.py plain sinusoid: 0.175, beaten by 5 of 1500 random periods. Slopes only: 0.144, beaten by 541 of 1500 (no support).
 g4.py pulse with strength varying round the orbit: 0.453, beats all 1200 random periods (their max 0.417). First half of data 0.256 (95% level 0.248), second half 0.085 (below).
So Gaia support is modest. The hunter's cleaner-looking Gaia result (0.264 vs 0.164) was not reproduced by me. Injected steady 22% pulses give 0.8, so the pulse is not a steady simple wave in Gaia, or flickering is strong.
Shuffled full-grid test did not finish (time limit).

Ranaivomanana+2025 (J/A+A/704/A70) lists 0.0035961386522198 d = 310.7 s for this star. Tests in p310z.py (ZTF) and p310h.py (Gaia):
 ZTF power at 310.7 s 0.005 (random median 0.005, max 0.015); 244.2 s 0.182 in the same run.
 (0.182 against 0.242 above: this run and m3.py remove the orbit with the rounded 3.7344 h, m4.py fits the orbital period.)
 Gaia DR3-span transits (34, taken from DR4 data): 310.7 s 0.610 (0.0008 of random as high), after orbit removal 0.172 (0.51 as high). Window at f+1/Porb 0.586 (0.0053 as high): alias of the orbit.
 All 56 DR4 transits: 0.232 (0.11 as high). 244.2 s in transit means alone after orbit removal: DR3 span 0.235 (0.21 as high), all DR4 0.218 (0.037 as high): weak.
