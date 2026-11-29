# RatesLab
### Fixed-Income Analytics & Risk Dashboard

**Developed by Ritwik Tarneja**

RatesLab is an interactive fixed-income analytics application built using Python and Streamlit. It enables users to price conventional fixed-rate bonds, measure interest-rate risk, and analyse bond price sensitivity under different yield scenarios.

The project combines financial mathematics with interactive visualization to demonstrate practical applications of bond valuation, duration, convexity, and risk management.

## Key Features

**1. Bond Pricing Engine**
- Prices fixed-rate bonds using discounted cash flows.
- Supports annual, semiannual, and quarterly coupon payments.
- Identifies premium, discount, and par bonds.

**2. Interest Rate Risk Analytics**
- Macaulay duration
- Modified duration
- DV01 (Dollar Value of One Basis Point)
- Convexity

**3. Yield Sensitivity Analysis**
- Interactive price-versus-yield shock visualization.
- Compares exact bond repricing with duration-only and duration-convexity approximations.
- Supports yield shocks from −200 to +200 basis points.

**4. Custom Rate Shock Simulator**
- Calculates the exact repriced bond value after a selected yield shock.
- Estimates the shocked price using duration and convexity.
- Measures approximation error.

## Technology Stack

- Python 3.12
- Streamlit
- NumPy
- Pandas
- Plotly
- Pytest

## Financial Methodology

Bond prices are calculated by discounting future coupon payments and principal at the bond's yield to maturity.

Macaulay duration measures the present-value-weighted average timing of cash flows.

Modified duration measures first-order bond price sensitivity to yield changes.

DV01 measures the approximate absolute change in bond price for a one-basis-point yield movement.

Convexity captures the second-order relationship between bond prices and yields.

For a yield change Δy, the second-order price approximation is:

`ΔP / P ≈ −D_modified × Δy + 0.5 × Convexity × (Δy)²`

## Model Assumptions and Limitations

- Conventional fixed-rate, non-callable bonds.
- Settlement occurs on a coupon payment date.
- Regular coupon periods and constant yield to maturity.
- No accrued interest, taxes, transaction costs, defaults or embedded options.
- Rate shocks represent changes in the bond's YTM, rather than a full term-structure repricing.
- Negative yields are mathematically permitted within the valid discounting domain.

This project is intended for educational and analytical purposes, not investment advice.

## Running Locally

Clone the repository:

`git clone https://github.com/ritwiktarneja/RatesLab.git`

Enter the directory:

`cd RatesLab`

Create and activate a virtual environment:

`python3 -m venv .venv`

`source .venv/bin/activate`

Install dependencies:

`python -m pip install -r requirements.txt`

Launch the dashboard:

`python -m streamlit run app.py`

## Testing

Run automated tests using:

`python -m pytest -q`

The initial test suite contains eight tests covering pricing behavior and basic risk-measure consistency.

## Future Development

- Yield curve construction and visualization
- Bond portfolio risk aggregation
- Key rate duration analysis
- Historical yield curve scenarios
- Improved numerical validation and automated testing

## Author

**Ritwik Tarneja**

MSc Finance — National University of Singapore

Former Fixed Income Trader — Axxela Research & Analytics

[GitHub](https://github.com/ritwiktarneja)