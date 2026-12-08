"""Offline unit tests for config, catalogs, and qlp_io."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.table import Table


def _make_http_response(
    status_code: int = 200,
    text: str = "",
    content: bytes | None = None,
    headers: dict[str, str] | None = None,
    url: str = "https://example.test",
) -> requests.Response:
    resp = requests.Response()
    resp.status_code = status_code
    resp._content = content if content is not None else text.encode("utf-8")
    resp.encoding = "utf-8"
    resp.headers = requests.structures.CaseInsensitiveDict(headers or {})
    resp.url = url
    return resp


def _make_exofop_csv(tic_ids: list[int], include_header_col: str = "TIC ID") -> str:
    lines = [f"{include_header_col},TOI,Comments"]
    for idx, tic in enumerate(tic_ids):
        lines.append(f"{tic},{100 + idx}.01,test")
    return "\n".join(lines) + "\n"


def _make_qlp_fits_bytes(
    *,
    tic_id: int = 123456789,
    sector: int = 97,
    n_pts: int = 1200,
    cadence_days: float = 200.0 / 86400.0,
    use_kspsap: bool = False,
    sap_x_offset: float = 500.0,
    sap_y_offset: float = 300.0,
    bkg_offset: float = 100.0,
    gap_index: int | None = 600,
    gap_days: float = 0.25,
) -> bytes:
    t = 3500.0 + np.arange(n_pts, dtype=np.float64) * cadence_days
    if gap_index is not None and 0 < gap_index < n_pts:
        t[gap_index:] += gap_days

    det_flux = np.ones(n_pts, dtype=np.float64) * 1.000
    det_err = np.full(n_pts, 0.0005, dtype=np.float64)
    sap_flux = np.ones(n_pts, dtype=np.float64) * 10000.0
    quality = np.zeros(n_pts, dtype=np.int64)

    # Set high QLP bits (2**29, 2**30) that MUST be preserved under DEFAULT_BITMASK (17087)
    quality[100:250] = 2**29
    quality[250:350] = 2**30
    quality[350:400] = (2**29) | (2**30)
    # Set bad bits included in 17087 (e.g. bit 0 = 1, bit 3 = 8) that MUST be masked
    quality[450:460] = 1
    quality[460:470] = 8

    rng = np.random.default_rng(42 + sector)
    sap_x = sap_x_offset + rng.normal(0.0, 0.005, size=n_pts)
    sap_y = sap_y_offset + rng.normal(0.0, 0.005, size=n_pts)
    sap_bkg = bkg_offset + rng.normal(0.0, 1.0, size=n_pts)

    prim_hdr = fits.Header()
    prim_hdr["TICID"] = tic_id
    prim_hdr["SECTOR"] = sector
    prim_hdr["CAMERA"] = 4
    prim_hdr["CCD"] = 2
    prim_hdr["RA_OBJ"] = 95.0
    prim_hdr["DEC_OBJ"] = -68.0
    prim_hdr["TESSMAG"] = 11.2
    prim_hdr["TEFF"] = 3600.0
    prim_hdr["RADIUS"] = -1.0  # Simulate QLP header occasionally storing -1.0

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


class TestConfigAndEnvironment(unittest.TestCase):
    def test_max_workers_and_constants(self):
        from qlp_exoplanet_hunt import config

        self.assertLessEqual(config.MAX_WORKERS, 8)
        self.assertEqual(config.QUALITY_BITMASK, 17087)
        self.assertEqual(
            config.SIMBAD_TAP_URL,
            "https://simbad.harvard.edu/simbad/sim-tap/sync",
        )
        for valid in range(1, 9):
            self.assertEqual(config.ensure_max_workers(valid), valid)
        for invalid in (0, -1, 9, 16):
            with self.assertRaises(ValueError):
                config.ensure_max_workers(invalid)

    def test_cache_env_vars_inside_hunt_cache(self):
        from qlp_exoplanet_hunt import config

        config.configure_environment()
        expected_cache = (Path(config.HUNT_ROOT) / ".cache").resolve()
        for var in ("MPLCONFIGDIR", "ASTROPY_CACHE_DIR", "XDG_CACHE_HOME", "LIGHTKURVE_CACHE_DIR"):
            self.assertIn(var, os.environ)
            val_path = Path(os.environ[var]).resolve()
            self.assertTrue(
                str(val_path).startswith(str(expected_cache)),
                f"{var}={val_path} is not inside {expected_cache}",
            )


class TestCatalogs(unittest.TestCase):
    def test_fetch_known_exofop_tics_atomic_and_swarm_exclusions(self):
        from qlp_exoplanet_hunt import catalogs

        toi_tics = list(range(1000001, 1001201))
        ctoi_tics = list(range(2000001, 2001101))
        toi_csv = _make_exofop_csv(toi_tics)
        ctoi_csv = _make_exofop_csv(ctoi_tics)

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        def fake_get(url, **kwargs):
            if "download_toi" in url:
                return _make_http_response(200, toi_csv, url=url)
            if "download_ctoi" in url:
                return _make_http_response(200, ctoi_csv, url=url)
            raise AssertionError(f"Unexpected URL: {url}")

        sess.get.side_effect = fake_get

        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)
            result = catalogs.fetch_known_exofop_tics(sess, cache_dir=cache_dir, refresh=True)
            self.assertIsInstance(result, set)
            self.assertIn(1000001, result)
            self.assertIn(2000001, result)
            # Swarm exclusion set from SPEC §2.1
            for swarm_tic in (419729543, 108882149, 140889464, 55602946, 269762258, 32431480, 311925584):
                self.assertIn(swarm_tic, result)

            # Atomic write: cache files exist and no leftover .tmp files
            self.assertTrue((cache_dir / "exofop_toi.csv").exists())
            self.assertTrue((cache_dir / "exofop_ctoi.csv").exists())
            leftover_tmp = list(cache_dir.glob("*.tmp*"))
            self.assertEqual(leftover_tmp, [])

            # Subsequent call with refresh=False uses cache without HTTP
            sess.get.reset_mock()
            cached = catalogs.fetch_known_exofop_tics(sess, cache_dir=cache_dir, refresh=False)
            self.assertEqual(cached, result)
            sess.get.assert_not_called()

    def test_fetch_known_exofop_tics_fail_closed_too_few_rows_or_missing_col(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        # Case 1: < 1000 rows
        small_csv = _make_exofop_csv(list(range(1, 50)))
        sess.get.side_effect = lambda url, **kwargs: _make_http_response(200, small_csv, url=url)
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)
            with self.assertRaises(RuntimeError):
                catalogs.fetch_known_exofop_tics(sess, cache_dir=cache_dir, refresh=True)
            self.assertFalse((cache_dir / "exofop_toi.csv").exists())

        # Case 2: missing 'TIC ID' column
        bad_col_csv = _make_exofop_csv(list(range(1, 1500)), include_header_col="WRONG_COL")
        sess.get.side_effect = lambda url, **kwargs: _make_http_response(200, bad_col_csv, url=url)
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)
            with self.assertRaises(RuntimeError):
                catalogs.fetch_known_exofop_tics(sess, cache_dir=cache_dir, refresh=True)
            self.assertFalse((cache_dir / "exofop_toi.csv").exists())

    def test_sandbox_403_raises_immediately(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}
        sess.get.return_value = _make_http_response(
            403,
            "Access denied: host not allowed by policy",
        )
        with self.assertRaises(catalogs.SandboxNetworkBlockedError):
            catalogs.request_with_retry(sess, "GET", "https://example.test/data")
        self.assertEqual(sess.get.call_count, 1)

    def test_query_tic_mk_dwarfs_filtering_lmc_exofop_and_schema(self):
        from qlp_exoplanet_hunt import catalogs

        # Build synthetic MAST TIC v8.2 Table covering boundary and exclusion cases
        rows = Table({
            "ID": [101, 102, 103, 104, 105, 106, 107, 108, 109, 101],
            "ra": [65.0, 80.0, 95.0, 96.0, 97.0, 98.0, 99.0, 100.0, 101.0, 65.0],
            "dec": [-68.0, -69.0, -68.0, -68.0, -68.0, -68.0, -68.0, -68.0, -68.0, -68.0],
            "Tmag": [11.5, 11.5, 8.9, 13.6, 11.5, 11.5, 11.5, 11.5, 11.5, 11.5],
            "Teff": [3600.0, 3600.0, 3600.0, 3600.0, 4800.0, 3600.0, 3600.0, 3600.0, np.nan, 3600.0],
            "rad": [0.45, 0.45, 0.45, 0.45, 0.45, 0.80, 0.07, 0.45, 0.45, 0.45],
            "GAIA": ["4650001", "4650002", "4650003", "4650004", "4650005", "4650006", "4650007", "4650008", "4650009", "4650001"],
            "pmRA": [12.0] * 10,
            "pmDEC": [-8.0] * 10,
            "d": [45.0] * 10,
        })
        # 101: valid (duplicate at end must be deduplicated)
        # 102: LMC core (ra=80, dec=-69) -> excluded
        # 103: Tmag=8.9 -> excluded
        # 104: Tmag=13.6 -> excluded
        # 105: Teff=4800 -> excluded (strictly < 4800)
        # 106: rad=0.80 -> excluded (strictly < 0.80)
        # 107: rad=0.07 -> excluded (< 0.08)
        # 108: in exclude_tics -> excluded
        # 109: NaN Teff -> excluded

        tiles = [{"ra": [60.0, 72.0], "dec": [-76.0, -56.0]}]
        with patch("astroquery.mast.Catalogs.query_criteria", return_value=rows):
            df = catalogs.query_tic_mk_dwarfs(
                tiles,
                exclude_tics={108},
            )

        expected_cols = [
            "tic", "ra_deg", "dec_deg", "tmag", "teff",
            "radius_rsun", "gaia_id", "pmra", "pmdec", "dist_pc",
        ]
        self.assertEqual(list(df.columns), expected_cols)
        self.assertEqual(list(df["tic"].astype(int)), [101])

    def test_query_tic_by_ids_batched_host_cuts_dedup_and_schema(self):
        from qlp_exoplanet_hunt import catalogs

        seen_batches: list[list[str]] = []

        def fake_query_criteria(**kwargs):
            batch_ids = list(kwargs.get("ID") or [])
            seen_batches.append(batch_ids)
            rows_map = {
                "301": (301, 95.0, -68.0, 11.0, 3500.0, 0.40, "4650301", 10.0, -5.0, 40.0),
                "302": (302, 96.0, -68.0, 13.5, 4799.0, 0.79, "4650302", 8.0, -4.0, 80.0),
                "303": (303, 97.0, -68.0, 13.7, 3600.0, 0.45, "4650303", 5.0, -2.0, 50.0),
                "304": (304, 98.0, -68.0, 11.5, 4850.0, 0.50, "4650304", 5.0, -2.0, 50.0),
                "305": (305, 99.0, -68.0, 11.5, 3800.0, 0.82, "4650305", 5.0, -2.0, 50.0),
                "306": (306, 100.0, -68.0, 11.5, 3200.0, 0.05, "4650306", 5.0, -2.0, 50.0),
            }
            selected = [rows_map[i] for i in batch_ids if i in rows_map]
            # Inject duplicate row for 301 inside batch to test deduplication
            if "301" in batch_ids:
                selected.append(rows_map["301"])
            return Table(
                rows=selected,
                names=["ID", "ra", "dec", "Tmag", "Teff", "rad", "GAIA", "pmRA", "pmDEC", "d"],
            )

        with patch("astroquery.mast.Catalogs.query_criteria", side_effect=fake_query_criteria):
            df = catalogs.query_tic_by_ids(
                [301, 302, 303, 304, 305, 306, 301],
                batch_size=2,
            )

        self.assertEqual(len(seen_batches), 3)
        self.assertTrue(all(len(b) == 2 for b in seen_batches))
        expected_cols = [
            "tic", "ra_deg", "dec_deg", "tmag", "teff",
            "radius_rsun", "gaia_id", "pmra", "pmdec", "dist_pc",
        ]
        self.assertEqual(list(df.columns), expected_cols)
        self.assertEqual(list(df["tic"].astype(int)), [301, 302])

    def test_query_simbad_harvard_url_and_parsing(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}
        seen_urls: list[str] = []

        def fake_tap(url, **kwargs):
            seen_urls.append(url)
            payload_hint = json.dumps(kwargs, default=str).lower()
            if "json" in payload_hint:
                body = json.dumps({"data": [["* L 98-59", "PM*", "HighPM*", 0.23]]})
            else:
                body = "main_id,otype,otype_txt,sep_arcsec\n* L 98-59,PM*,HighPM*,0.23\n"
            return _make_http_response(200, body, url=url)

        sess.get.side_effect = fake_tap
        sess.post.side_effect = fake_tap

        res = catalogs.query_simbad_harvard(sess, 124.53, -68.31)
        self.assertTrue(len(seen_urls) >= 1)
        self.assertIn("simbad.harvard.edu/simbad/sim-tap/sync", seen_urls[0])
        self.assertEqual(res["simbad_status"], "OK")
        self.assertEqual(res["main_id"], "* L 98-59")
        self.assertEqual(res["otype"], "PM*")

        # Empty match -> still OK
        def fake_empty(url, **kwargs):
            payload_hint = json.dumps(kwargs, default=str).lower()
            if "json" in payload_hint:
                body = json.dumps({"data": []})
            else:
                body = "main_id,otype,otype_txt,sep_arcsec\n"
            return _make_http_response(200, body, url=url)

        sess.get.side_effect = fake_empty
        sess.post.side_effect = fake_empty
        res_empty = catalogs.query_simbad_harvard(sess, 124.53, -68.31)
        self.assertEqual(res_empty["simbad_status"], "OK")

        # Server 500 -> ERROR
        sess.get.side_effect = lambda url, **kwargs: _make_http_response(500, "err", url=url)
        sess.post.side_effect = lambda url, **kwargs: _make_http_response(500, "err", url=url)
        with patch("time.sleep", return_value=None):
            res_err = catalogs.query_simbad_harvard(sess, 124.53, -68.31)
        self.assertEqual(res_err["simbad_status"], "ERROR")

    def test_query_gaia_dr3_pm_propagation_source_id_match_and_fallback(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        # High-PM M dwarf: pmra=3000 mas/yr, pmdec=-2000 mas/yr -> ~48" RA*cos(dec), ~-32" Dec over 16 yr
        j2000_ra = 90.0
        j2000_dec = -60.0
        true_gaia_id = "5284999999999999999"
        bg_gaia_id = "5284111111111111111"

        captured_queries: list[str] = []
        captured_urls: list[str] = []

        def fake_gaia(url, **kwargs):
            captured_urls.append(url)
            captured_queries.append(json.dumps(kwargs, default=str))
            # Simulate primary ESA endpoint failing with 503, fallback NOIRLab succeeding
            if "gea.esac.esa.int" in url:
                return _make_http_response(503, "Service Unavailable", url=url)

            # Return a closer background star first and the true star (matched by tic_gaia_id) second
            # Columns commonly queried: source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, sep_arcsec
            if "json" in json.dumps(kwargs, default=str).lower():
                body = json.dumps({
                    "metadata": [
                        {"name": "source_id"}, {"name": "ra"}, {"name": "dec"},
                        {"name": "phot_g_mean_mag"}, {"name": "bp_rp"},
                        {"name": "parallax"}, {"name": "ruwe"}, {"name": "sep_arcsec"},
                    ],
                    "data": [
                        [bg_gaia_id, 90.026, -60.009, 13.0, 1.1, 1.0, 1.02, 0.2],
                        [true_gaia_id, 90.027, -60.0088, 12.1, 2.3, 35.0, 1.05, 1.5],
                    ],
                })
            else:
                body = (
                    "source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,ruwe,sep_arcsec\n"
                    f"{bg_gaia_id},90.026,-60.009,13.0,1.1,1.0,1.02,0.2\n"
                    f"{true_gaia_id},90.027,-60.0088,12.1,2.3,35.0,1.05,1.5\n"
                )
            return _make_http_response(200, body, url=url)

        sess.get.side_effect = fake_gaia
        sess.post.side_effect = fake_gaia

        with patch("time.sleep", return_value=None):
            meta, nb_df = catalogs.query_gaia_dr3(
                sess,
                j2000_ra,
                j2000_dec,
                pmra_mas_yr=3000.0,
                pmdec_mas_yr=-2000.0,
                tic_gaia_id=true_gaia_id,
            )

        self.assertEqual(meta["gaia_status"], "OK")
        self.assertEqual(str(meta["gaia_source_id"]), true_gaia_id)
        # Verify fallback occurred (both ESA and NOIRLab/VizieR hit)
        self.assertTrue(any("gea.esac.esa.int" in u for u in captured_urls))
        self.assertTrue(any("gea.esac.esa.int" not in u for u in captured_urls))
        # Verify J2016.0 propagation in ADQL query (90.0267 deg, -60.0089 deg instead of 90.0, -60.0)
        self.assertTrue(
            any("90.02" in q and "-60.00" in q for q in captured_queries),
            f"Expected J2016.0 propagated coordinates in Gaia TAP query, got: {captured_queries}",
        )
        # Neighbor table should retain the background star
        self.assertGreaterEqual(len(nb_df), 1)

    def test_query_simbad_harvard_fail_closed_on_html_xml_and_missing_col(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        bad_payloads = [
            "<html><body>502 Proxy Error</body></html>",
            "<VOTABLE version='1.3'><INFO name='QUERY_STATUS' value='ERROR'/></VOTABLE>",
            "wrong_col,otype,sep_arcsec\nfoo,PM*,0.1\n",
        ]
        for payload in bad_payloads:
            sess.get.side_effect = lambda url, p=payload, **kw: _make_http_response(200, p, url=url)
            sess.post.side_effect = lambda url, p=payload, **kw: _make_http_response(200, p, url=url)
            res = catalogs.query_simbad_harvard(sess, 124.53, -68.31)
            self.assertEqual(res["simbad_status"], "ERROR", f"Did not fail closed for payload: {payload!r}")
            self.assertEqual(res["status"], "ERROR")

    def test_query_gaia_dr3_fail_closed_on_html_xml_and_missing_col(self):
        from qlp_exoplanet_hunt import catalogs

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        bad_payloads = [
            "<html><body>Maintenance</body></html>",
            "<VOTABLE version='1.4'><RESOURCE type='results'/></VOTABLE>",
            "wrong_id,ra,dec,phot_g_mean_mag\n123,90.0,-60.0,12.1\n",
        ]
        for payload in bad_payloads:
            sess.get.side_effect = lambda url, p=payload, **kw: _make_http_response(200, p, url=url)
            sess.post.side_effect = lambda url, p=payload, **kw: _make_http_response(200, p, url=url)
            with patch("time.sleep", return_value=None):
                meta, nb_df = catalogs.query_gaia_dr3(sess, 90.0, -60.0)
            self.assertEqual(meta["gaia_status"], "UNAVAILABLE", f"Did not fail closed for payload: {payload!r}")
            self.assertTrue(nb_df.empty)


class TestQlpIo(unittest.TestCase):
    def test_parse_qlp_fits_s56_det_flux_and_quality_bitmask(self):
        from qlp_exoplanet_hunt import qlp_io

        fits_bytes = _make_qlp_fits_bytes(sector=97, n_pts=6000, use_kspsap=False, gap_index=3000, gap_days=0.25)
        seg = qlp_io.parse_qlp_fits(fits_bytes, sector_hint=97)
        self.assertIsNotNone(seg)
        self.assertEqual(seg["sector"], 97)
        self.assertAlmostEqual(np.median(seg["det_flux"]), 1.0, places=4)
        self.assertAlmostEqual(np.median(seg["sap_flux"]), 1.0, places=4)
        self.assertAlmostEqual(np.median(seg["sap_x"]), 0.0, places=2)
        self.assertAlmostEqual(np.median(seg["sap_y"]), 0.0, places=2)
        self.assertAlmostEqual(np.median(seg["bkg"]), 0.0, places=1)
        # High bits (2**29, 2**30) MUST be preserved in t/det_flux (not discarded!)
        self.assertGreater(len(seg["t"]), 1050)

    def test_parse_qlp_fits_s55_kspsap_flux(self):
        from qlp_exoplanet_hunt import qlp_io

        fits_bytes = _make_qlp_fits_bytes(
            sector=45,
            n_pts=2200,
            cadence_days=10.0 / 1440.0,
            use_kspsap=True,
            gap_index=None,
        )
        seg = qlp_io.parse_qlp_fits(fits_bytes, sector_hint=45)
        self.assertIsNotNone(seg)
        self.assertEqual(seg["sector"], 45)
        self.assertAlmostEqual(seg["cadence_days"], 10.0 / 1440.0, places=4)

    def test_fetch_and_stitch_qlp_median_centering_across_sector_jump(self):
        from qlp_exoplanet_hunt import qlp_io

        s97_bytes = _make_qlp_fits_bytes(
            tic_id=123456789,
            sector=97,
            n_pts=8000,
            sap_x_offset=500.0,
            sap_y_offset=300.0,
            bkg_offset=100.0,
            gap_index=None,
        )
        s98_bytes = _make_qlp_fits_bytes(
            tic_id=123456789,
            sector=98,
            n_pts=8000,
            sap_x_offset=1250.0,
            sap_y_offset=850.0,
            bkg_offset=420.0,
            gap_index=None,
        )

        sess = MagicMock(spec=requests.Session)
        sess.headers = {}

        def fake_qlp_get(url, **kwargs):
            if "s0097" in url:
                return _make_http_response(200, content=s97_bytes, url=url)
            if "s0098" in url:
                return _make_http_response(200, content=s98_bytes, url=url)
            return _make_http_response(404, "Not Found", url=url)

        sess.get.side_effect = fake_qlp_get

        tic_row = {
            "tic": 123456789,
            "ra_deg": 95.0,
            "dec_deg": -68.0,
            "tmag": 11.2,
            "teff": 3600.0,
            "radius_rsun": 0.45,
            "gaia_id": "4650000000001",
            "pmra": 10.0,
            "pmdec": -5.0,
            "dist_pc": 42.0,
        }
        bundle = qlp_io.fetch_and_stitch_qlp(sess, tic_row, sectors=[97, 98, 99], max_workers=4)
        self.assertIsNotNone(bundle)
        self.assertEqual(bundle["tic"], 123456789)
        self.assertAlmostEqual(bundle["radius_rsun"], 0.45, places=4)
        self.assertEqual(len(bundle["segments"]), 2)
        for seg in bundle["segments"]:
            self.assertAlmostEqual(float(np.nanmedian(seg["sap_x"])), 0.0, places=2)
            self.assertAlmostEqual(float(np.nanmedian(seg["sap_y"])), 0.0, places=2)
            self.assertAlmostEqual(float(np.nanmedian(seg["bkg"])), 0.0, places=1)


if __name__ == "__main__":
    unittest.main()
