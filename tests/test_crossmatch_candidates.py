"""tools/crossmatch_candidates.py: period matching and catalogue look-ups on small made-up tables."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import crossmatch_candidates as xm  # noqa: E402


class TestPeriodRelation:
    def test_same_period_within_one_percent(self):
        assert xm.period_relation(3.0, 3.02) == "same"
        assert xm.period_relation(3.0, 3.05) == ""

    def test_aliases(self):
        assert xm.period_relation(3.0, 6.0) == "2x"
        assert xm.period_relation(3.0, 1.5) == "half"
        assert xm.period_relation(3.0, 9.0) == "3x"
        assert xm.period_relation(3.0, 1.0) == "third"

    def test_bad_values_never_match(self):
        assert xm.period_relation(np.nan, 3.0) == ""
        assert xm.period_relation(3.0, -1.0) == ""


@pytest.fixture()
def cache(tmp_path):
    (tmp_path / "exominer2_2min.csv").write_text(
        "# Description: made-up rows\n"
        "uid,target_id,tce_plnt_num,sector_run,tce_period,mes,tois_in_tic,mean_score\n"
        "11-1-S1,11,1,1,2.000,20,,0.90\n"
        "11-1-S2,11,1,2,2.001,22,,0.70\n"
        "11-2-S2,11,2,2,4.000,9,,0.05\n"
        "22-1-S5,22,1,5,7.500,30,,0.02\n"
        "55-1-S1,55,1,1,13.280,9,,0.74\n")
    (tmp_path / "exominer1_labeled.csv").write_text(
        "uid,target_id,tce_plnt_num,label,tce_period\n22-1-S5,22,1,EB,7.5\n22-2-S5,22,2,NTP,1.234\n")
    (tmp_path / "tess_ebs.csv").write_text("tess_id,signal_id,period,morph_coeff\n22,1,15.0,0.25\n")
    (tmp_path / "kostov_ebs.tsv").write_text("#\n#comment\nTIC\tPer\tT0-pri\tDepth-pri\n \td\td\t10-3\n----\t----\t----\t---\n        33\t 1.500000\t1603.2\t121\n")
    header = ("pk,TIC,Planet Number,full_toi_id,orbital_period,tec_triage_comment,tec-known-flag,tec_tier1_rank,"
              "tec_tier_2_rank,tec_tier_2_fail_flags,TEC Tier 2 Fail String,tec_tier_3_rank,tier_3_sec_flag,TEC Tier 3 SWEET Fail Flag\n")
    (tmp_path / "tev_spoc-s90.csv").write_text(
        "# spoc-s90\n" + header
        + "1,11,1,,2.0005±0.0001,PASS,0,0.9,,,,,,\n"
        + "2,22,1,,7.5±0.001,PASS,0,,,,,0.4,True,False\n"
        + "3,33,1,,1.5±0.001,ses2MesFail,,,,,,,,\n")
    (tmp_path / "tev_spoc-s89.csv").write_text(
        "# spoc-s89\n" + header + "4,11,1,,2.0±0.0001,PASS,0,,0.5,1e14,CenOOT_,,,\n")
    return str(tmp_path)


class TestAnnotate:
    def run(self, cache):
        cand = pd.DataFrame({"tic": [11, 22, 33, 44, 55], "period_d": [2.0, 7.5, 1.5, 5.0, 6.640]})
        return xm.annotate(cand, xm.load_catalogs(cache)).set_index("tic")

    def test_exominer_score_is_the_median_over_same_period_tces(self, cache):
        r = self.run(cache)
        assert r.loc[11, "em2_score"] == pytest.approx(0.80)
        assert r.loc[11, "em2_n"] == 2
        assert "4.000d:0.05(2x)" in r.loc[11, "em2_other"]
        assert r.loc[22, "em2_score"] == pytest.approx(0.02)

    def test_star_missing_from_a_catalogue_is_blank_not_clean(self, cache):
        r = self.run(cache)
        assert np.isnan(r.loc[44, "em2_score"])
        assert r.loc[44, "tec"] == "" and r.loc[44, "tess_eb"] == "" and r.loc[44, "em1_label"] == ""

    def test_training_labels_report_the_period_relation(self, cache):
        r = self.run(cache)
        assert "EB(same)" in r.loc[22, "em1_label"]
        assert "NTP(1.234d)" in r.loc[22, "em1_label"]

    def test_tec_tiers(self, cache):
        r = self.run(cache)
        assert r.loc[11, "tec_best_tier"] == "T1"          # tier 1 in one run, tier 2 in another
        assert "s89:T2[CenOOT]" in r.loc[11, "tec"]
        assert r.loc[22, "tec_best_tier"] == "T3"
        assert "secondary=True" in r.loc[22, "tec"]
        assert r.loc[33, "tec_best_tier"] == "triage-fail"
        assert "triage:ses2MesFail" in r.loc[33, "tec"]

    def test_eclipsing_binary_catalogues(self, cache):
        r = self.run(cache)
        assert r.loc[22, "tess_eb"] == "P=15.0000(2x) morph=0.25"
        assert r.loc[33, "kostov_eb"] == "P=1.5000(same)"
        assert r.loc[11, "tess_eb"] == ""

    def test_second_opinion(self, cache):
        r = self.run(cache)
        assert r.loc[11, "second_opinion"] == "agrees"     # score 0.80, tier 1
        assert r.loc[22, "second_opinion"] == "against"    # score 0.02, EB label, tier 3
        assert r.loc[33, "second_opinion"] == "none"       # an EB-catalogue entry alone is reported, not counted
        assert r.loc[44, "second_opinion"] == "none"       # covered by nothing: not a clean bill of health

    def test_score_at_twice_the_period_is_an_alias_not_no_coverage(self, cache):
        # HD 224762: found at 6.64 d, scored by ExoMiner++ only as a 13.28 d TCE.
        r = self.run(cache)
        assert np.isnan(r.loc[55, "em2_score"])
        assert r.loc[55, "em2_alias"] == "2x"
        assert r.loc[55, "em2_alias_score"] == pytest.approx(0.74)
        assert r.loc[55, "second_opinion"] == "alias"
        # A score at the candidate's own period decides, whatever its aliases say.
        assert r.loc[11, "em2_alias"] == "2x" and r.loc[11, "em2_alias_score"] == pytest.approx(0.05)
        assert r.loc[11, "second_opinion"] == "agrees"
        assert r.loc[44, "em2_alias"] == "" and np.isnan(r.loc[44, "em2_alias_score"])

    def test_alias_never_overrides_evidence_against(self):
        row = pd.Series({"em2_score": np.nan, "em2_alias_score": 0.9, "em1_label": "EB(same)", "tec_best_tier": ""})
        assert xm.second_opinion(row) == "against"
        row = pd.Series({"em2_score": np.nan, "em2_alias_score": 0.9, "em1_label": "", "tec_best_tier": "T3"})
        assert xm.second_opinion(row) == "against"

    def test_second_opinion_mixed_score(self):
        row = pd.Series({"em2_score": 0.3, "em1_label": "", "tess_eb": "", "kostov_eb": "", "tec_best_tier": "T2"})
        assert xm.second_opinion(row) == "mixed"

    def test_empty_cache_loads_nothing(self, tmp_path):
        assert xm.load_catalogs(str(tmp_path)) == {}
