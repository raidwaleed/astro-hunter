"""Tests for discovery_pipeline/common/mast_static.py.  No network: a stand-in archive answers."""
import unittest

from discovery_pipeline.common import mast_static as ms

TIC = 394278368
DIR = "0000/0003/9427/8368"
TWO_MIN = {11: ("2019112060037", "0143"), 12: ("2019140104343", "0144"), 13: ("2019169103026", "0146")}
FFI = {("tess-spoc", 38), ("tess-spoc", 64), ("qlp", 64), ("qlp", 93)}


class Resp:
    def __init__(self, status=200, text="", payload=None):
        self.status_code, self.text, self._payload = status, text, payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class Archive:
    """2-minute data in S11-S13, TESS-SPOC in S38 and S64, QLP in S64 and S93; `broken` sectors answer 5xx."""

    def __init__(self, broken=()):
        self.broken = set(broken)
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append(("GET", url))
        if url == ms.TESSCUT_SECTOR_URL:
            return Resp(payload={"results": [{"sector": f"{s:04d}", "camera": "3", "ccd": "4"} for s in (13, 11, 12, 38, 64, 93, 11)]})
        for sec, (stamp, scid) in TWO_MIN.items():
            if url == f"{ms.STATIC_ARCHIVE}/missions/tess/tid/s{sec:04d}/{DIR}/":
                if sec in self.broken:
                    return Resp(status=503)
                base = f"tess{stamp}-s{sec:04d}-{TIC:016d}-{scid}"
                return Resp(text=f'<a href="/missions/tess/tid/s{sec:04d}/0000/0003/9427/">Parent Directory</a>'
                                 f'<a href="{base}-a_fast-lc.fits">f</a><a href="{base}-s_lc.fits">l</a><a href="{base}-s_tp.fits">t</a>')
        return Resp(status=404)

    def head(self, url, timeout=None, allow_redirects=True):
        self.calls.append(("HEAD", url))
        for kind, sec in FFI:
            if f"/hlsps/{kind}/s{sec:04d}/" in url:
                return Resp(status=500 if sec in self.broken else 200)
        return Resp(status=404)


class MastStaticTest(unittest.TestCase):
    def setUp(self):
        self._sleep = ms.time.sleep
        ms.time.sleep = lambda seconds: None

    def tearDown(self):
        ms.time.sleep = self._sleep

    def test_paths_are_the_ones_the_archive_serves(self):
        # the three URLs answered 200 on 2026-12-13
        two_min, spoc, qlp = ms.static_paths(TIC, 64)
        self.assertEqual(ms.static_paths(TIC, 11)[0], "missions/tess/tid/s0011/0000/0003/9427/8368/")
        self.assertEqual(spoc, "hlsps/tess-spoc/s0064/target/0000/0003/9427/8368/"
                               "hlsp_tess-spoc_tess_phot_0000000394278368-s0064_tess_v1_lc.fits")
        self.assertEqual(ms.static_paths(TIC, 93)[2], "hlsps/qlp/s0093/0000/0003/9427/8368/"
                                                      "hlsp_qlp_tess_ffi_s0093-0000000394278368_tess_v01_llc.fits")

    def test_cadence_follows_the_mission_phases(self):
        self.assertEqual([ms.ffi_cadence_s(s) for s in (1, 26, 27, 55, 56, 109)], [1800.0, 1800.0, 600.0, 600.0, 200.0, 200.0])

    def test_observed_sectors_are_sorted_and_unique(self):
        self.assertEqual(ms.observed_sectors(Archive(), 150.209138, -80.588678), [11, 12, 13, 38, 64, 93])

    def test_two_minute_files_newest_first_without_the_20_second_ones(self):
        found = ms.spoc_sectors(Archive(), TIC, [11, 12, 13, 38, 64, 93])
        self.assertEqual([s for s, _ in found], [13, 12, 11])
        self.assertEqual(found[0][1], "mast:TESS/product/tess2019169103026-s0013-0000000394278368-0146-s_lc.fits")
        self.assertTrue(all(u.endswith("-s_lc.fits") for _, u in found))

    def test_ffi_files_prefer_tess_spoc_and_fall_back_to_qlp(self):
        found = ms.ffi_sectors(Archive(), TIC, [11, 12, 13, 38, 64, 93])
        self.assertEqual(sorted(found), [38, 64, 93])
        self.assertEqual(found[38][1:], ("TESS-SPOC", 600.0))
        self.assertEqual(found[64], ("mast:HLSP/tess-spoc/s0064/target/0000/0003/9427/8368/"
                                     "hlsp_tess-spoc_tess_phot_0000000394278368-s0064_tess_v1_lc.fits", "TESS-SPOC", 200.0))
        self.assertEqual(found[93], ("mast:HLSP/qlp/s0093/0000/0003/9427/8368/"
                                     "hlsp_qlp_tess_ffi_s0093-0000000394278368_tess_v01_llc.fits", "QLP", 200.0))

    def test_an_archive_error_is_not_read_as_no_data(self):
        with self.assertRaises(RuntimeError):
            ms.spoc_sectors(Archive(broken={12}), TIC, [11, 12, 13])
        with self.assertRaises(RuntimeError):
            ms.ffi_sectors(Archive(broken={64}), TIC, [38, 64, 93])
        # and each failing request was tried three times before giving up
        arch = Archive(broken={12})
        with self.assertRaises(RuntimeError):
            ms.spoc_sectors(arch, TIC, [12])
        self.assertEqual(len(arch.calls), 3)

    def test_a_missing_file_is_no_data(self):
        self.assertEqual(ms.spoc_sectors(Archive(), TIC, [38, 64]), [])
        self.assertEqual(ms.ffi_sectors(Archive(), TIC, [11, 12]), {})


if __name__ == "__main__":
    unittest.main()
