
import pytest

from rateslab.bonds import bond_price, bond_risk


FACE = 1000
COUPON = 0.05
YIELD = 0.06
YEARS = 5
FREQUENCY = 2


def price_at(yield_rate):
    return bond_price(
        FACE, COUPON, yield_rate, YEARS, FREQUENCY
    )


def test_price_against_independent_cashflows():
    coupon_payment = FACE * COUPON / FREQUENCY

    expected = sum(
        coupon_payment / (1 + YIELD / FREQUENCY) ** t
        for t in range(1, YEARS * FREQUENCY + 1)
    )

    expected += FACE / (
        1 + YIELD / FREQUENCY
    ) ** (YEARS * FREQUENCY)

    assert price_at(YIELD) == pytest.approx(
        expected, rel=1e-12
    )


def test_modified_duration_finite_difference():
    h = 0.00001

    p0 = price_at(YIELD)
    p_up = price_at(YIELD + h)
    p_down = price_at(YIELD - h)

    numerical_duration = (
        p_down - p_up
    ) / (2 * h * p0)

    analytical_duration = bond_risk(
        FACE, COUPON, YIELD, YEARS, FREQUENCY
    )["modified_duration"]

    assert analytical_duration == pytest.approx(
        numerical_duration, rel=1e-6
    )


def test_dv01_finite_difference():
    h = 0.0001

    p_up = price_at(YIELD + h)
    p_down = price_at(YIELD - h)

    numerical_dv01 = (p_down - p_up) / 2

    analytical_dv01 = bond_risk(
        FACE, COUPON, YIELD, YEARS, FREQUENCY
    )["dv01"]

    assert analytical_dv01 == pytest.approx(
        numerical_dv01, rel=1e-5
    )


def test_convexity_finite_difference():
    h = 0.0001

    p0 = price_at(YIELD)
    p_up = price_at(YIELD + h)
    p_down = price_at(YIELD - h)

    numerical_convexity = (
        p_up + p_down - 2 * p0
    ) / (p0 * h**2)

    analytical_convexity = bond_risk(
        FACE, COUPON, YIELD, YEARS, FREQUENCY
    )["convexity"]

    assert analytical_convexity == pytest.approx(
        numerical_convexity, rel=1e-5
    )
