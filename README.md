# RatesLab
### Fixed-Income Analytics & Global Yield Curve Dashboard

**Developed by Ritwik Tarneja**

[**Live Dashboard**](https://rateslab-ritwik.streamlit.app/) | [**GitHub Repository**](https://github.com/ritwiktarneja/RatesLab)

---

## Overview

RatesLab is an interactive fixed-income analytics platform developed using Python and Streamlit. It combines bond valuation, interest-rate risk measurement, yield-curve analysis, and scenario modelling within a unified financial dashboard.

The platform integrates official US Treasury and European Central Bank data, allowing users to explore government bond yield curves, analyse maturity spreads, and simulate changes in interest-rate environments.

RatesLab was developed as an independent finance project to demonstrate practical applications of financial mathematics, quantitative analysis, and Python-based financial modelling.

## Key Features

### 1. Bond Pricing Engine

- Prices conventional fixed-rate bonds using discounted cash-flow methodology.
- Supports annual, semiannual, and quarterly coupon payments.
- Calculates bond prices as a percentage of face value.
- Identifies premium, discount, and par bonds.
- Visualizes coupon and principal cash-flow schedules.

### 2. Interest Rate Risk Analytics

Calculates four fundamental bond risk measures:

- **Macaulay Duration:** Present-value-weighted average timing of cash flows.
- **Modified Duration:** First-order percentage price sensitivity to yield changes.
- **DV01:** Approximate dollar price sensitivity to a one-basis-point yield movement.
- **Convexity:** Second-order sensitivity capturing the curvature of the bond price-yield relationship.

### 3. Yield Sensitivity Analysis

- Interactive bond price sensitivity charts.
- Compares exact bond repricing against duration-only and duration-convexity approximations.
- Supports yield shocks ranging from −200 to +200 basis points.
- Demonstrates the limitations of linear duration approximations.

### 4. Interest Rate Shock Simulator

- Simulates hypothetical changes in bond yields.
- Calculates exact shocked bond prices.
- Estimates prices using duration and convexity.
- Displays approximation errors and scenario comparisons.

### 5. Global Yield Curve Analytics

RatesLab supports both US Treasury and euro-area government bond yield curves.

**US Treasury Market**
- Automatically retrieves nominal Treasury par yields from the US Department of the Treasury.
- Covers maturities from 1 to 30 years.
- Displays yield-curve observations with their corresponding dates.

**Euro-Area Government Bond Market**
- Retrieves AAA-rated euro-area government bond par yields through the European Central Bank Data API.
- Supports maturity-based yield analysis.
- Displays official ECB observations and source information.

**Curve Analytics**
- Interactive yield-curve visualization.
- 2s10s and 5s30s maturity spread calculations.
- Linear yield interpolation between observed maturities.
- Parallel yield-curve shifts.
- Steepening and flattening scenarios.
- Comparison of original and scenario-adjusted curves.

Market data is cached for six hours to reduce unnecessary API requests. Data refreshes when the application reruns after the cache expires; observations are not necessarily real-time.

## Technology Stack

| Technology | Application |
|---|---|
| Python 3.12 | Financial calculations and application logic |
| Streamlit | Interactive dashboard |
| Pandas | Financial data processing |
| NumPy | Numerical calculations |
| Plotly | Interactive financial visualizations |
| Requests | Official market-data retrieval |
| Pytest | Automated testing |
| Git & GitHub | Version control and source-code hosting |
| Streamlit Community Cloud | Application deployment |

## Financial Methodology

### Bond Valuation

Bond prices are calculated by discounting future coupon payments and principal at the bond's yield to maturity.

For a fixed-rate bond:

**P = Σ CFₜ / (1 + y/m)ᵗ**

Where:

- P = Bond price
- CFₜ = Cash flow in period t
- y = Nominal annual yield to maturity
- m = Coupon payments per year
- t = Coupon period

### Modified Duration

Modified duration measures the approximate percentage change in bond price resulting from a change in yield.

**ΔP / P ≈ −D_modified × Δy**

### DV01

DV01 approximates the absolute dollar change in bond price for a one-basis-point yield movement.

**DV01 ≈ P × D_modified × 0.0001**

### Convexity

Convexity improves duration-based price-change estimates by accounting for the nonlinear relationship between bond prices and yields.

**ΔP / P ≈ −D_modified × Δy + 0.5 × Convexity × (Δy)²**

### Yield Curve Spreads

Maturity spreads are calculated as:

**Curve Spread (bps) = (Long-Maturity Yield − Short-Maturity Yield) × 100**

Examples include:

- 2s10s: 10-year yield minus 2-year yield.
- 5s30s: 30-year yield minus 5-year yield.

### Curve Scenario Modelling

RatesLab supports:

- **Parallel shifts:** Identical basis-point changes across observed maturities.
- **Steepening scenarios:** Lower short-end yields and higher long-end yields.
- **Flattening scenarios:** Higher short-end yields and lower long-end yields.

Curve twists are implemented using linearly interpolated yield shocks between the shortest and longest observed maturities.

These scenarios are hypothetical and do not represent forecasts.

## Market Data Sources

### US Department of the Treasury

Official US Treasury nominal par yield-curve observations.

Source: https://home.treasury.gov/resource-center/data-chart-center/interest-rates

### European Central Bank

AAA-rated euro-area government bond par yield-curve observations.

Source: https://data.ecb.europa.eu/

The two sources use different underlying instruments and estimation methodologies. Their yields should not be interpreted as directly equivalent or as executable cross-currency trading spreads.

## Model Assumptions and Limitations

- Bond pricing assumes conventional fixed-rate, non-callable bonds.
