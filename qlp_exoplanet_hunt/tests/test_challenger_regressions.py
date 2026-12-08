"""Regression tests for Gate 2 Challenger boundary and differential probes."""

from __future__ import annotations

import io
import unittest
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS


def _make_qlp_fits_bytes(
    *,
    tic_id: int,
    sector: int,
    t0: float,
    span_days: float = 27.0,
    cadence_days: float = 200.0 / 86400.0,
    use_kspsap: bool = False,
    noise_ppm: float = 250.0,
    flux_fn=None,
    sap_fn=None,
    seed: int = 1,
) -> bytes:
    rng = np.random.default_rng(seed + sector)
    n_pts = int(round(span_days / cadence_days))
    t = t0 + np.arange(n_pts, dtype=np.float64) * cadence_days
    det_flux = 1.0 + rng.normal(0.0, noise_ppm * 1e-6, size=n_pts)
    sap_flux = 10000.0 * (1.0 + rng.normal(0.0, noise_ppm * 1e-6, size=n_pts))
    det_err = np.full(n_pts, noise_ppm * 1e-6, dtype=np.float64)
    quality = np.zeros(n_pts, dtype=np.int64)
    sap_x = 100.0 + rng.normal(0.0, 0.005, size=n_pts)
    sap_y = 200.0 + rng.normal(0.0, 0.005, size=n_pts)
    sap_bkg = 50.0 + rng.normal(0.0, 1.0, size=n_pts)

    if flux_fn is not None:
        det_flux = flux_fn(t, det_flux)
    if sap_fn is not None:
        sap_flux = sap_fn(t, sap_flux)

    prim_hdr = fits.Header()
    prim_hdr["TICID"] = tic_id
    prim_hdr["SECTOR"] = sector
    prim_hdr["RA_OBJ"] = 95.0
    prim_hdr["DEC_OBJ"] = -68.0
    prim_hdr["TESSMAG"] = 11.2
    prim_hdr["TEFF"] = 3600.0
    prim_hdr["RADIUS"] = 0.45

    cols = [
        fits.Column(name="TIME", format="D", array=t),
        fits.Column(name="CADENCENO", format="J", array=np.arange(n_pts, dtype=np.int32)),
        fits.Column(name="SAP_FLUX", format="E", array=sap_flux),
        fits.Column(name="QUALITY", format="K", array=quality),
        fits.Column(name="SAP_X", format="E", array=sap_x),
        fits.Column(name="SAP_Y", format="E", array=sap_y),
        fits.Column(name="SAP_BKG", format="E", array=sap_bkg),
    ]
    if use_kspsap:
        cols.extend([
            fits.Column(name="KSPSAP_FLUX", format="E", array=det_flux),
            fits.Column(name="KSPSAP_FLUX_ERR", format="E", array=det_err),
        ])
    else:
        cols.extend([
            fits.Column(name="DET_FLUX", format="E", array=det_flux),
            fits.Column(name="DET_FLUX_ERR", format="E", array=det_err),
        ])
    hdul = fits.HDUList([
        fits.PrimaryHDU(header=prim_hdr),
        fits.BinTableHDU.from_columns(cols, name="LIGHTCURVE"),
    ])
    buf = io.BytesIO()
    hdul.writeto(buf)
    return buf.getvalue()


def _box_or_v_dip(
    t: np.ndarray,
    *,
    epoch: float,
    period: float | None,
    dur_d: float,
    depth: float,
    v_exp: float = 0.0,
) -> np.ndarray:
    dip = np.zeros_like(t, dtype=np.float64)
    if period is None:
        dt = t - epoch
    else:
        cycles = np.round((t - epoch) / period).astype(np.int64)
        dt = (t - epoch) - cycles * period
    half_w = 0.5 * dur_d
    in_tr = np.abs(dt) <= half_w
    if v_exp > 0.0:
        prof = np.clip(1.0 - np.abs(dt[in_tr]) / half_w, 0.0, 1.0) ** v_exp
    else:
        u = np.abs(dt[in_tr]) / half_w
        prof = np.where(u <= 0.85, 1.0, np.clip((1.0 - u) / 0.15, 0.0, 1.0))
    dip[in_tr] = depth * prof
    return dip


def _clean_vet_mocks() -> dict:
    return {
        "sess": MagicMock(),
        "tpf_runner": lambda c, **kw: {
            "tpf_sector": 97,
            "tpf_offset_px": 0.15,
            "tpf_offset_arcsec": 3.15,
            "tpf_diff_snr": 10.0,
            "tpf_ra_deg": 95.0,
            "tpf_dec_deg": -68.0,
            "tpf_flag": "ON-TARGET",
        },
        "simbad_fn": lambda s, r, d, **kw: {
            "status": "OK",
            "simbad_status": "OK",
            "main_id": "NOT_IN_SIMBAD",
            "otype": "",
            "sep_arcsec": np.nan,
        },
        "gaia_fn": lambda s, r, d, **kw: (
            {
                "gaia_status": "OK",
                "gaia_source_id": "123456",
                "gaia_ruwe": 1.05,
                "gaia_gmag": 11.5,
                "gaia_mg": 8.5,
                "gaia_bprp": 2.0,
                "gaia_bright_nb_21arcsec": 0,
                "gaia_bright_nb_42arcsec": 0,
                "gaia_worst_nb": "NONE",
            },
            pd.DataFrame(),
        ),
        "exofop_page_fn": lambda s, tid: "TOI=0,cTOI=0",
    }


def _make_gradient_tesscut_hdul(
    *,
    star_row: float,
    star_col: float,
    grad_x: float,
    grad_y: float,
    grad_pedestal: float = 200.0,
    transit_depth: float = 0.015,
    epoch_btjd: float = 3510.0,
) -> fits.HDUList:
    h, w = 11, 11
    cad_d = 600.0 / 86400.0
    n_cad = 180
    t = (epoch_btjd - 0.6) + np.arange(n_cad, dtype=np.float64) * cad_d
    in_tr = np.abs(t - epoch_btjd) <= (0.45 * 3.0 / 24.0)
    yy, xx = np.mgrid[0:h, 0:w]
    psf = 5000.0 * np.exp(-0.5 * (((yy - star_row) ** 2 + (xx - star_col) ** 2) / (0.85 ** 2)))
    rng = np.random.default_rng(7)
    flux = np.empty((n_cad, h, w), dtype=np.float32)
    for i in range(n_cad):
        frame = 50.0 + psf.copy()
        if in_tr[i]:
            grad = grad_pedestal + grad_y * (yy - h / 2.0) + grad_x * (xx - w / 2.0)
            frame = frame - transit_depth * psf - grad
        frame += rng.normal(0.0, 0.5, size=(h, w))
        flux[i] = frame
    prim = fits.PrimaryHDU()
    prim.header["SECTOR"] = 97
    cols = [
        fits.Column(name="TIME", format="D", array=t),
        fits.Column(name="FLUX", format=f"{h * w}E", dim=f"({w},{h})", array=flux),
        fits.Column(name="QUALITY", format="J", array=np.zeros(n_cad, dtype=np.int32)),
    ]
    tbl_hdu = fits.BinTableHDU.from_columns(cols, name="PIXELS")
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crpix = [(w + 1) / 2.0, (h + 1) / 2.0]
    wcs.wcs.crval = [95.0, -68.0]
    wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
    ap_hdu = fits.ImageHDU(data=np.ones((h, w), dtype=np.int32), header=wcs.to_header(), name="APERTURE")
    return fits.HDUList([prim, tbl_hdu, ap_hdu])


class TestChallengerRegressions(unittest.TestCase):
    def test_mixed_cadence_single_transit_in_10min_sector_detected(self):
        """S50 (10-min) single transit (8000 ppm, SNR>100) must not be masked when stitched with S60 (200s)."""
        from qlp_exoplanet_hunt import qlp_io, transit_search

        s50 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=8003,
                sector=50,
                t0=2660.0,
                cadence_days=600.0 / 86400.0,
                use_kspsap=True,
                noise_ppm=250.0,
                flux_fn=lambda t, f: f - _box_or_v_dip(t, epoch=2673.0, period=None, dur_d=4.0 / 24.0, depth=0.008),
                sap_fn=lambda t, f: f * (1.0 - _box_or_v_dip(t, epoch=2673.0, period=None, dur_d=4.0 / 24.0, depth=0.008)),
                seed=51,
            )
        )
        s60 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=8003,
                sector=60,
                t0=2930.0,
                cadence_days=200.0 / 86400.0,
                use_kspsap=False,
                noise_ppm=250.0,
                seed=61,
            )
        )
        cand = transit_search.search_transits({
            "tic": 8003,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "tmag": 11.2,
            "teff": 3600.0,
            "radius_rsun": 0.45,
            "segments": [s50, s60],
        })
        self.assertIsNotNone(cand, "Single transit in 10-min S50 was missed when stitched with 200s S60")
        self.assertEqual(cand["transit_type"], "SINGLE-TRANSIT")
        self.assertAlmostEqual(cand["epoch_btjd"], 2673.0, delta=0.15)

    def test_mixed_cadence_pulsator_check_scales_per_segment_cadence(self):
        """Clean 1000 ppm transit in S60 (200s) bundled with noisy S50 (10-min) must not falsely fail PULSATOR."""
        from qlp_exoplanet_hunt import qlp_io, vetting

        s50 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=8005,
                sector=50,
                t0=2660.0,
                cadence_days=600.0 / 86400.0,
                use_kspsap=True,
                noise_ppm=900.0,
                seed=52,
            )
        )
        s60 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=8005,
                sector=60,
                t0=2930.0,
                cadence_days=200.0 / 86400.0,
                use_kspsap=False,
                noise_ppm=300.0,
                flux_fn=lambda t, f: f - _box_or_v_dip(t, epoch=2943.0, period=None, dur_d=2.0 / 24.0, depth=0.0010),
                sap_fn=lambda t, f: f * (1.0 - _box_or_v_dip(t, epoch=2943.0, period=None, dur_d=2.0 / 24.0, depth=0.0010)),
                seed=62,
            )
        )
        cand = {
            "tic": 8005,
            "sectors": "50,60",
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "tmag": 11.2,
            "teff": 3600.0,
            "radius_rsun": 0.45,
            "transit_type": "SINGLE-TRANSIT",
            "period_d": np.nan,
            "epoch_btjd": 2943.0,
            "duration_hr": 2.0,
            "lc_bundle": {"tic": 8005, "segments": [s50, s60]},
        }
        res = vetting.vet_candidate(cand, **_clean_vet_mocks())
        self.assertEqual(res["vet_status"], "PASS", f"False rejection on mixed-cadence LC: {res['reject_reasons']}")

    def test_grazing_v_shaped_eb_rejected_end_to_end_without_duration_override(self):
        """A 2.0-hr V-shaped grazing EB run through search_transits -> vet_candidate must be rejected."""
        from qlp_exoplanet_hunt import qlp_io, transit_search, vetting

        s97 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=9001,
                sector=97,
                t0=3500.0,
                noise_ppm=200.0,
                flux_fn=lambda t, f: f - _box_or_v_dip(t, epoch=3502.0, period=3.5, dur_d=2.0 / 24.0, depth=0.015, v_exp=2.5),
                sap_fn=lambda t, f: f * (1.0 - _box_or_v_dip(t, epoch=3502.0, period=3.5, dur_d=2.0 / 24.0, depth=0.015, v_exp=2.5)),
                seed=1,
            )
        )
        s98 = qlp_io.parse_qlp_fits(
            _make_qlp_fits_bytes(
                tic_id=9001,
                sector=98,
                t0=3527.5,
                noise_ppm=200.0,
                flux_fn=lambda t, f: f - _box_or_v_dip(t, epoch=3502.0, period=3.5, dur_d=2.0 / 24.0, depth=0.015, v_exp=2.5),
                sap_fn=lambda t, f: f * (1.0 - _box_or_v_dip(t, epoch=3502.0, period=3.5, dur_d=2.0 / 24.0, depth=0.015, v_exp=2.5)),
                seed=2,
            )
        )
        cand = transit_search.search_transits({
            "tic": 9001,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "tmag": 11.0,
            "teff": 3600.0,
            "radius_rsun": 0.45,
            "segments": [s97, s98],
        })
        self.assertIsNotNone(cand)
        res = vetting.vet_candidate(cand, **_clean_vet_mocks())
        self.assertEqual(res["vet_status"], "REJECT")
        self.assertIn("V_SHAPE", res["reject_reasons"])

    def test_tpf_diff_strong_scattered_light_gradient_03px_vs_06px(self):
        """On 11x11 TESSCut with strong linear scattered-light gradient, 0.3px passes ON-TARGET and 0.6px flags NEB."""
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        cand = {
            "tic": 9005,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "pmra": 0.0,
            "pmdec": 0.0,
            "transit_type": "MULTI-TRANSIT",
            "period_d": 3.0,
            "epoch_btjd": 3510.0,
            "duration_hr": 3.0,
        }
        hdul_on = _make_gradient_tesscut_hdul(star_row=5.3, star_col=5.0, grad_x=20.0, grad_y=25.0)
        res_on = compute_diff_image_from_hdul(hdul_on, cand, sector=97)
        self.assertEqual(res_on["tpf_flag"], "ON-TARGET", f"0.3px target failed under gradient: {res_on}")
        self.assertLess(res_on["tpf_offset_px"], 0.50)

        hdul_neb = _make_gradient_tesscut_hdul(star_row=5.6, star_col=5.0, grad_x=20.0, grad_y=25.0)
        res_neb = compute_diff_image_from_hdul(hdul_neb, cand, sector=97)
        self.assertEqual(res_neb["tpf_flag"], "NEB")
        self.assertGreaterEqual(res_neb["tpf_offset_px"], 0.50)


if __name__ == "__main__":
    unittest.main()
