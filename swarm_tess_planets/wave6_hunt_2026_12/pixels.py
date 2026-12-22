"""Where the dip comes from: difference images of full-frame cutouts of every sector, on one sky grid."""
from __future__ import annotations

import os
import sys
import time
from io import StringIO

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "swarm_tess_planets", "wave3_multisector_tce")]

from discovery_pipeline.common import eb_guards as eb  # noqa: E402

GRID = 5
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def gaia_cone(ra, dec, radius=63.0, tries=5):
    """Gaia DR3 sources round a position (VizieR mirror); raises if the service does not answer."""
    p = {"-source": "I/355/gaiadr3", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": radius, "-out.max": 5000,
         "-out": "Source,RA_ICRS,DE_ICRS,pmRA,pmDE,Plx,Gmag,BP-RP,RUWE,NSS,RV,e_RV,VarFlag"}
    last = None
    for k in range(tries):
        try:
            r = requests.get(VIZ, params=p, timeout=60)
            ln = [x for x in r.text.split("\n") if x and not x.startswith("#")]
            if len(ln) >= 3:
                d = pd.read_csv(StringIO("\n".join([ln[0]] + ln[3:])), sep="\t", dtype={"Source": str})
                d.columns = [c.strip() for c in d.columns]
                d = d.rename(columns=dict(Source="source_id", RA_ICRS="ra", DE_ICRS="dec", pmRA="pmra", pmDE="pmdec",
                                          Gmag="phot_g_mean_mag"))
                for c in ("ra", "dec", "pmra", "pmdec", "phot_g_mean_mag", "Plx", "BP-RP", "RUWE"):
                    d[c] = pd.to_numeric(d[c], errors="coerce")
                return d
            last = "empty"
        except requests.RequestException as e:
            last = e
        time.sleep(2 * k + 1)
    raise RuntimeError(f"Gaia cone failed: {last}")


def locate(tic, ra, dec, gmag, p, t0, dur_d, depth_ppm, sectors, max_sectors=12):
    """Verdict, centroid and stack for one signal.  ``ra, dec``: J2000 (TIC)."""
    import multisector_tce_rescue as H

    sess = H.make_session()
    g = gaia_cone(ra, dec)
    parts, noise, failed, used = [], [], 0, []
    for s in sorted(sectors, reverse=True)[:max_sectors]:
        try:
            t, cube, wcs = H._read_ffi_cutout(sess, ra, dec, s)
        except Exception:
            failed += 1
            continue
        kw = dict(min_in=1, min_oot=3) if s <= 26 else {}
        st, nz = eb.ffi_transit_diff_stack(cube, t, p, t0, dur_d, **kw)
        if not st.shape[0]:
            continue
        g2, lab = eb.gaia_at_epoch(g, ra, dec, eb.btjd_to_year(float(np.nanmedian(t))))
        r2, d2 = (float(g2.loc[lab, "ra"]), float(g2.loc[lab, "dec"])) if lab is not None else (ra, dec)
        parts.append(H._sky_stack(st, wcs, r2, d2))
        noise.append(nz)
        used.append(s)
    keep = eb.quiet_transits(noise)
    stack = [a[k] for a, k in zip(parts, keep) if k.any()]
    out = dict(tic=int(tic), px_sectors=len(stack), px_failed=failed)
    n = sum(len(a) for a in stack)
    if n < 3:
        return {**out, "px": "TOO_FEW", "px_ntr": n}, None, g
    stack = np.concatenate(stack)
    c = eb.centroid_from_stack(stack, float(GRID), float(GRID))
    e, no = eb.sky_grid_offset_arcsec(c.cent_row, c.cent_col, GRID)
    g2, lab = eb.gaia_at_epoch(g, ra, dec, 2024.0)
    r2, d2 = (float(g2.loc[lab, "ra"]), float(g2.loc[lab, "dec"])) if lab is not None else (ra, dec)
    cosd = np.cos(np.radians(d2))
    rc, dc = r2 + e / 3600 / cosd, d2 + no / 3600
    host, det = eb.localize_host(rc, dc, r2, d2, gmag, g2, depth_ppm)
    err = float(np.hypot(c.sigma_row, c.sigma_col)) / np.sqrt(2) * eb.TESS_PIXEL_ARCSEC
    nb = eb.least_excluded_neighbour(rc, dc, err, r2, d2, gmag, g2, depth_ppm)
    out.update(px=eb.tpf_verdict(c, host), px_ntr=n, px_east=e, px_north=no, px_err=err, px_off_sig=c.offset_sigma,
               px_peak=c.peak_snr, px_host=host, px_detail=det, nb_sigma=nb.get("sigma", np.nan),
               nb_sep=nb.get("sep_arcsec", np.nan), nb_g=nb.get("gmag", np.nan))
    return out, np.nanmean(stack, 0), g
