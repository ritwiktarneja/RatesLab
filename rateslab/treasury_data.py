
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
