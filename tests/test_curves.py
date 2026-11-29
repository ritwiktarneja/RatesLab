
import pytest

from rateslab.curves import (
    interpolate_yield,
    curve_spread,
    parallel_shift,
    twist_curve,
)

from rateslab.sample_data import (
    USD_SAMPLE,
    EUR_SAMPLE,
)


def test_us_2s10s():
    assert curve_spread(
        USD_SAMPLE, 2, 10
    ) == pytest.approx(60)


def test_eur_2s10s():
    assert curve_spread(
        EUR_SAMPLE, 2, 10
    ) == pytest.approx(70)


def test_us_5s30s():
    assert curve_spread(
        USD_SAMPLE, 5, 30
    ) == pytest.approx(80)


def test_interpolation():
    curve = {2: 3.0, 10: 5.0}

    assert interpolate_yield(
        curve, 6
    ) == pytest.approx(4.0)


def test_parallel_shift():
    shifted = parallel_shift(
        USD_SAMPLE, 100
    )

    assert shifted[2] == pytest.approx(4.60)
    assert shifted[10] == pytest.approx(5.20)

    # Parallel shifts preserve curve spreads.
    assert curve_spread(
        shifted, 2, 10
    ) == pytest.approx(60)


def test_steepening():
    curve = {2: 3.0, 10: 4.0}

    shifted = twist_curve(
        curve,
        short_shock_bps=-25,
        long_shock_bps=25,
    )

    assert curve_spread(
        shifted, 2, 10
    ) == pytest.approx(150)


def test_no_extrapolation():
    with pytest.raises(ValueError):
        interpolate_yield(
            USD_SAMPLE, 40
        )
