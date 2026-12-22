"""Offline tests for tools/pixel_injection_test.py (the injection itself; the runs need MAST)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pixel_injection_test as pit  # noqa: E402
import multisector_tce_rescue as m  # noqa: E402  (path set by the tool)

ARCSEC_PER_PX = 21.0


class FlatWcs:
    """East is +column, north is +row, 21 arcsec per pixel, the star at pixel (6, 6)."""
    ra0, dec0 = 150.0, 0.0

    def all_world2pix(self, radec, origin):
        radec = np.asarray(radec, dtype=float)
        return np.column_stack([6.0 + (radec[:, 0] - self.ra0) * 3600.0 / ARCSEC_PER_PX,
                                6.0 + (radec[:, 1] - self.dec0) * 3600.0 / ARCSEC_PER_PX])


def _cube(n=400, flux=10000.0):
    yy, xx = np.mgrid[0:13, 0:13]
    star = flux * np.exp(-((yy - 6.0) ** 2 + (xx - 6.0) ** 2) / (2 * 0.8 ** 2))
    return np.repeat((star + 50.0)[None], n, axis=0), np.arange(n) * (2.0 / 1440.0)


def test_star_image_keeps_the_star_and_drops_the_sky():
    cube, _ = _cube()
    img = pit.star_image(cube, 6.0, 6.0)
    assert img[6, 6] > 9000 and img[0, 0] == 0.0 and img[6, 10] == 0.0
    assert abs(img.sum() / (cube[0] - 50.0).sum() - 1.0) < 0.02


def test_dip_has_the_asked_depth_at_the_asked_place_and_time():
    cube, t = _cube()
    period, t0, dur = 0.2, 0.1, 0.02
    out = pit.inject_dip(cube, t, FlatWcs(), FlatWcs.ra0, FlatWcs.dec0, 42.0, -21.0, period, t0, dur, 500.0)
    lost = cube - out
    in_transit = np.abs(((t - t0 + 0.5 * period) % period) - 0.5 * period) <= 0.5 * dur
    assert in_transit.sum() > 20 and not lost[~in_transit].any()
    image = lost[in_transit][0]
    assert np.allclose(lost[in_transit], image)
    # 500 ppm of the star, two pixels east (columns) and one south (rows) of it
    assert abs(image.sum() / (cube[0] - 50.0).sum() - 500e-6) < 2e-5
    assert np.unravel_index(image.argmax(), image.shape) == (5, 8)
    assert cube[0, 6, 6] == 10050.0       # the input is not changed


def test_trial_times_stay_clear_of_the_real_transit_and_of_each_other():
    period, t0, dur = 10.0, 2000.0, 0.1
    trials = pit.trial_ephemerides(period, t0, dur, 20)
    assert len(trials) == 20 and {p for p, _ in trials} == {period}
    phase = np.array([((t - t0) / period) % 1.0 for _, t in trials])
    assert (np.minimum(phase, 1 - phase) * period >= (pit.BASELINE_REACH + 1.0) * dur - 1e-9).all()
    assert (np.diff(np.sort(phase)) * period >= 2.0 * dur - 1e-9).all()


def test_short_period_falls_back_on_nearby_periods():
    period, dur = 0.7177, 0.0599
    trials = pit.trial_ephemerides(period, 1597.0, dur, 30)
    assert len(trials) == 30
    periods = sorted({round(p / period, 3) for p, _ in trials})
    assert periods[0] < 1.0 < periods[-1] and 1.0 in periods
    for p in {p for p, _ in trials}:
        t0s = np.sort([t for q, t in trials if q == p])
        assert (np.diff(t0s) >= 2.0 * dur - 1e-9).all()


def test_no_trial_period_when_the_baseline_does_not_fit():
    assert pit.trial_ephemerides(0.3, 0.0, 0.1, 10) == []


def _closest_pair_in_durations(trials, dur):
    """Smallest distance between mid-times of two trials with one period, around the orbit too."""
    closest = np.inf
    for p in {p for p, _ in trials}:
        phase = np.sort([(t / p) % 1.0 for q, t in trials if q == p])
        if len(phase) > 1:
            gaps = np.diff(np.concatenate([phase, [phase[0] + 1.0]]))
            closest = min(closest, float(gaps.min() * p / dur))
    return closest


def test_trials_of_one_period_do_not_meet_around_the_end_of_the_orbit():
    # 0.7177 d * 1.185: eight steps of two durations overshoot one orbit by 0.2 durations.
    # Before 2026-12-13 the eighth trial was kept and shared most of its frames with the first.
    period, dur = 0.7177107, 0.059939
    trials = pit.trial_ephemerides(period, 1597.128, dur, 50)
    assert len(trials) == 50
    assert _closest_pair_in_durations(trials, dur) >= 2.0 - 1e-6


def test_a_long_list_adds_a_second_set_one_duration_from_the_first():
    period, dur = 0.7177107, 0.059939
    short = pit.trial_ephemerides(period, 1597.128, dur, 90)
    full = pit.trial_ephemerides(period, 1597.128, dur, 10_000)
    assert len(short) == 90 and full[:90] == short            # a longer list starts with the shorter one
    assert 150 < len(full) < 10_000                            # the orbit has room for so many and no more
    assert len(set(full)) == len(full)
    assert _closest_pair_in_durations(short, dur) >= 2.0 - 1e-6
    assert 1.0 - 1e-6 <= _closest_pair_in_durations(full, dur) < 2.0
    # the real transit stays clear of every trial at the candidate's own period
    own = np.array([((t - 1597.128) / period) % 1.0 for p, t in full if p == period])
    assert (np.minimum(own, 1 - own) * period >= (pit.BASELINE_REACH + 1.0) * dur - 1e-9).all()


def test_summary_counts_verdicts_and_passes_without_warning():
    rows = [
        {"place": "nothing", "flag": "INCONCLUSIVE", "offset_arcsec": 80.0, "miss_arcsec": np.nan, "warning": ""},
        {"place": "the star", "flag": "ON-TARGET", "offset_arcsec": 0.8, "miss_arcsec": 0.8, "warning": ""},
        {"place": "the star", "flag": "ON-TARGET", "offset_arcsec": 4.0, "miss_arcsec": 4.0, "warning": "NEIGHBOUR_NOT_EXCLUDED(x)"},
        {"place": "neighbour", "flag": "ON-TARGET", "offset_arcsec": 7.0, "miss_arcsec": 5.0, "warning": "NEIGHBOUR_NOT_EXCLUDED(x)"},
        {"place": "neighbour", "flag": "NEB", "offset_arcsec": 12.0, "miss_arcsec": 1.0, "warning": ""},
        {"place": "neighbour", "flag": "TPF_ERR:x", "offset_arcsec": np.nan, "miss_arcsec": np.nan, "warning": ""},
    ]
    table = pit.summarise(pd.DataFrame(rows), real_offset_arcsec=1.0).set_index("place")
    assert table.loc["the star", ["ON-TARGET", "ON-TARGET, no warning", "on_target_as_close_as_real"]].tolist() == [2, 1, 1]
    assert table.loc["neighbour", ["ON-TARGET", "NEB", "other", "ON-TARGET, no warning"]].tolist() == [1, 1, 1, 0]
    assert table.loc["neighbour", "median_miss_arcsec"] == 3.0
    assert table.loc["nothing", "INCONCLUSIVE"] == 1


def test_warning_only_for_a_pass_that_leaves_a_neighbour_in():
    base = {"flag": "ON-TARGET", "has_viable_neighbour": True, "neighbour_sep_arcsec": 12.4, "neighbour_gmag": 18.5}
    assert m.neighbour_warning(dict(base, neighbour_sigma=3.4)) == ""
    assert m.neighbour_warning(dict(base, neighbour_sigma=2.1)).startswith("NEIGHBOUR_NOT_EXCLUDED(G=18.5 at 12.4")
    assert "no usable error" in m.neighbour_warning(dict(base, neighbour_sigma=np.nan))
    assert m.neighbour_warning(dict(base, flag="INCONCLUSIVE", neighbour_sigma=1.0)) == ""
    assert m.neighbour_warning({"flag": "ON-TARGET", "has_viable_neighbour": False, "neighbour_sigma": np.nan}) == ""


def test_cutouts_join_an_open_stack_but_not_a_settled_one(monkeypatch):
    rng = np.random.default_rng(3)
    stack = rng.normal(0.0, 1.0, (12, 13, 13))
    stack[:, 6, 6] += 3.0
    cand = {"period_d": 3.0, "epoch_btjd": 1.0, "duration_hr": 2.0, "ra": FlatWcs.ra0, "dec": FlatWcs.dec0,
            "_spoc_sectors": [], "_ffi_sectors": [7, 8], "_gaia_df": None}
    asked = []

    def no_cutout(sess, ra, dec, sector, *args):
        asked.append(sector)
        raise RuntimeError("offline")

    monkeypatch.setattr(m, "_read_ffi_cutout", no_cutout)
    monkeypatch.setattr(m, "USE_FFI_PIXELS", True)
    monkeypatch.setattr(m, "_stack_is_weak", lambda cres: True)
    args = (None, "uri", cand, stack, FlatWcs(), FlatWcs.ra0, FlatWcs.dec0)
    cres, n_sec, n_failed, n_ffi = m._multi_sector_centroid(*args, decided=lambda c: True)
    assert asked == [] and (n_sec, n_failed, n_ffi) == (1, 0, 0)
    m._multi_sector_centroid(*args, decided=lambda c: False)
    assert asked == [8, 7]
    asked.clear()
    m._multi_sector_centroid(*args)
    assert asked == [8, 7]


def test_neighbours_to_try_are_the_near_ones_that_could_make_the_dip():
    gaia = pd.DataFrame({"ra": [150.0, 150.0, 150.0 + 30.0 / 3600.0, 150.0, 150.0 - 60.0 / 3600.0],
                         "dec": [0.0, -12.0 / 3600.0, 0.0, 20.0 / 3600.0, 0.0],
                         "phot_g_mean_mag": [11.0, 18.0, 16.0, 20.5, 14.0]})
    nb = pit.neighbours_to_try(gaia, 150.0, 0.0, 11.0, 300.0, radius=42.0, limit=5)
    assert [round(v) for v in nb["sep"]] == [12, 30]            # the G 20.5 star is too faint, the 60" one too far
    assert np.allclose(nb[["east", "north"]].to_numpy(), [[0.0, -12.0], [30.0, 0.0]], atol=1e-6)
    assert len(pit.neighbours_to_try(gaia, 150.0, 0.0, 11.0, 300.0, radius=42.0, limit=1)) == 1


def test_plot_titles_say_when_the_verdict_comes_from_several_sectors():
    assert m.describe_centroid_method("multi:297tr:9sec:6ffi:pm") == "297 transits in 9 sectors"
    assert m.describe_centroid_method("multi:8tr:4sec") == "8 transits in 4 sectors"
    for single in ("stack:5tr:pm", "folded:1tr:pm", "", None, float("nan"), "multi:pm"):
        assert m.describe_centroid_method(single) == ""

