"""Offline unit tests for tpf_diff, plotting, and dossiers."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
import astropy.units as u


SPEC_CSV_COLUMNS = [
    "tic", "sectors", "ra_deg", "dec_deg", "ra_hms", "dec_dms", "tmag", "teff", "radius_rsun",
    "transit_type", "n_transits", "period_d", "epoch_btjd", "epoch_bjd_tdb", "duration_hr",
    "depth_ppm", "depth_err_ppm", "rp_rearth", "snr", "bls_sde", "oot_sigma_ppm",
    "v_ratio", "sym_ratio", "sap_depth_ppm", "sap_depth_sig", "sap_det_ratio",
    "bkg_shift", "bkg_sig", "bkg_peak_sig", "oot_step_ppm", "edge_dist_hr", "min_gap_dist_hr",
    "odd_depth_ppm", "even_depth_ppm", "odd_even_diff_frac", "odd_even_sig",
    "sec_depth_ppm", "sec_snr", "sap_centroid_px", "sap_centroid_sig",
    "tpf_sector", "tpf_offset_px", "tpf_offset_arcsec", "tpf_diff_snr", "tpf_ra_deg", "tpf_dec_deg", "tpf_flag",
    "simbad_status", "simbad_main_id", "simbad_otype", "simbad_sep_arcsec",
    "gaia_status", "gaia_source_id", "gaia_ruwe", "gaia_gmag", "gaia_mg", "gaia_bprp",
    "gaia_bright_nb_21arcsec", "gaia_bright_nb_42arcsec", "gaia_worst_nb",
    "exofop_status", "exofop_url", "vet_status", "reject_reasons", "clean_score",
    "lc_plot_path", "tpf_plot_path", "dossier_md_path", "ctoi_payload_path",
]

CTOI_CSV_COLUMNS = [
    "TIC ID", "RA", "Dec", "TESS Mag", "Transit Epoch (BJD)", "Period (days)",
    "Depth ppm", "Duration (hrs)", "Planet Radius (R_Earth)",
    "Stellar Eff Temp (K)", "Stellar Radius (R_Sun)",
    "User Disposition", "Discovery Data Source", "Notes",
]


def _make_synthetic_tesscut_hdul(
    *,
    shape: tuple[int, int] = (11, 11),
    n_cad: int = 120,
    epoch_btjd: float = 3510.0,
    period_d: float = 3.0,
    duration_hr: float = 3.0,
    wcs_ra: float = 95.0,
    wcs_dec: float = -68.0,
    star_row: float = 5.0,
    star_col: float = 5.0,
    transit_depth: float = 0.015,
    scattered_light_pedestal: float = 120.0,
    aperture_val: int = 1,
) -> fits.HDUList:
    h, w = shape
    cad_d = 600.0 / 86400.0
    n_cad = max(n_cad, 180)
    t = (epoch_btjd - 0.6) + np.arange(n_cad, dtype=np.float64) * cad_d
    # Keep >= 15 cadences around epoch_btjd as in_tr, rest oot
    in_tr = np.abs(t - epoch_btjd) <= (0.45 * duration_hr / 24.0)

    yy, xx = np.mgrid[0:h, 0:w]
    psf = 5000.0 * np.exp(-0.5 * (((yy - star_row) ** 2 + (xx - star_col) ** 2) / (0.85 ** 2)))

    rng = np.random.default_rng(7)
    flux = np.empty((n_cad, h, w), dtype=np.float32)
    for i in range(n_cad):
        frame = 50.0 + psf.copy()
        if in_tr[i]:
            # Transit dims the target PSF and adds a scattered-light gradient across the whole frame
            grad = scattered_light_pedestal + 2.0 * (yy - h / 2.0) + 1.5 * (xx - w / 2.0)
            frame = frame - transit_depth * psf - grad
        frame += rng.normal(0.0, 0.8, size=(h, w))
        flux[i] = frame

    quality = np.zeros(n_cad, dtype=np.int32)
    # Include high QLP bit (2**29) that must NOT be dropped by 17087 mask
    quality[5:10] = 2**29

    flux_bkg = np.full((n_cad, h, w), 50.0, dtype=np.float32)
    pos_corr1 = np.zeros(n_cad, dtype=np.float32)
    pos_corr2 = np.zeros(n_cad, dtype=np.float32)

    prim = fits.PrimaryHDU()
    prim.header["SECTOR"] = 97

    cols = [
        fits.Column(name="TIME", format="D", array=t),
        fits.Column(name="FLUX", format=f"{h * w}E", dim=f"({w},{h})", array=flux),
        fits.Column(name="FLUX_BKG", format=f"{h * w}E", dim=f"({w},{h})", array=flux_bkg),
        fits.Column(name="QUALITY", format="J", array=quality),
        fits.Column(name="POS_CORR1", format="E", array=pos_corr1),
        fits.Column(name="POS_CORR2", format="E", array=pos_corr2),
    ]
    tbl_hdu = fits.BinTableHDU.from_columns(cols, name="PIXELS")

    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crpix = [(w + 1) / 2.0, (h + 1) / 2.0]  # 1-indexed center -> pixel ((w-1)/2, (h-1)/2)
    wcs.wcs.crval = [wcs_ra, wcs_dec]
    wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]

    ap_arr = np.full((h, w), aperture_val, dtype=np.int32)
    ap_hdu = fits.ImageHDU(data=ap_arr, header=wcs.to_header(), name="APERTURE")
    return fits.HDUList([prim, tbl_hdu, ap_hdu])


class TestTpfDiffAndPlotting(unittest.TestCase):
    def test_compute_diff_image_on_target_and_background_subtraction(self):
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        hdul = _make_synthetic_tesscut_hdul(
            shape=(11, 11),
            wcs_ra=95.0,
            wcs_dec=-68.0,
            star_row=5.0,
            star_col=5.0,
            scattered_light_pedestal=150.0,
        )
        cand = {
            "tic": 111222333,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "pmra": 0.0,
            "pmdec": 0.0,
            "transit_type": "MULTI-TRANSIT",
            "period_d": 3.0,
            "epoch_btjd": 3510.0,
            "duration_hr": 3.0,
        }
        res = compute_diff_image_from_hdul(hdul, cand, sector=97)
        self.assertEqual(res["tpf_sector"], 97)
        self.assertEqual(res["tpf_flag"], "ON-TARGET")
        self.assertLess(res["tpf_offset_px"], 0.50)
        self.assertGreaterEqual(res["tpf_diff_snr"], 3.0)
        # Outer ring median after background subtraction should be ~0
        diff = res["diff_img"]
        outer = np.concatenate([diff[0, :], diff[-1, :], diff[1:-1, 0], diff[1:-1, -1]])
        self.assertLess(abs(float(np.nanmedian(outer))), 10.0)

    def test_compute_diff_image_off_target_neb_rejection(self):
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        # Eclipsing neighbor is 2.2 pixels away from center target (5.0, 5.0)
        hdul = _make_synthetic_tesscut_hdul(
            shape=(11, 11),
            wcs_ra=95.0,
            wcs_dec=-68.0,
            star_row=7.2,
            star_col=5.0,
            scattered_light_pedestal=20.0,
        )
        cand = {
            "tic": 111222334,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "pmra": 0.0,
            "pmdec": 0.0,
            "transit_type": "MULTI-TRANSIT",
            "period_d": 3.0,
            "epoch_btjd": 3510.0,
            "duration_hr": 3.0,
        }
        res = compute_diff_image_from_hdul(hdul, cand, sector=97)
        self.assertGreater(res["tpf_offset_px"], 0.50)
        self.assertNotEqual(res["tpf_flag"], "ON-TARGET")

    def test_compute_diff_image_proper_motion_shift(self):
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        j2000_ra = 95.0
        j2000_dec = -68.0
        pmra = 1500.0   # mas/yr -> ~37.5" over 25 yr (~1.8 pixels!)
        pmdec = -1000.0

        epoch_btjd = 3510.0
        t_obs = Time(epoch_btjd + 2457000.0, format="jd", scale="tdb")
        c_j2000 = SkyCoord(
            ra=j2000_ra * u.deg,
            dec=j2000_dec * u.deg,
            pm_ra_cosdec=pmra * u.mas / u.yr,
            pm_dec=pmdec * u.mas / u.yr,
            obstime=Time("J2000"),
        )
        c_obs = c_j2000.apply_space_motion(new_obstime=t_obs)

        # Put WCS center & PSF at the epoch-propagated sky coordinates
        hdul = _make_synthetic_tesscut_hdul(
            shape=(11, 11),
            wcs_ra=float(c_obs.ra.deg),
            wcs_dec=float(c_obs.dec.deg),
            star_row=5.0,
            star_col=5.0,
            scattered_light_pedestal=10.0,
        )
        cand = {
            "tic": 111222335,
            "ra_deg": j2000_ra,
            "dec_deg": j2000_dec,
            "pmra": pmra,
            "pmdec": pmdec,
            "transit_type": "MULTI-TRANSIT",
            "period_d": 3.0,
            "epoch_btjd": epoch_btjd,
            "duration_hr": 3.0,
        }
        res = compute_diff_image_from_hdul(hdul, cand, sector=97)
        self.assertLess(res["tpf_offset_px"], 0.50)
        self.assertEqual(res["tpf_flag"], "ON-TARGET")

    def test_compute_diff_image_non_square_cutout(self):
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        hdul = _make_synthetic_tesscut_hdul(
            shape=(9, 11),
            wcs_ra=95.0,
            wcs_dec=-68.0,
            star_row=4.0,
            star_col=5.0,
            scattered_light_pedestal=10.0,
        )
        cand = {
            "tic": 111222336,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "pmra": 0.0,
            "pmdec": 0.0,
            "transit_type": "SINGLE-TRANSIT",
            "period_d": np.nan,
            "epoch_btjd": 3510.0,
            "duration_hr": 3.0,
        }
        res = compute_diff_image_from_hdul(hdul, cand, sector=97)
        self.assertEqual(res["diff_img"].shape, (9, 11))
        self.assertLess(res["tpf_offset_px"], 0.50)

    def test_plotting_writes_valid_pngs_with_synthetic_aperture(self):
        from qlp_exoplanet_hunt import plotting
        from qlp_exoplanet_hunt.tpf_diff import compute_diff_image_from_hdul

        hdul = _make_synthetic_tesscut_hdul(aperture_val=1)  # (aperture & 2) == 0 -> synthetic 2.5 px circle
        t = np.linspace(3500.0, 3527.0, 1200)
        det_flux = 1.0 - np.where(np.abs(((t - 3510.0) % 3.0) - 1.5) > 1.44, 0.005, 0.0)
        sap_flux = det_flux.copy()
        bkg = np.zeros_like(t)
        bad = np.zeros(len(t), dtype=bool)
        lc_bundle = {
            "tic": 111222333,
            "t": t,
            "det_flux": det_flux,
            "sap_flux": sap_flux,
            "bkg": bkg,
            "bad": bad,
            "sector": np.full(len(t), 97),
            "segments": [{
                "sector": 97, "t": t, "det_flux": det_flux, "sap_flux": sap_flux,
                "bkg": bkg, "bad": bad, "cadence_days": t[1] - t[0],
            }],
        }
        cand = {
            "tic": 111222333,
            "sectors": "97",
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "tmag": 11.4,
            "teff": 3600.0,
            "radius_rsun": 0.45,
            "pmra": 0.0,
            "pmdec": 0.0,
            "transit_type": "MULTI-TRANSIT",
            "n_transits": 8,
            "period_d": 3.0,
            "epoch_btjd": 3510.0,
            "duration_hr": 3.0,
            "depth_ppm": 5000.0,
            "rp_rearth": 3.4,
            "snr": 14.0,
            "bls_sde": 11.2,
            "odd_even_sig": 0.3,
            "sec_snr": 0.4,
        }
        diff_res = compute_diff_image_from_hdul(hdul, cand, sector=97)
        gaia_df = pd.DataFrame([
            {"ra": 95.0, "dec": -68.0, "phot_g_mean_mag": 11.8, "sep_arcsec": 0.1},
            {"ra": 95.008, "dec": -68.004, "phot_g_mean_mag": 15.2, "sep_arcsec": 18.0},
        ])

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            lc_png = tmp / "tic_111222333_s97_lc.png"
            tpf_png = tmp / "tic_111222333_s97_tpf.png"

            plotting.make_4panel_lc_plot(cand, lc_bundle, lc_png)
            plotting.make_tpf_diff_plot(diff_res, cand, gaia_df, tpf_png)

            for png in (lc_png, tpf_png):
                self.assertTrue(png.exists())
                self.assertGreater(png.stat().st_size, 1000)
                with open(png, "rb") as fh:
                    self.assertEqual(fh.read(8), b"\x89PNG\r\n\x1a\n")


class TestDossiersAndTables(unittest.TestCase):
    def _sample_row(self, *, tic: int, transit_type: str = "MULTI-TRANSIT", vet_status: str = "PASS") -> dict:
        epoch_btjd = 3510.25
        period_d = 4.125 if transit_type == "MULTI-TRANSIT" else np.nan
        return {
            "tic": tic,
            "sectors": "97,98",
            "ra_deg": 95.1234,
            "dec_deg": -68.5678,
            "ra_hms": "06h20m29.62s",
            "dec_dms": "-68d34m04.1s",
            "tmag": 11.4,
            "teff": 3620.0,
            "radius_rsun": 0.44,
            "transit_type": transit_type,
            "n_transits": 12 if transit_type == "MULTI-TRANSIT" else 1,
            "period_d": period_d,
            "epoch_btjd": epoch_btjd,
            "epoch_bjd_tdb": epoch_btjd + 2457000.0,
            "duration_hr": 2.6,
            "depth_ppm": 4500.0,
            "depth_err_ppm": 210.0,
            "rp_rearth": 3.2,
            "snr": 15.4,
            "bls_sde": 11.8 if transit_type == "MULTI-TRANSIT" else np.nan,
            "oot_sigma_ppm": 410.0,
            "v_ratio": 1.08,
            "sym_ratio": 1.05,
            "sap_depth_ppm": 4420.0,
            "sap_depth_sig": 13.1,
            "sap_det_ratio": 0.98,
            "bkg_shift": 0.12,
            "bkg_sig": 0.45,
            "bkg_peak_sig": 1.2,
            "oot_step_ppm": 95.0,
            "edge_dist_hr": 42.0,
            "min_gap_dist_hr": 30.0,
            "odd_depth_ppm": 4520.0,
            "even_depth_ppm": 4480.0,
            "odd_even_diff_frac": 0.009,
            "odd_even_sig": 0.15,
            "sec_depth_ppm": 120.0,
            "sec_snr": 0.6,
            "sap_centroid_px": 0.01,
            "sap_centroid_sig": 0.5,
            "tpf_sector": 97,
            "tpf_offset_px": 0.14,
            "tpf_offset_arcsec": 2.94,
            "tpf_diff_snr": 10.4,
            "tpf_ra_deg": 95.1235,
            "tpf_dec_deg": -68.5679,
            "tpf_flag": "ON-TARGET",
            "simbad_status": "OK",
            "simbad_main_id": "NOT_IN_SIMBAD",
            "simbad_otype": "",
            "simbad_sep_arcsec": np.nan,
            "gaia_status": "OK",
            "gaia_source_id": "4650000000001",
            "gaia_ruwe": 1.03,
            "gaia_gmag": 11.9,
            "gaia_mg": 8.8,
            "gaia_bprp": 2.1,
            "gaia_bright_nb_21arcsec": 0,
            "gaia_bright_nb_42arcsec": 0,
            "gaia_worst_nb": "",
            "exofop_status": "TOI=0,cTOI=0",
            "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
            "vet_status": vet_status,
            "reject_reasons": "" if vet_status == "PASS" else "TPF_OFFSET",
            "clean_score": 14.2,
            "lc_plot_path": f"plots/tic_{tic}_s97_98_lc.png",
            "tpf_plot_path": f"plots/tic_{tic}_s97_tpf.png",
            "dossier_md_path": f"dossiers/TIC_{tic}/dossier.md",
            "ctoi_payload_path": f"dossiers/TIC_{tic}/ctoi_submission.json",
        }

    def test_write_all_dossiers_and_tables_schema_and_ctoi_defaults(self):
        from qlp_exoplanet_hunt import dossiers

        row_multi = self._sample_row(tic=10001001, transit_type="MULTI-TRANSIT", vet_status="PASS")
        row_single = self._sample_row(tic=10002002, transit_type="SINGLE-TRANSIT", vet_status="PASS")
        row_rej = self._sample_row(tic=10003003, transit_type="MULTI-TRANSIT", vet_status="REJECT")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            dossiers.write_all_dossiers_and_tables(
                [row_multi, row_single],
                [row_multi, row_single, row_rej],
                out_dir=out_dir,
            )

            vetted_csv = out_dir / "vetted_qlp_exoplanets.csv"
            audit_csv = out_dir / "vetting_audit.csv"
            readme_md = out_dir / "dossiers" / "README_INDEX.md"
            ctoi_csv = out_dir / "dossiers" / "exofop_ctoi_upload.csv"

            self.assertTrue(vetted_csv.exists())
            self.assertTrue(audit_csv.exists())
            self.assertTrue(readme_md.exists())
            self.assertTrue(ctoi_csv.exists())

            with open(vetted_csv, newline="", encoding="utf-8") as fh:
                reader = list(csv.reader(fh))
                self.assertEqual(reader[0], SPEC_CSV_COLUMNS)
                self.assertEqual(len(reader), 3)  # header + 2 PASS rows

            with open(audit_csv, newline="", encoding="utf-8") as fh:
                reader = list(csv.reader(fh))
                self.assertEqual(reader[0], SPEC_CSV_COLUMNS)
                self.assertEqual(len(reader), 4)  # header + 3 audit rows

            with open(ctoi_csv, newline="", encoding="utf-8") as fh:
                dict_reader = list(csv.DictReader(fh))
                self.assertEqual(list(dict_reader[0].keys()), CTOI_CSV_COLUMNS)
                self.assertEqual(len(dict_reader), 2)
                for c_row in dict_reader:
                    self.assertEqual(c_row["User Disposition"], "PC")
                    self.assertEqual(c_row["Discovery Data Source"], "TESS QLP FFI")
                    self.assertAlmostEqual(float(c_row["Transit Epoch (BJD)"]), 3510.25 + 2457000.0, places=4)
                    if c_row["TIC ID"] == "10002002":
                        self.assertEqual(c_row["Period (days)"], "")
                        self.assertNotEqual(c_row["Period (days)"].lower(), "nan")

            for tic in (10001001, 10002002):
                d_md = out_dir / "dossiers" / f"TIC_{tic}" / "dossier.md"
                c_json = out_dir / "dossiers" / f"TIC_{tic}" / "ctoi_submission.json"
                self.assertTrue(d_md.exists())
                self.assertTrue(c_json.exists())
                payload = json.loads(c_json.read_text(encoding="utf-8"))
                self.assertEqual(int(payload.get("tic", payload.get("exofop_ctoi_fields", {}).get("TIC ID"))), tic)
                ctoi_fields = payload.get("exofop_ctoi_fields", payload)
                self.assertEqual(ctoi_fields["User Disposition"], "PC")
                self.assertEqual(ctoi_fields["Discovery Data Source"], "TESS QLP FFI")

    def test_write_all_dossiers_and_tables_zero_rows_clean_handling(self):
        from qlp_exoplanet_hunt import dossiers

        row_rej = self._sample_row(tic=10003003, transit_type="MULTI-TRANSIT", vet_status="REJECT")
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            dossiers.write_all_dossiers_and_tables([], [row_rej], out_dir=out_dir)

            vetted_csv = out_dir / "vetted_qlp_exoplanets.csv"
            ctoi_csv = out_dir / "dossiers" / "exofop_ctoi_upload.csv"
            readme_md = out_dir / "dossiers" / "README_INDEX.md"

            self.assertTrue(vetted_csv.exists())
            self.assertTrue(ctoi_csv.exists())
            self.assertTrue(readme_md.exists())

            with open(vetted_csv, newline="", encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
                self.assertEqual(rows[0], SPEC_CSV_COLUMNS)
                self.assertEqual(len(rows), 1)  # header only

            with open(ctoi_csv, newline="", encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
                self.assertEqual(rows[0], CTOI_CSV_COLUMNS)
                self.assertEqual(len(rows), 1)  # header only


class TestRevetCheckpointEndToEnd(unittest.TestCase):
    def test_run_hunt_revet_checkpoint_offline_end_to_end(self):
        import io
        from unittest.mock import MagicMock, patch
        import requests
        from astropy.table import Table
        from qlp_exoplanet_hunt import catalogs, run_hunt, tpf_diff

        def make_resp(status_code: int = 200, text: str = "", content: bytes | None = None) -> requests.Response:
            r = requests.Response()
            r.status_code = status_code
            r._content = content if content is not None else text.encode("utf-8")
            r.encoding = "utf-8"
            r.headers = requests.structures.CaseInsensitiveDict({})
            r.url = "https://example.test"
            return r

        def make_qlp_bytes(sector: int, t0_start: float) -> bytes:
            cad_d = 600.0 / 86400.0
            n_pts = 3900  # ~27.1 d
            t = t0_start + np.arange(n_pts, dtype=np.float64) * cad_d
            period_d = 3.25
            epoch = 3510.0
            dur_d = 2.4 / 24.0
            dt = (t - epoch) - np.round((t - epoch) / period_d) * period_d
            u_tr = np.abs(dt) / (0.5 * dur_d)
            in_tr = u_tr <= 1.0
            prof = np.where(u_tr <= 0.80, 1.0, np.clip((1.0 - u_tr) / 0.20, 0.0, 1.0))
            dip = np.where(in_tr, 0.0045 * prof, 0.0)
            rng = np.random.default_rng(700 + sector)
            det = 1.0 - dip + rng.normal(0.0, 280e-6, size=n_pts)
            sap = 10000.0 * (1.0 - dip + rng.normal(0.0, 280e-6, size=n_pts))
            err = np.full(n_pts, 280e-6, dtype=np.float64)
            qual = np.zeros(n_pts, dtype=np.int64)
            sx = 500.0 + rng.normal(0.0, 0.01, size=n_pts)
            sy = 300.0 + rng.normal(0.0, 0.01, size=n_pts)
            bkg = 100.0 + 150.0 * np.sin(2.0 * np.pi * (t - t0_start) / 13.7) + rng.normal(0.0, 0.8, size=n_pts)

            hdr = fits.Header({"TICID": 1003, "SECTOR": sector, "RA_OBJ": 95.0, "DEC_OBJ": -68.0})
            cols = [
                fits.Column(name="TIME", format="D", array=t),
                fits.Column(name="CADENCENO", format="J", array=np.arange(n_pts, dtype=np.int32)),
                fits.Column(name="SAP_FLUX", format="E", array=sap),
                fits.Column(name="DET_FLUX", format="E", array=det),
                fits.Column(name="DET_FLUX_ERR", format="E", array=err),
                fits.Column(name="QUALITY", format="K", array=qual),
                fits.Column(name="SAP_X", format="E", array=sx),
                fits.Column(name="SAP_Y", format="E", array=sy),
                fits.Column(name="SAP_BKG", format="E", array=bkg),
            ]
            hdul = fits.HDUList([fits.PrimaryHDU(header=hdr), fits.BinTableHDU.from_columns(cols, name="LIGHTCURVE")])
            buf = io.BytesIO()
            hdul.writeto(buf)
            return buf.getvalue()

        s97_bytes = make_qlp_bytes(97, 3500.0)
        s98_bytes = make_qlp_bytes(98, 3527.5)
        hdul_97 = _make_synthetic_tesscut_hdul(
            shape=(11, 11), epoch_btjd=3510.0, period_d=3.25, duration_hr=2.4,
            wcs_ra=95.0, wcs_dec=-68.0, star_row=5.0, star_col=5.0,
        )

        exofop_csv = "TIC ID,TOI\n" + "\n".join(f"{900000 + i},{i}.01" for i in range(1100)) + "\n"
        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        def fake_http(url, **kwargs):
            if "download_toi" in url or "download_ctoi" in url:
                return make_resp(200, text=exofop_csv)
            if "s0097" in url:
                return make_resp(200, content=s97_bytes)
            if "s0098" in url:
                return make_resp(200, content=s98_bytes)
            if "target.php" in url:
                return make_resp(200, text="<html><body>No TOI or cTOI</body></html>")
            if "simbad.harvard.edu" in url:
                return make_resp(200, text="main_id,otype,otype_txt,sep_arcsec\n")
            if "gea.esac.esa.int" in url or "noirlab" in url or "tapvizier" in url:
                return make_resp(
                    200,
                    text=(
                        "source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,ruwe,sep_arcsec\n"
                        "4650000001003,95.0,-68.0,11.8,2.1,30.0,1.03,0.1\n"
                    ),
                )
            return make_resp(404, text="Not Found")

        sess.get.side_effect = fake_http
        sess.post.side_effect = fake_http

        tic_tbl = Table({
            "ID": [1003], "ra": [95.0], "dec": [-68.0], "Tmag": [11.4],
            "Teff": [3620.0], "rad": [0.44], "GAIA": ["4650000001003"],
            "pmRA": [0.0], "pmDEC": [0.0], "d": [33.0],
        })

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            ckpt_dir = tmp_root / "data" / "checkpoints"
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            ckpt_path = ckpt_dir / "scan_checkpoint.jsonl"
            initial_records = [
                {"tic": 1001, "sectors": [97, 98], "status": "NO_LC", "audit_row": None},
                {"tic": 1002, "sectors": [97], "status": "NO_TRANSIT", "audit_row": None},
                {
                    "tic": 1003,
                    "sectors": [97, 98],
                    "status": "VETTED",
                    "audit_row": {"tic": 1003, "sectors": "97,98", "vet_status": "REJECT", "reject_reasons": "PULSATOR"},
                },
            ]
            ckpt_path.write_text("\n".join(json.dumps(r) for r in initial_records) + "\n", encoding="utf-8")

            seen_query_ids: list[list[int]] = []
            orig_query_by_ids = catalogs.query_tic_by_ids

            def spy_query_by_ids(tic_ids, **kwargs):
                seen_query_ids.append(list(tic_ids))
                return orig_query_by_ids(tic_ids, **kwargs)

            orig_run_tpf = tpf_diff.run_tesscut_diff_image

            def tmp_cache_tpf(cand, **kwargs):
                kwargs["cache_dir"] = tmp_root / "data" / "tesscut"
                return orig_run_tpf(cand, **kwargs)

            with (
                patch.object(run_hunt, "HUNT_ROOT", tmp_root),
                patch.object(run_hunt, "PLOTS_DIR", tmp_root / "plots"),
                patch.object(run_hunt, "TESSCUT_DIR", tmp_root / "data" / "tesscut"),
                patch.object(run_hunt, "CACHE_DIR", tmp_root / "data" / "cache"),
                patch.object(run_hunt, "create_session", return_value=sess),
                patch.object(catalogs, "query_tic_by_ids", side_effect=spy_query_by_ids),
                patch("astroquery.mast.Catalogs.query_criteria", return_value=tic_tbl),
                patch("astroquery.mast.Tesscut.get_cutouts", return_value=[hdul_97]),
                patch.object(tpf_diff, "run_tesscut_diff_image", side_effect=tmp_cache_tpf),
            ):
                rc = run_hunt.main([
                    "--revet-checkpoint",
                    "--checkpoint-file", str(ckpt_path),
                    "--max-workers", "2",
                ])

            self.assertEqual(rc, 0)
            self.assertEqual(seen_query_ids, [[1003]])
            self.assertEqual(list(ckpt_dir.glob("*.tmp*")), [])

            lines = [json.loads(ln) for ln in ckpt_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
            by_tic = {int(rec["tic"]): rec for rec in lines}
            self.assertEqual(by_tic[1001]["status"], "NO_LC")
            self.assertEqual(by_tic[1002]["status"], "NO_TRANSIT")
            self.assertEqual(by_tic[1003]["status"], "VETTED")
            self.assertEqual(by_tic[1003]["audit_row"]["vet_status"], "PASS")

            self.assertTrue((tmp_root / "vetted_qlp_exoplanets.csv").exists())
            self.assertTrue((tmp_root / "vetting_audit.csv").exists())
            self.assertTrue((tmp_root / "dossiers" / "exofop_ctoi_upload.csv").exists())
            self.assertTrue((tmp_root / "dossiers" / "TIC_1003" / "dossier.md").exists())
            self.assertTrue((tmp_root / "dossiers" / "TIC_1003" / "ctoi_submission.json").exists())
            tpf_sec = by_tic[1003]["audit_row"]["tpf_sector"]
            self.assertIn(int(tpf_sec), (97, 98))
            self.assertTrue((tmp_root / "plots" / "tic_1003_s97_98_lc.png").exists())
            self.assertTrue((tmp_root / "plots" / f"tic_1003_s{tpf_sec}_tpf.png").exists())


if __name__ == "__main__":
    unittest.main()
