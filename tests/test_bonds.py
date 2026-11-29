
import pytest

from rateslab.bonds import bond_price, bond_risk


def test_par_bond():
    assert bond_price(1000, 0.05, 0.05, 5, 2) == pytest.approx(1000)


def test_discount_bond():
    assert bond_price(1000, 0.05, 0.06, 5, 2) == pytest.approx(
        957.35, abs=0.01
    )


def test_zero_yield():
    assert bond_price(1000, 0.15, 0, 30, 2) == pytest.approx(5500)


def test_zero_coupon():
    expected = 1000 / (1.03 ** 10)
    assert bond_price(1000, 0, 0.06, 5, 2) == pytest.approx(expected)


def test_duration_positive():
    risk = bond_risk(1000, 0.05, 0.06, 5, 2)
    assert risk["modified_duration"] > 0
    assert risk["macaulay_duration"] > 0


def test_dv01():
    risk = bond_risk(1000, 0.05, 0.06, 5, 2)
    price = bond_price(1000, 0.05, 0.06, 5, 2)

    expected = price * risk["modified_duration"] * 0.0001

    assert risk["dv01"] == pytest.approx(expected)


def test_convexity_positive():
    risk = bond_risk(1000, 0.05, 0.06, 5, 2)
    assert risk["convexity"] > 0


def test_price_falls_when_yield_rises():
    price_low = bond_price(1000, 0.05, 0.04, 5, 2)
    price_high = bond_price(1000, 0.05, 0.08, 5, 2)

    assert price_low > price_high
