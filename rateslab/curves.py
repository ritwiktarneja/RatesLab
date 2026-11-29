
import numpy as np


def validate_curve(curve):
    """
    Curve is a dictionary:
    {maturity_in_years: yield_in_percent}
    Example: {2: 3.5, 5: 3.7, 10: 4.1}
    """
    if len(curve) < 2:
        raise ValueError("At least two maturities required.")

    for maturity, yield_pct in curve.items():
        if not np.isfinite(maturity) or maturity <= 0:
            raise ValueError("Invalid maturity.")
        if not np.isfinite(yield_pct):
            raise ValueError("Invalid yield.")


def interpolate_yield(curve, maturity):
    """Linear interpolation between observed tenors."""
    validate_curve(curve)

    tenors = np.array(sorted(curve.keys()), dtype=float)
    yields = np.array([curve[t] for t in tenors])

    if maturity < tenors[0] or maturity > tenors[-1]:
        raise ValueError("Extrapolation is not supported.")

    return float(np.interp(maturity, tenors, yields))


def curve_spread(curve, short_tenor, long_tenor):
    """
    Long yield minus short yield, in basis points.
    """
    if short_tenor >= long_tenor:
        raise ValueError("Short tenor must be smaller.")

    short_yield = interpolate_yield(curve, short_tenor)
    long_yield = interpolate_yield(curve, long_tenor)

    return (long_yield - short_yield) * 100


def parallel_shift(curve, shock_bps):
    """Shift every yield by the same number of bps."""
    validate_curve(curve)

    return {
        t: y + shock_bps / 100
        for t, y in curve.items()
    }


def twist_curve(curve, short_shock_bps, long_shock_bps):
    """
    Apply a linearly interpolated shock between
    the shortest and longest observed maturities.
    """
    validate_curve(curve)

    tenors = sorted(curve)
    t_min, t_max = tenors[0], tenors[-1]

    shifted = {}

    for t, y in curve.items():
        weight = (t - t_min) / (t_max - t_min)

        shock = (
            short_shock_bps * (1 - weight)
            + long_shock_bps * weight
        )

        shifted[t] = y + shock / 100

    return shifted
