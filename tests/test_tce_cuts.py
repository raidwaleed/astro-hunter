"""Offline tests for the shared catalog cuts (discovery_pipeline/common/tce_cuts.py)."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from discovery_pipeline.common import tce_cuts  # noqa: E402
from discovery_pipeline.common.tce_cuts import DEFAULT_CUTS, LEGACY_CUTS  # noqa: E402


def _tce(**changes) -> dict:
    """A normalised TCE row that passes every cut of both cut sets unless a field is overridden."""
    row = dict(
        tic=1, ms_span="s0001-s0001", ms_s_start=1, ms_s_end=1, tce_plnt_num=1,
        tce_period=5.0, tce_period_err=1e-4, tce_time0bt=1500.0, tce_duration_hr=2.5, tce_depth_ppm=1500.0,
        tce_model_snr=20.0, tce_prad=4.0, tce_sradius=1.0, tce_steff=5700.0, tce_robstat=18.0, tce_oedp_stat=0.5,
        tce_dicco_msky=1.0, tce_ditco_msky=1.0, tce_dicco_msky_err=1.0, tce_ditco_msky_err=1.0,
        wst_depth=0.0, wst_robstat=0.5, tce_impact=0.3, boot_fap=1e-12, tce_albedo_stat=0.5, tce_num_transits=5,
    )
    row.update(changes)
    return row


def _passes(rows, cuts) -> np.ndarray:
    return tce_cuts.evaluate(pd.DataFrame(rows), cuts).all(axis=1).to_numpy()


class TestCutTable(unittest.TestCase):
    def test_clean_planet_passes_both_cut_sets(self) -> None:
        self.assertTrue(_passes([_tce()], DEFAULT_CUTS)[0])
        self.assertTrue(_passes([_tce()], LEGACY_CUTS)[0])

    def test_inflated_hot_jupiter_on_f_star_needs_the_default_cuts(self) -> None:
        hj = _tce(tce_prad=16.0, tce_sradius=1.8, tce_depth_ppm=8000.0, tce_duration_hr=3.5)
        self.assertTrue(_passes([hj], DEFAULT_CUTS)[0])
        legacy = tce_cuts.evaluate(pd.DataFrame([hj]), LEGACY_CUTS).iloc[0]
        self.assertFalse(legacy["prad"])
        self.assertFalse(legacy["sradius"])

    def test_unmeasured_values_and_sentinels_pass(self) -> None:
        row = _tce(tce_robstat=np.nan, tce_oedp_stat=-999.0, tce_impact=-1.0, boot_fap=-1.0, tce_albedo_stat=-1.0,
                   tce_ditco_msky=np.nan, tce_ditco_msky_err=np.nan, tce_prad=np.nan, tce_num_transits=np.nan,
                   wst_depth=np.nan, wst_robstat=np.nan)
        self.assertTrue(_passes([row], DEFAULT_CUTS)[0])

    def test_each_physical_limit_rejects(self) -> None:
        for field, value, cut in (("tce_model_snr", 7.0, "snr"), ("tce_depth_ppm", 60000.0, "depth"),
                                  ("tce_period", 200.0, "period"), ("tce_prad", 30.0, "prad"),
                                  ("tce_sradius", 3.2, "sradius"), ("tce_num_transits", 1, "n_transits"),
                                  ("tce_oedp_stat", 9.0, "odd_even"), ("boot_fap", 1e-2, "boot_fap")):
            table = tce_cuts.evaluate(pd.DataFrame([_tce(**{field: value})]), DEFAULT_CUTS)
            self.assertFalse(table[cut].iloc[0], field)

    def test_without_a_host_radius_the_duration_cut_is_not_applied(self) -> None:
        row = _tce(tce_sradius=np.nan, tce_duration_hr=0.6)
        self.assertTrue(tce_cuts.evaluate(pd.DataFrame([row]), DEFAULT_CUTS)["duration_ratio"].iloc[0])


class TestVote(unittest.TestCase):
    OFF_TARGET = dict(tce_ditco_msky=30.0, tce_ditco_msky_err=1.0)

    def test_one_bad_sector_does_not_condemn_the_signal(self) -> None:
        rows = [_tce(ms_span="s0001-s0001"), _tce(ms_span="s0002-s0002", tce_period=5.001),
                _tce(ms_span="s0003-s0003", tce_period=4.999, **self.OFF_TARGET)]
        self.assertTrue(tce_cuts.evaluate(pd.DataFrame(rows), DEFAULT_CUTS)["centroid"].all())
        # Without the vote the one sector is thrown out on its own.
        row_by_row = tce_cuts.evaluate(pd.DataFrame(rows), DEFAULT_CUTS.with_(vote_cuts=()))["centroid"]
        self.assertEqual(row_by_row.tolist(), [True, True, False])

    def test_off_target_in_most_sectors_condemns_every_tce_of_the_signal(self) -> None:
        rows = [_tce(ms_span="s0001-s0001"), _tce(ms_span="s0002-s0002", tce_period=5.001, **self.OFF_TARGET),
                _tce(ms_span="s0003-s0003", tce_period=4.999, **self.OFF_TARGET)]
        self.assertFalse(tce_cuts.evaluate(pd.DataFrame(rows), DEFAULT_CUTS)["centroid"].any())

    def test_other_signals_of_the_star_do_not_vote(self) -> None:
        rows = [_tce(), _tce(tce_plnt_num=2, tce_period=11.3, **self.OFF_TARGET),
                _tce(tic=2, **self.OFF_TARGET)]
        self.assertEqual(tce_cuts.evaluate(pd.DataFrame(rows), DEFAULT_CUTS)["centroid"].tolist(), [True, False, False])

    def test_signal_ids_chain_periods_within_one_percent(self) -> None:
        tces = pd.DataFrame({"tic": [7, 7, 7, 8], "tce_period": [5.0, 5.04, 10.0, 5.0]})
        ids = tce_cuts.signal_ids(tces)
        self.assertEqual(ids[0], ids[1])
        self.assertEqual(len({ids[0], ids[2], ids[3]}), 3)

    def test_grazing_binary_tic189349514_fails_the_duration_vote(self) -> None:
        # SPOC TCEs of TIC 189349514 (s0001-s0065, s0009, s0062): 0.7-0.9 h where a central
        # transit of the 1.33 Rsun host lasts 3.2 h.  Gaia DR3 shows a 123 km/s RV amplitude.
        rows = [_tce(tic=189349514, ms_span=span, tce_period=p, tce_duration_hr=dur, tce_depth_ppm=dep,
                     tce_impact=b, tce_sradius=1.328, tce_steff=6432.0, tce_prad=6.5)
                for span, p, dur, dep, b in (("s0001-s0065", 2.51456, 0.9015, 2025.0, 0.90),
                                             ("s0009-s0009", 2.51451, 0.695, 2094.0, 0.24),
                                             ("s0062-s0062", 2.51464, 0.898, 2799.0, 0.965))]
        table = tce_cuts.evaluate(pd.DataFrame(rows), DEFAULT_CUTS)
        self.assertFalse(table["duration_ratio"].any())
        self.assertTrue((tce_cuts.duration_ratios(pd.DataFrame(rows)) < 0.30).all())


class TestNormalize(unittest.TestCase):
    RAW = pd.DataFrame({
        "ticid": [101, 102, 103], "tce_plnt_num": [1, 1, 2], "tce_period": [3.2, 7.7, 1.1],
        "tce_time0bt": [2458500.5, 2458501.5, 2458502.5], "tce_duration": [2.0, 3.0, 1.0],
        "tce_depth": [0.0015, 0.0100, 0.0004], "tce_model_snr": [12.0, 40.0, 9.0],
        "tce_sradius": [1.0, 1.2, 0.5], "tce_sectors": ["1", "1", "1"],
    })

    def test_units_are_made_uniform(self) -> None:
        sub = tce_cuts.normalize_tce_table(self.RAW, 1, 1)
        self.assertEqual(sub["tic"].tolist(), [101, 102, 103])
        self.assertEqual(sub["ms_span"].iloc[0], "s0001-s0001")
        np.testing.assert_allclose(sub["tce_depth_ppm"], [1500.0, 10000.0, 400.0])
        np.testing.assert_allclose(sub["tce_time0bt"], [1500.5, 1501.5, 1502.5])
        # Planet radius is derived when the table has none.
        self.assertAlmostEqual(sub["tce_prad"].iloc[0], 1.0 * np.sqrt(0.0015) * 109.076, places=6)

    def test_table_without_a_core_column_is_refused(self) -> None:
        self.assertIsNone(tce_cuts.normalize_tce_table(self.RAW.drop(columns=["tce_period"]), 1, 1))

    def test_rows_without_core_values_are_dropped(self) -> None:
        raw = self.RAW.copy()
        raw.loc[1, "tce_depth"] = np.nan
        self.assertEqual(tce_cuts.normalize_tce_table(raw, 1, 1)["tic"].tolist(), [101, 103])


if __name__ == "__main__":
    unittest.main()
