import pytest
from ammoniaeye.core import unionized_fraction, unionized_nh3, advice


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


def test_bad_input():
    with pytest.raises(ValueError):
        unionized_fraction(15, 25)
