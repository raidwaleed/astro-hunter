"""discovery_pipeline/common/published_candidates.py: candidates announced outside ExoFOP."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from discovery_pipeline.common import published_candidates as pc  # noqa: E402


class TestLookup:
    def test_published_signal_is_recognised(self):
        text, same = pc.lookup(61710094, 1.83896)
        assert same and "LP 931-48 b" in text and "10.5281/zenodo.23858324" in text

    def test_twice_and_half_the_period_are_the_same_signal(self):
        assert pc.lookup(61710094, 2 * 1.83896)[1]
        assert pc.lookup(61710094, 0.5 * 1.83896)[1]

    def test_other_period_on_the_same_star_is_reported_but_not_the_same_signal(self):
        text, same = pc.lookup(61710094, 7.0)
        assert not same and "other period" in text

    def test_unknown_star(self):
        assert pc.lookup(1, 2.0) == ("", False)

    def test_table_has_what_the_lookup_needs(self):
        table = pc.load()
        assert {"tic", "name", "period_d", "doi"} <= set(table.columns)
        assert table["tic"].is_unique and (table["period_d"] > 0).all() and table["doi"].str.len().gt(5).all()

    def test_missing_table_raises(self, tmp_path):
        with pytest.raises(Exception):
            pc.lookup(1, 2.0, path=str(tmp_path / "absent.csv"))

    def test_table_without_required_columns_raises(self, tmp_path):
        bad = tmp_path / "bad.csv"
        bad.write_text("tic,name\n1,x\n")
        with pytest.raises(RuntimeError):
            pc.lookup(1, 2.0, path=str(bad))
