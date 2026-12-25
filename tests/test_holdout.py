"""The held-out test's own machinery: it must refuse to run early, and its statistics must be right."""
import hashlib
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vetting_holdout"))
import analyse_holdout as A  # noqa: E402
import run_holdout as R  # noqa: E402


def lc(passed, failed, service=0):
    return pd.DataFrame({"tic": range(passed + failed + service),
                         "stage": ["passed"] * passed + ["lightcurve"] * failed + ["service"] * service})


class TestLock(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.d = Path(self.tmp.name)
        (self.d / "holdout_manifest.csv").write_text("x\n")
        (self.d / "code.py").write_text("LIMIT = 1\n")
        h = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
        self.lock = {"manifest_sha256": h(b"x\n"), "code_sha256": {"code.py": h(b"LIMIT = 1\n")}, "input_sha256": {}}

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, which, env=None, **lock):
        R.check_lock({**self.lock, **lock}, which, None, repo=self.d, here=self.d, env=env or {})

    def test_used_stars_run_before_the_freeze_and_held_out_ones_do_not(self):
        self.check("used-FP")
        for s in R.HELD_OUT:
            with self.assertRaises(SystemExit):
                self.check(s)
            with self.assertRaises(SystemExit):
                self.check(s, frozen={"archive_doi": "", "date": "2027-01-01"})

    def test_after_the_freeze_h1_still_needs_its_exclusion_list(self):
        frozen = {"archive_doi": "10.5281/zenodo.1", "date": "2027-01-01"}
        self.check("EB", frozen=frozen)
        with self.assertRaises(SystemExit):
            self.check("H1", frozen=frozen)
        self.check("H1", frozen=frozen, h1_exclude=[])

    def test_changed_code_manifest_or_environment_stops_the_run(self):
        with self.assertRaises(SystemExit):
            self.check("used-FP", env={"TPF_USE_FFI": "1"})
        (self.d / "code.py").write_text("LIMIT = 2\n")
        with self.assertRaises(SystemExit):
            self.check("used-FP")

    def test_service_errors_are_not_verdicts(self):
        self.assertTrue(R.is_service_error("lightcurve", "LC_DOWNLOAD_FAILED(3)", ("LC_DOWNLOAD_FAILED",)))
        self.assertFalse(R.is_service_error("lightcurve", "SECONDARY(6)", ("LC_DOWNLOAD_FAILED",)))


class TestStatistics(unittest.TestCase):
    def test_exact_limits(self):
        self.assertAlmostEqual(A.upper(0, 100), 1 - 0.0125 ** (1 / 100), places=10)
        self.assertEqual(A.lower(0, 10), 0.0)
        self.assertEqual(A.upper(10, 10), 1.0)

    def test_h1(self):
        self.assertEqual(A.planets_kept(lc(700, 212), 912)["verdict"], "HOLDS")
        self.assertEqual(A.planets_kept(lc(650, 262), 912)["verdict"], "FAILS")
        self.assertIn("NOT FINISHED", A.planets_kept(lc(700, 100, 112), 912)["verdict"])

    def test_leak_with_every_survivor_run_is_exact(self):
        r = A.leak("H3", 1000, 50, lc(2, 48))
        self.assertAlmostEqual(r["rate"], 0.002)
        self.assertAlmostEqual(r["high"], A.upper(2, 1000))

    def test_capped_leak_is_never_tighter_and_zero_is_not_certain(self):
        full, capped = A.leak("H2", 3000, 400, lc(100, 300)), A.leak("H2", 3000, 800, lc(50, 350))
        self.assertAlmostEqual(full["rate"], capped["rate"])
        self.assertGreater(capped["high"], full["high"])
        self.assertGreater(A.leak("H2", 3000, 800, lc(0, 400))["high"], 0)

    def test_unknown_and_already_seen_stars_count_against_us(self):
        r = A.leak("H3", 1000, 50, lc(0, 48, 2))
        self.assertAlmostEqual(r["adverse_limit"], A.upper(2, 1000))
        self.assertEqual(A.leak("H3", 1000, 50, lc(1, 49), {10, 11, 999})["k"], 3)

    def test_h4_limit_grows_when_failures_sit_on_few_stars(self):
        spread = A.neighbour_leak(pd.DataFrame({"k": [1] * 40, "n": [100] * 40}))
        lumped = A.neighbour_leak(pd.DataFrame({"k": [40] + [0] * 39, "n": [100] * 40}))
        self.assertGreater(lumped["high"], spread["high"])
        self.assertGreater(A.neighbour_leak(pd.DataFrame({"k": [0] * 40, "n": [100] * 40}))["high"], 0)

    def test_h4_coverage(self):
        rng = np.random.default_rng(1)
        a, b = 0.05 * 9, 0.95 * 9                          # true rate 5%, correlation 0.1
        miss = sum(A.neighbour_leak(pd.DataFrame({"k": rng.binomial(100, rng.beta(a, b, 40)), "n": 100}))["high"] < 0.05
                   for _ in range(150))
        self.assertLessEqual(miss, 9)


if __name__ == "__main__":
    unittest.main()
