import pytest
from ammoniaeye.core import unionized_fraction, unionized_nh3, advice, tan_as_n, nh3_n_to_nh3


def test_fraction_rises_with_ph_and_temperature():
    assert unionized_fraction(8.0, 28) > unionized_fraction(7.0, 28)
    assert unionized_fraction(8.0, 30) > unionized_fraction(8.0, 20)


def test_known_order_of_magnitude():
    # about 5 percent unionized at pH 8, 25 C (published tables give roughly 0.05)
    assert 0.04 < unionized_fraction(8.0, 25) < 0.07


def test_nh3_scales_with_tan():
    assert unionized_nh3(2.0, 8.0, 25) == pytest.approx(2 * unionized_nh3(1.0, 8.0, 25))


def test_advice_low_oxygen():
    msgs = advice(3.0, 0.0, 0.1)
    assert any("aerating" in m for m in msgs) and any("feeding" in m for m in msgs)


def test_advice_quiet_when_fine():
    assert advice(5.0, 0.01, 0.1) == []


def test_units_are_nitrogen_and_kit_readings_convert():
    # 1 mg/L NH3 is 0.822 mg/L N; 1 mg/L NH4+ is 0.776 mg/L N
    assert tan_as_n(1.0, "N") == 1.0
    assert tan_as_n(1.0, "NH3") == pytest.approx(14.007 / 17.031)
    assert tan_as_n(1.0, "NH4") == pytest.approx(14.007 / 18.039)
    assert nh3_n_to_nh3(0.0165) == pytest.approx(0.0201, abs=1e-4)
    with pytest.raises(ValueError):
        tan_as_n(1.0, "ppm")


def test_missing_or_impossible_readings_are_named_not_silent():
    nan, inf = float("nan"), float("inf")
    for bad in (nan, inf, -inf, None, -1.0):
        assert any("check the sensor" in m for m in advice(bad, 0.01, 0.1))
        assert any("check the sensor" in m for m in advice(5.0, bad, 0.1))
    # a bad ammonia value does not hide a real oxygen problem
    msgs = advice(3.0, nan, 0.1)
    assert any("aerating" in m for m in msgs) and any("ammonia" in m for m in msgs)
    for f in (lambda: tan_as_n(nan, "N"), lambda: unionized_nh3(inf, 8, 25),
              lambda: unionized_fraction(nan, 25), lambda: unionized_fraction(8, nan)):
        with pytest.raises(ValueError):
            f()


def test_stale_ammonia_is_flagged():
    assert not any("stale" in m for m in advice(5.0, 0.01, 0.1, nh3_age_h=6))
    assert any("stale" in m for m in advice(5.0, 0.01, 0.1, nh3_age_h=30))
    assert any("stale" in m for m in advice(5.0, 0.01, 0.1, nh3_age_h=10, stale_h=8))
    assert advice(5.0, 0.01, 0.1) == []   # age unknown: no flag


def test_bad_input():
    with pytest.raises(ValueError):
        unionized_fraction(15, 25)
