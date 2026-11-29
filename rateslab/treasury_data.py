
import pandas as pd

TREASURY_TENORS = {
    "1 Yr": 1,
    "2 Yr": 2,
    "3 Yr": 3,
    "5 Yr": 5,
    "7 Yr": 7,
    "10 Yr": 10,
    "20 Yr": 20,
    "30 Yr": 30,
}


def load_treasury_csv(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()

    if "Date" not in df.columns:
        raise ValueError("Treasury CSV has no Date column.")

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    available = {
        col: tenor
        for col, tenor in TREASURY_TENORS.items()
        if col in df.columns
    }

    if len(available) < 2:
        raise ValueError("Insufficient Treasury tenors.")

    for col in available:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df = df.dropna(subset=["Date"])
    df = df.sort_values("Date")

    return df, available


def latest_treasury_curve(path):
    df, tenors = load_treasury_csv(path)

    for _, row in df.iloc[::-1].iterrows():
        curve = {
            tenor: float(row[col])
            for col, tenor in tenors.items()
            if pd.notna(row[col])
        }

        if len(curve) >= 2:
            return row["Date"].date(), curve

    raise ValueError("No usable Treasury curve found.")


import requests
import xml.etree.ElementTree as ET
from datetime import datetime

TREASURY_XML_URL = (
    "https://home.treasury.gov/resource-center/"
    "data-chart-center/interest-rates/pages/xml"
)

XML_TENORS = {
    "BC_1YEAR": 1,
    "BC_2YEAR": 2,
    "BC_3YEAR": 3,
    "BC_5YEAR": 5,
    "BC_7YEAR": 7,
    "BC_10YEAR": 10,
    "BC_20YEAR": 20,
    "BC_30YEAR": 30,
}


def fetch_latest_treasury_curve():
    """
    Fetch the latest available US Treasury par yield
    curve from the official XML feed.
    """

    response = requests.get(
        TREASURY_XML_URL,
        params={
            "data": "daily_treasury_yield_curve",
            "field_tdr_date_value": datetime.now().year,
        },
        timeout=(10, 30),
    )

    response.raise_for_status()

    root = ET.fromstring(response.content)

    observations = []

    for entry in root.iter():
        if not entry.tag.endswith("entry"):
            continue

        values = {}

        for element in entry.iter():
            tag = element.tag.split("}")[-1]

            if element.text:
                values[tag] = element.text.strip()

        date_text = values.get("NEW_DATE")

        if not date_text:
            continue

        date = datetime.fromisoformat(
            date_text.replace("Z", "+00:00")
        ).date()

        curve = {}

        for field, tenor in XML_TENORS.items():
            value = values.get(field)

            if value:
                curve[tenor] = float(value)

        if len(curve) >= 2:
            observations.append((date, curve))

    if not observations:
        raise ValueError(
            "No usable Treasury observations in XML."
        )

    return max(observations, key=lambda x: x[0])
