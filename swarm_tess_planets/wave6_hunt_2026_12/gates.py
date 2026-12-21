"""Light-curve gates, fixed on the 162 known-planet hosts of the pilot before any target was searched."""
from __future__ import annotations

import numpy as np

GATES = {
    "LOW_SNR": lambda d: d.snr_red < 8.0,
    "RED_NOISE": lambda d: d.red > 2.0,
    "FEW_TRANSITS": lambda d: d.ntr < 3,
    "ONE_TRANSIT_DOMINATES": lambda d: d.top_tr_share > 0.60,
    "TRANSITS_MISSING": lambda d: d.frac_pos < 0.75,
    "OTHER_DIPS": lambda d: d.n_deeper > 0,
    "SECONDARY_HALF": lambda d: d.half_sig > 4.0,
    "SECONDARY_OTHER": lambda d: d.sec_sig > 5.0,
    "ODD_EVEN": lambda d: (d.oe_sig > 4.0) & (abs(d.odd_ppm - d.even_ppm) > 0.25 * d.depth_ppm),
    "ONE_SECTOR": lambda d: (d.max_share > 0.92) & (d.nsec > 2),
    "NOT_A_BOX": lambda d: d["shape"] < 0.7,
    # a deeper dip in the larger aperture points at a neighbour
    "APERTURE": lambda d: (d.ap_lag - d.ap_sml > 0.60 * d.ap_lag)
    & (d.ap_lag - d.ap_sml > 3 * np.hypot(d.ap_sml_err, d.ap_lag_err)),
    "TOO_LARGE": lambda d: rp_earth(d) > 16.0,
}
ATTENUATION = 0.81  # median measured / catalogued depth of the known planets


def rp_earth(d):
    return 109.08 * d.rad * np.sqrt(np.clip(d.depth_ppm, 0, None) / ATTENUATION / 1e6)


def apply(d):
    """Adds ``rp`` and ``fail`` (list of failed gates; a missing measurement fails LOW_SNR)."""
    d = d.copy()
    d["rp"] = rp_earth(d)
    m = {k: f(d).fillna(False).to_numpy(bool) for k, f in GATES.items()}
    m["LOW_SNR"] = ~(d.snr_red >= 8.0).to_numpy(bool)
    d["fail"] = [[k for k in m if m[k][i]] for i in range(len(d))]
    return d
