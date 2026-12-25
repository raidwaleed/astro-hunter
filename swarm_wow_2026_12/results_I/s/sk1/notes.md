# sk1 notes (own code: integ.py, ana.py, osc.py, nul.py, cen.py, cen2.py, p2.py; data refetched from JPL SBDB + Horizons)
Angle: phi = q M - p lamJ + p Om + m w ; m=-p is the Morais & Namouni k=0 retrograde angle, m=+p is the ordinary prograde e-angle.
T = years until unwrapped phi leaves 0 +-180.
XZ3 2/-9 m=-2: IAS15 4pl 60 cl F 9355 B 3900; IAS15 8pl 12 cl same; MERCURIUS 60 cl F 9315 B 3895. helio = bary. ~17 cycles, amp ~120-170 deg. Null 3/60 at 1 kyr, 2/60 at 3 kyr each way.
G3 1/-6 m=-1: IAS15 F 10.9/14.6/>25 kyr (min/med/max), B 23.7/>25; MERCURIUS F 11.7/16.9/30, B 15.7/30/30 (run limit 30). Null 35% at 1 kyr, 27% at 5 kyr.
S1 1/-2 m=+1: IAS15 F 5.2/5.6/>25 kyr, B 19.3/>25; 8pl 8 cl F 7.1/8.0(limit), B 8.0(limit). m=+1 is the same angle as prograde 2lam-lamJ-varpi. m=-1 (retro k=0) does NOT librate about 0. Null 50% / 35%.
Census (cen2.py): 112 retrograde objects a 3-32, >=30 obs, >=60 d arc; 28 librate >=1 kyr each way with >=4 crossings in some p<=4 resonance; 18 >=3 kyr; 9 >=5 kyr. Knowns recovered: DG8, LS, BZ509, SO218, BZ8, TJ50. Many angles tried, nominal orbits, 2-body shift to common epoch.
P2: orig +602.6e-6 (sd 3.5), fut -2119.1e-6 (sd 2.9), 50/50 hyperbolic, 0.3176 au 2029-04-15, vinf 1.372. CBET 5734: +577, -2144 (+-8) e-6, 0.32 au 2029 Apr 15.
Failed: A&A 403 (html/pdf/epub), CDS J/A+A/630/A60 404/unreadable, Li 2019 table not seen.
bary m=-1 F c0: min 8005 med 8005 max 8005 frac>1kyr 1.00 amp 125 | F c180: min 5 med 5 max 5 frac>1kyr 0.00 amp 1 | B c0: min 8005 med 8005 max 8005 frac>1kyr 1.00 amp 97 | B c180: min 370 med 370 max 370 frac>1kyr 0.00 amp 16
