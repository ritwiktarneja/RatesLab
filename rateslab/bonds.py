
def bond_price(face_value, coupon_rate, ytm, years, frequency=2):
    """
    Calculate the price of a fixed-rate bond.

    Rates are decimals:
    5% = 0.05
    """

    periods = years * frequency
    coupon = face_value * coupon_rate / frequency
    periodic_yield = ytm / frequency

    price = sum(
        (coupon + (face_value if t == periods else 0))
        / (1 + periodic_yield) ** t
        for t in range(1, periods + 1)
    )

    return price


if __name__ == "__main__":
    result = bond_price(
        face_value=1000,
        coupon_rate=0.05,
        ytm=0.06,
        years=5,
        frequency=2
    )

    print(f"Bond Price: ${result:,.2f}")


def bond_risk(face_value, coupon_rate, ytm, years, frequency=2):
    """
    Calculate duration, DV01 and convexity.

    Assumes a fixed-rate bond with regular coupon periods.
    Returns DV01 as a positive dollar sensitivity.
    """
    if face_value <= 0 or years <= 0:
        raise ValueError("Face value and maturity must be positive.")
    if frequency not in (1, 2, 4):
        raise ValueError("Unsupported coupon frequency.")
    if coupon_rate < 0 or ytm <= -frequency:
        raise ValueError("Invalid coupon or yield.")
    if years * frequency != int(years * frequency):
        raise ValueError("Maturity must contain whole coupon periods.")

    periods = int(years * frequency)
    coupon = face_value * coupon_rate / frequency
    periodic_yield = ytm / frequency

    cash_flows = [
        coupon + (face_value if t == periods else 0)
        for t in range(1, periods + 1)
    ]

    pv_cash_flows = [
        cf / (1 + periodic_yield) ** t
        for t, cf in enumerate(cash_flows, start=1)
    ]

    price = sum(pv_cash_flows)

    macaulay = sum(
        (t / frequency) * pv
        for t, pv in enumerate(pv_cash_flows, start=1)
    ) / price

    modified = macaulay / (1 + periodic_yield)

    dv01 = price * modified * 0.0001

    convexity = sum(
        t * (t + 1) * pv
        for t, pv in enumerate(pv_cash_flows, start=1)
    ) / (price * frequency**2 * (1 + periodic_yield)**2)

    return {
        "macaulay_duration": macaulay,
        "modified_duration": modified,
        "dv01": dv01,
        "convexity": convexity
    }
