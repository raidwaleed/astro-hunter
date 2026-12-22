"""The shared ExoFOP TOI/cTOI loader must fail closed (discovery_pipeline/common/exofop_lists.py)."""
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from discovery_pipeline.common import exofop_lists as xl  # noqa: E402


class _Resp:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        pass


def _table(n, col="TIC ID"):
    return f"{col},TOI\n" + "".join(f"{100000 + i},{i}.01\n" for i in range(n))


class _Session:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = 0

    def get(self, url, timeout=None, **kw):
        self.calls += 1
        a = self.answers[min(self.calls - 1, len(self.answers) - 1)]
        if isinstance(a, Exception):
            raise a
        return _Resp(a)


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(xl.time, "sleep", lambda s: None)


def test_a_failed_download_raises(tmp_path):
    s = _Session(IOError("timeout"))
    with pytest.raises(RuntimeError, match="TOI"):
        xl.load_exofop_table("TOI", "u", str(tmp_path / "c.csv"), session=s)
    assert s.calls == xl.TRIES


def test_a_truncated_list_raises(tmp_path):
    with pytest.raises(RuntimeError, match="only 50 TICs"):
        xl.load_exofop_table("cTOI", "u", str(tmp_path / "c.csv"), session=_Session(_table(50)))


def test_a_table_without_tic_column_raises(tmp_path):
    with pytest.raises(RuntimeError, match="no TIC column"):
        xl.load_exofop_table("TOI", "u", str(tmp_path / "c.csv"), session=_Session(_table(1500, col="ID")))


def test_a_retry_succeeds_and_writes_the_cache(tmp_path):
    cache = tmp_path / "c.csv"
    df, tics, src = xl.load_exofop_table("TOI", "u", str(cache), session=_Session(IOError("x"), _table(1500)))
    assert len(tics) == 1500 and src == "network" and cache.exists()


def test_a_fresh_cache_is_used_and_a_stale_one_is_not(tmp_path):
    cache = tmp_path / "c.csv"
    cache.write_text(_table(1200))
    s = _Session(IOError("x"))
    _, tics, src = xl.load_exofop_table("TOI", "u", str(cache), session=s)
    assert len(tics) == 1200 and src.startswith("cache") and s.calls == 0
    old = time.time() - 8 * 86400
    os.utime(cache, (old, old))
    with pytest.raises(RuntimeError):
        xl.load_exofop_table("TOI", "u", str(cache), session=_Session(IOError("x")))


def test_a_truncated_cache_is_not_trusted(tmp_path):
    cache = tmp_path / "c.csv"
    cache.write_text(_table(30))
    _, tics, src = xl.load_exofop_table("TOI", "u", str(cache), session=_Session(_table(1500)))
    assert len(tics) == 1500 and src == "network"


def test_load_known_tics_needs_both_lists(tmp_path, monkeypatch):
    class Split:
        def get(self, url, timeout=None, **kw):
            if "ctoi" in url:
                raise IOError("cTOI down")
            return _Resp(_table(1500))
    with pytest.raises(RuntimeError, match="cTOI"):
        xl.load_known_tics(str(tmp_path), session=Split(), log=None)
