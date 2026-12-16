"""Offline synthetic tests. No network calls, real target IDs or real epochs."""
from dataclasses import replace
import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

import match
import paired
import retrieve
import screen as s


def arr(a):
    return "(" + ", ".join(map(str, a)) + ")"


def example():
    flux = [100] * 3 + [90] * 3 + [79] * 3
    return dict(source_id="1", transit_id="101",
                phot_ccd_proc_flags=arr([1] + [0] * 9 + [1, 2]),
                ccd_proc_flags=arr([64, 8192] + [0] * 8 + [64] * 10),
                af_obs_time=arr([i * 4.86 / 86400 for i in range(9)]),
                af_mag=arr([18 - 2.5 * math.log10(f/100) for f in flux]),
                af_flux=arr(flux), af_flux_error=arr([2] * 9))


NOISE = s.Noise([(10., 1.), (20., 1.)])
FADE = s.parse(example(), NOISE)
QUIET = replace(FADE, flux=(100,) * 9, mag=(18.,) * 9)


class TestVisit(unittest.TestCase):
    def test_fade_and_propagation(self):
        self.assertTrue(FADE.routine)
        hit = s.screen(FADE)
        self.assertTrue(hit.strict)
        self.assertAlmostEqual(hit.z, -21 / math.sqrt(10/3))
        self.assertAlmostEqual(hit.min_z, 21 / math.sqrt(5/2 + 5/3))
        self.assertAlmostEqual(hit.delta_mag, -2.5 * math.log10(.79))

    def test_rise(self):
        rise = replace(FADE, flux=FADE.flux[::-1], mag=FADE.mag[::-1])
        self.assertGreater(s.screen(rise).z, 0)
        self.assertLess(s.screen(rise).delta_mag, 0)

    def test_isolated_jump(self):
        event = replace(FADE, flux=(100,) * 6 + (40, 99, 99))
        self.assertLess(s.contrast(event, *s.SPLITS[0])[0], -3)
        self.assertIsNone(s.screen(event))
        self.assertIsNone(s.screen(QUIET))

    def test_omission_can_remove_magnitude_contrast(self):
        event = replace(FADE, mag=(18.,) * 6 + (18., 18.17, 18.19))
        self.assertGreater(s.contrast(event, *s.SPLITS[0])[1], .10)
        self.assertIsNone(s.screen(event))

    def test_flags(self):
        r = example()
        r["ccd_proc_flags"] = arr([0] * 9 + [64])
        self.assertIsNone(s.parse(r, NOISE))
        r["ccd_proc_flags"] = arr([0] * 9 + [4])
        self.assertFalse(s.parse(r, NOISE).routine)
        r["phot_ccd_proc_flags"] = arr([0, 1] + [0] * 8)
        self.assertIsNone(s.parse(r, NOISE))

    def test_bad_data(self):
        for col, bad in [("af_flux", [0] * 9), ("af_mag", [18] * 8),
                         ("af_flux_error", [1] * 8 + ["null"]),
                         ("af_obs_time", [0] * 9), ("af_obs_time", list(range(9))),
                         ("ccd_proc_flags", [0] * 9 + [float("nan")])]:
            with self.subTest(col=col, bad=bad):
                r = example()
                r[col] = arr(bad)
                self.assertIsNone(s.parse(r, NOISE))

    def test_calibration(self):
        n = s.Noise([(10, 3), (20, 1)])
        self.assertEqual([n(k) for k in (5, 15, 25)], [3, 2, 1])
        with self.assertRaises(ValueError):
            s.Noise([(10, 1), (10, 2)])

    def test_splits_and_strict_edges(self):
        self.assertEqual(len(set(s.SPLITS)), 10)
        self.assertEqual(s.SPLITS[0], ((0, 1, 2), (6, 7, 8)))
        self.assertFalse(s.Hit(.20, 5., 4., .1).strict)
        self.assertTrue(s.Hit(-.20, 5., 4.001, .1).strict)

    def test_minimum_and_denominator(self):
        stream = [(k, str(i), FADE if i == 0 else QUIET)
                  for k in ("1", "2", "3") for i in range(9 if k == "1" else 10)]
        rows = list(s.summarize(stream, {"1": True, "2": True, "3": False}, True))
        self.assertEqual(rows[0][2:], (2, 20, 2, 2, 2, 0))
        self.assertEqual(rows[4][2:], (1, 10, 1, 1, 1, 0))
        self.assertEqual(len(rows), 17)

    def test_zip_and_duplicate_detection(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "in.csv"
            with f.open("w", newline="") as stream:
                w = csv.DictWriter(stream, fieldnames=list(example()))
                w.writeheader()
                w.writerow(example())
            z = f.with_suffix(".zip")
            with zipfile.ZipFile(z, "w") as data:
                data.write(f, f.name)
            self.assertEqual(list(s.visits([z], NOISE, {"1"}))[0][2], FADE)
            for files, ids in [([f, z], {"1"}), ([f], {"1", "2"}), ([f], {"2"})]:
                with self.assertRaises(ValueError):
                    list(s.visits(files, NOISE, ids))


class TestPairs(unittest.TestCase):
    def test_no_reuse_fov_row_and_time(self):
        self.assertEqual(len(list(paired.align({1: FADE, 2: QUIET}, {3: FADE}))), 1)
        self.assertFalse(list(paired.align({1: FADE}, {1 << 15: QUIET})))
        self.assertFalse(list(paired.align({1: FADE}, {1 << 12: QUIET}, True)))
        self.assertFalse(list(paired.align({1: FADE}, {1: replace(QUIET, day=.01)})))

    def test_star_is_unit(self):
        data = {s: {i: replace(FADE if s == "1" else QUIET, day=float(i))
                    for i in range(9 if s == "4" else 10)} for s in "1234"}
        out = paired.compare([("1", "2"), ("3", "4")], data)
        self.assertEqual(out["hits"], [10, 0])
        self.assertEqual(out["candidate_only"], 1)
        self.assertEqual(out["eligible_pairs"], 1)
        self.assertEqual(out["exact_two_sided_p"], 1)
        self.assertEqual(paired.exact_p(5, 0), .0625)
        self.assertIsNone(paired.exact_p(0, 0))

    def test_pairs_and_batches(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "test.csv"
            f.write_text("candidate,field\n1,2\n3,4\n")
            self.assertEqual(list(retrieve.batches(f, True)), [["1", "2", "3", "4"]])
            f.write_text("candidate,field\n1,2\n3,2\n")
            with self.assertRaises(ValueError):
                paired.read_pairs(f)

    def test_identity_and_calipers(self):
        a = dict(source_id="1", dr3_source_id="1", probable_match="true",
                 ruwe="1", ipd_frac_multi_peak="1", unreliable_g_photometry="false",
                 angular_distance="1", ra="3", dec="2", parallax="12", parallax_error=".1",
                 phot_g_mean_mag="18.7", bp_rp=".6")
        b = dict(a, source_id="7", parallax=".3", ra="3.09")
        self.assertEqual(match.match({"1"}, [a], [b], set())[0][0][:2], ("1", "7"))
        for seeds, fields in [([a, a], [b]), ([a], [dict(b, bp_rp=".8")]),
                              ([a], [dict(b, ra="3.5")]), ([a], [dict(b, parallax="7")]),
                              ([dict(a, dr3_source_id="2")], [b])]:
            self.assertFalse(match.match({"1"}, seeds, fields, set())[0])


if __name__ == "__main__":
    unittest.main()
