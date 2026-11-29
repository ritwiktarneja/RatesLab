
from io import StringIO

import pandas as pd
import requests


ECB_BASE = "https://data-api.ecb.europa.eu/service/data/YC"

ECB_TENORS = [1, 2, 3, 5, 7, 10, 20, 30]


def latest_ecb_curve():
    """
    Download the latest common-date ECB AAA par curve.

    Returns:
        (observation_date, {tenor_years: yield_percent})
    """
    curves = {}

    for tenor in ECB_TENORS:
        key = (
            "B.U2.EUR.4F.G_N_A.SV_C_YM."
            f"PY_{tenor}Y"
        )

        response = requests.get(
            f"{ECB_BASE}/{key}",
            params={"lastNObservations": 10},
            headers={"Accept": "text/csv"},
            timeout=30,
        )
        response.raise_for_status()

        df = pd.read_csv(StringIO(response.text))

        required = {"TIME_PERIOD", "OBS_VALUE"}
        if not required.issubset(df.columns):
            raise ValueError(
                f"Unexpected ECB response for {tenor}Y"
            )

        df["TIME_PERIOD"] = pd.to_datetime(
            df["TIME_PERIOD"], errors="coerce"
        )
        df["OBS_VALUE"] = pd.to_numeric(
            df["OBS_VALUE"], errors="coerce"
        )

        df = df.dropna(
            subset=["TIME_PERIOD", "OBS_VALUE"]
        )

        curves[tenor] = {
            row["TIME_PERIOD"].date(): float(
                row["OBS_VALUE"]
            )
            for _, row in df.iterrows()
        }

    common_dates = set.intersection(
        *(set(series) for series in curves.values())
    )

    if not common_dates:
        raise ValueError(
            "No common ECB observation date found."
        )

    latest_date = max(common_dates)

    return latest_date, {
        tenor: curves[tenor][latest_date]
        for tenor in ECB_TENORS
    }
