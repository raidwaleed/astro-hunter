"""Offline tests for tools/benchmark_pixel_centroid.py (the summary table only; the runs need MAST)."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import benchmark_pixel_centroid as bpc  # noqa: E402


def _row(label, single, both):
    return {"tic": 1, "label": label, "single_flag": single, "all_flag": both}


def test_counts_each_verdict_per_label_and_run():
    res = pd.DataFrame([
        _row("planet", "INCONCLUSIVE", "ON-TARGET"),
        _row("planet", "NEB", "ON-TARGET"),
        _row("planet", "ON-TARGET", "NEB"),
        _row("FP", "NEB", "NEB"),
    ])
    table = bpc.summarise(res).set_index(["label", "run"])
    assert table.loc[("planet", "best sector only"), ["ON-TARGET", "INCONCLUSIVE", "NEB"]].tolist() == [1, 1, 1]
    assert table.loc[("planet", "all 2-min sectors"), ["ON-TARGET", "INCONCLUSIVE", "NEB"]].tolist() == [2, 0, 1]
    assert table.loc[("FP", "all 2-min sectors"), "NEB"] == 1
    assert table.loc[("planet", "all 2-min sectors"), "stars"] == 3


def test_a_star_without_a_verdict_is_counted_not_dropped():
    res = pd.DataFrame([
        _row("planet", "ON-TARGET", "ON-TARGET"),
        _row("planet", None, None),            # download failed
        _row("planet", "ERROR", float("nan")),  # anything that is not a verdict
    ])
    table = bpc.summarise(res).set_index(["label", "run"])
    for run in ("best sector only", "all 2-min sectors"):
        assert table.loc[("planet", run), "NO_RESULT"] == 2
        assert table.loc[("planet", run), "ON-TARGET"] == 1
        assert table.loc[("planet", run), ["ON-TARGET", "INCONCLUSIVE", "NEB", "NO_RESULT"]].sum() == 3


def test_missing_run_columns_count_as_no_result():
    res = pd.DataFrame([{"tic": 1, "label": "FP", "error": "RuntimeError: sector lookup: TIMEOUT"}])
    table = bpc.summarise(res)
    assert (table["NO_RESULT"] == 1).all()
    assert (table[["ON-TARGET", "INCONCLUSIVE", "NEB"]].to_numpy() == 0).all()


def test_ffi_run_is_summarised_when_asked_for():
    res = pd.DataFrame([
        dict(_row("planet", "INCONCLUSIVE", "INCONCLUSIVE"), ffi_flag="ON-TARGET"),
        dict(_row("planet", "ON-TARGET", "ON-TARGET"), ffi_flag="ON-TARGET"),
        dict(_row("FP", "INCONCLUSIVE", "INCONCLUSIVE"), ffi_flag="NEB"),
    ])
    table = bpc.summarise(res, bpc.RUNS + (bpc.FFI_RUN,)).set_index(["label", "run"])
    assert table.loc[("planet", bpc.FFI_RUN[1]), "ON-TARGET"] == 2
    assert table.loc[("FP", bpc.FFI_RUN[1]), "NEB"] == 1
    assert bpc.FFI_RUN[1] not in bpc.summarise(res)["run"].tolist()     # the default table is unchanged


def test_verdict_changes_lists_only_the_stars_that_moved():
    res = pd.DataFrame([
        dict(_row("planet", "INCONCLUSIVE", "INCONCLUSIVE"), tic=11, ffi_flag="ON-TARGET"),
        dict(_row("planet", "ON-TARGET", "ON-TARGET"), tic=12, ffi_flag="ON-TARGET"),
        dict(_row("FP", "INCONCLUSIVE", "INCONCLUSIVE"), tic=13, ffi_flag="NEB"),
        dict(_row("FP", "NEB", "NEB"), tic=14, ffi_flag=None),          # the cutout run failed
    ])
    changed = bpc.verdict_changes(res).set_index("tic")["change"].to_dict()
    assert changed == {11: "INCONCLUSIVE -> ON-TARGET", 13: "INCONCLUSIVE -> NEB", 14: "NEB -> NO_RESULT"}
