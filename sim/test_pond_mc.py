"""Checks on the AmmoniaEye pond simulation."""
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pond_mc  # noqa: E402

S = pond_mc.SETTINGS
RUNS = 6


def run(name, **changes):
    return pond_mc.evaluate(replace(S[name], **changes), RUNS, 5)


def test_perfect_sensors_make_no_oxygen_or_buffering_errors():
    r = run("perfect sensors, cup read once a day")
    for p in ("aerate", "reduce aeration", "check buffering"):
        assert r[p]["missed_share_of_true"] == 0 and r[p]["false_share_of_shown"] == 0


def test_once_a_day_cup_read_gives_false_ammonia_prompts_even_with_perfect_sensors():
    r = run("perfect sensors, cup read once a day")
    assert r["exchange water"]["false_share_of_shown"] > 0.15


def test_afternoon_read_trades_false_alarms_for_misses():
    morning = run("fresh calibration, continuous colour read")
    afternoon = run("fresh calibration, cup read at 16:00 (afternoon pH peak)")
    assert afternoon["exchange water"]["false_share_of_shown"] < morning["exchange water"]["false_share_of_shown"]
    assert afternoon["exchange water"]["missed_share_of_true"] > morning["exchange water"]["missed_share_of_true"]


def test_fouled_oxygen_probe_over_aerates():
    clean = run("fresh calibration, continuous colour read")
    fouled = run("two weeks of fouling, no recalibration")
    assert fouled["aerate"]["false_share_of_shown"] > 2 * clean["aerate"]["false_share_of_shown"]
    assert fouled["reduce aeration"]["missed_share_of_true"] > 2 * clean["reduce aeration"]["missed_share_of_true"]


def test_uses_the_kits_own_limits():
    from ammoniaeye import core
    assert (core.DO_LOW_MG_L, core.NH3_LIMIT_MG_L) == (4.0, 0.02)
