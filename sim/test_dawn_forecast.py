import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dawn_forecast import nights  # noqa: E402


def test_forecast_runs_and_counts_add_up():
    r = nights(runs=3, seed=1)
    assert r["nights"] == 3 * 13
    assert r["hit"] + r["missed"] == r["true_low"]
    assert r["hit"] + r["false"] == r["warned"]
    assert 0 <= r["missed_share_of_true_low"] <= 1
