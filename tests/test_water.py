import math

import pytest
from ammoniaeye import water
from ammoniaeye.core import advice, unionized_fraction, unionized_nh3


def test_standard_seawater_conductivity_gives_salinity_35():
    # PSS-78: standard seawater (S = 35) has the same conductivity as the KCl standard at 15 C
    assert water.salinity_from_ec(42914, 15) == pytest.approx(35.0, abs=0.01)
    c35_25 = 42914 * water._rt(25)
    assert water.salinity_from_ec(c35_25, 25) == pytest.approx(35.0, abs=0.01)


def test_salinity_rises_with_conductivity_and_fresh_water_is_near_zero():
    assert water.salinity_from_ec(500) < 0.5
    assert water.salinity_from_ec(17000) < water.salinity_from_ec(30000)
    with pytest.raises(ValueError):
        water.salinity_from_ec(-1)


def test_oxygen_solubility_matches_published_tables():
    # Garcia and Gordon 1992: about 9.09 mg/L at 20 C fresh, 7.56 at 30 C fresh
    assert water.do_saturation(20, 0) == pytest.approx(9.09, abs=0.03)
    assert water.do_saturation(30, 0) == pytest.approx(7.56, abs=0.03)
    assert water.do_saturation(28, 20) < water.do_saturation(28, 10) < water.do_saturation(28, 0)


def test_uncompensated_probe_reads_high_in_brackish_water():
    corrected = water.correct_do_for_salinity(4.0, 28, 20)
    assert corrected == pytest.approx(4.0 * 7.00 / 7.83, abs=0.02)   # about 11% lower
    assert water.correct_do_for_salinity(4.0, 28, 0) == pytest.approx(4.0)


def test_salinity_lowers_toxic_ammonia_share_a_little():
    fresh = unionized_fraction(8.0, 28)
    assert unionized_fraction(8.0, 28, 10) == pytest.approx(fresh * 10 ** -0.0295, rel=0.01)
    assert unionized_fraction(8.0, 28, 20) < unionized_fraction(8.0, 28, 10) < fresh
    assert unionized_nh3(1.0, 8.0, 28, 0) == pytest.approx(unionized_nh3(1.0, 8.0, 28))
    with pytest.raises(ValueError):
        unionized_fraction(8.0, 28, -1)


def test_projection_is_a_straight_line_and_refuses_bad_input():
    assert water.project_do([19, 20, 21], [7.0, 6.5, 6.0], 30) == pytest.approx(1.5)
    assert water.project_do([19, 21], [5, 1], 40) == 0.0   # never below zero
    with pytest.raises(ValueError):
        water.project_do([19], [7], 30)
    with pytest.raises(ValueError):
        water.project_do([19, 19.5], [7, 6.9], 30)
    with pytest.raises(ValueError):
        water.project_do([19, 21], [7, 6], 20)


def test_alarms():
    assert water.alarms(6.0, 28) == []
    assert water.alarms(2.5, 28) == ["DO_LOW"]
    assert water.alarms(6.0, 28, projected_dawn_do_mg_l=3.5) == ["DO_FORECAST"]
    assert water.alarms(6.0, 12) == ["COLD"]
    assert water.alarms(6.0, 41) == ["HOT"]
    assert water.alarms(6.0, 12, profile_name="mullet") == []
    # a bad or old reading sounds SENSOR and never hides a real oxygen problem
    assert water.alarms(float("nan"), 28) == ["SENSOR"]
    assert water.alarms(2.0, float("nan")) == ["SENSOR", "DO_LOW"]
    assert water.alarms(2.0, 28, seconds_since_reading=7200) == ["SENSOR"]
    with pytest.raises(ValueError):
        water.alarms(5, 28, profile_name="carp")
    assert set(water.ALARM_TEXT) >= {"SENSOR", "DO_LOW", "DO_FORECAST", "COLD", "HOT"}


def test_nitrite_ratio():
    assert water.nitrite_check(0.5, 10)
    assert not water.nitrite_check(1.0, 5)
    assert water.nitrite_check(0, 0)


def test_advice_defaults_unchanged_and_profile_adds_prompts():
    assert advice(5.0, 0.01, 0.1) == []
    msgs = advice(5.0, 0.1, 0.1, profile_name="tilapia")
    assert any("act today" in m for m in msgs)
    assert not any("act today" in m for m in advice(5.0, 0.05, 0.1, profile_name="tilapia"))
    assert any("comfort range" in m for m in advice(5.0, 0.01, 0.1, profile_name="tilapia", salinity_ppt=8))
    assert not advice(5.0, 0.01, 0.1, profile_name="mullet", salinity_ppt=30)
    assert any("brown blood" in m for m in advice(5.0, 0.01, 0.1, nitrite_n_mg_l=1.0, chloride_mg_l=5))
    assert any("nitrite or chloride" in m for m in advice(5.0, 0.01, 0.1, nitrite_n_mg_l=-1, chloride_mg_l=5))
