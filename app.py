from rateslab.curves import curve_spread, parallel_shift, twist_curve
from rateslab.treasury_data import fetch_latest_treasury_curve
from rateslab.ecb_data import latest_ecb_curve

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from rateslab.bonds import bond_price, bond_risk

# ==========================================
# PAGE CONFIGURATION
# ==========================================
@st.cache_data(ttl=21600, show_spinner=False)
def load_market_curves():
    usd_date, usd_curve = fetch_latest_treasury_curve()
    eur_date, eur_curve = latest_ecb_curve()

    return {
        "USD": (usd_date, usd_curve),
        "EUR": (eur_date, eur_curve),
    }
st.set_page_config(
    page_title="RatesLab | Fixed Income Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# PROFESSIONAL DARK THEME
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #E2E8F0;
    }

    [data-testid="stSidebar"] {
        background-color: #111B2E;
        border-right: 1px solid #243249;
    }

    [data-testid="stMetric"] {
        background: #142137;
        border: 1px solid #283A55;
        border-radius: 12px;
        padding: 18px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stMetricValue"] {
        color: #F1F5F9;
    }

    h1, h2, h3 {
        color: #F1F5F9;
    }

    div.stButton > button {
        border-radius: 8px;
    }

    hr {
        border-color: #26364D;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

st.title("RatesLab")
st.caption(
    "FIXED INCOME ANALYTICS  |  BOND VALUATION  |  INTEREST RATE RISK"
)

st.markdown(
    "**An interactive fixed-income research platform** "
    "developed by Ritwik Tarneja."
)

st.divider()

# ==========================================
# SIDEBAR INPUTS
# ==========================================

with st.sidebar:
    st.title("RatesLab")
    st.caption("MARKET ANALYTICS TERMINAL")

    st.divider()
    st.subheader("Bond Configuration")

    face = st.number_input(
        "Face Value ($)",
        min_value=100.0,
        value=1000.0,
        step=100.0,
    )

    coupon = st.slider(
        "Annual Coupon Rate (%)",
        min_value=0.0,
        max_value=15.0,
        value=5.0,
        step=0.25,
    )

    ytm = st.slider(
        "Yield to Maturity (%)",
        min_value=0.0,
        max_value=15.0,
        value=6.0,
        step=0.25,
    )

    years = st.slider(
        "Years to Maturity",
        min_value=1,
        max_value=30,
        value=5,
    )

    frequency = st.selectbox(
        "Coupon Payments per Year",
        options=[1, 2, 4],
        index=1,
        format_func=lambda x: {
            1: "Annual",
            2: "Semiannual",
            4: "Quarterly",
        }[x],
    )

    st.divider()
    st.caption("Model: Fixed-rate, option-free bond")
    st.caption("Pricing convention: Coupon-date settlement")

# ==========================================
# FINANCIAL CALCULATIONS
# ==========================================

coupon_decimal = coupon / 100
base_yield = ytm / 100

price = bond_price(
    face_value=face,
    coupon_rate=coupon_decimal,
    ytm=base_yield,
    years=years,
    frequency=frequency,
)

risk = bond_risk(
    face_value=face,
    coupon_rate=coupon_decimal,
    ytm=base_yield,
    years=years,
    frequency=frequency,
)

modified_duration = risk["modified_duration"]
macaulay_duration = risk["macaulay_duration"]
dv01 = risk["dv01"]
convexity = risk["convexity"]

price_pct = price / face * 100

if price > face + 0.005:
    status = "Premium"
elif price < face - 0.005:
    status = "Discount"
else:
    status = "At Par"

# ==========================================
# TOP-LEVEL METRICS
# ==========================================

st.subheader("Market Overview")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Bond Price", f"${price:,.2f}")
k2.metric("Yield to Maturity", f"{ytm:.2f}%")
k3.metric("Modified Duration", f"{modified_duration:.2f}")
k4.metric("DV01", f"${dv01:.4f}")

st.caption(
    f"Bond Status: {status}  |  "
    f"Price: {price_pct:.2f}% of Par  |  "
    f"Maturity: {years} years"
)

st.divider()

# ==========================================
# NAVIGATION TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Bond Valuation",
    "Risk Analytics",
    "Yield Sensitivity",
    "Rate Shock Simulator",
    "Global Yield Curves",
])

# ==========================================
# TAB 1 — BOND VALUATION
# ==========================================

with tab1:
    st.header("Bond Valuation")

    a, b, c = st.columns(3)

    a.metric("Present Value", f"${price:,.2f}")
    b.metric("Face Value", f"${face:,.2f}")
    c.metric("Price (% of Par)", f"{price_pct:.2f}%")

    st.subheader("Cash Flow Schedule")

    coupon_payment = face * coupon_decimal / frequency
    periods = years * frequency

    cashflows = []

    for t in range(1, periods + 1):
        payment = coupon_payment
        principal = face if t == periods else 0

        pv = (payment + principal) / (
            1 + base_yield / frequency
        ) ** t

        cashflows.append({
            "Year": t / frequency,
            "Coupon": payment,
            "Principal": principal,
            "Present Value": pv,
        })

    cf_df = pd.DataFrame(cashflows)

    fig_cf = go.Figure()

    fig_cf.add_trace(go.Bar(
        x=cf_df["Year"],
        y=cf_df["Coupon"],
        name="Coupon",
        marker_color="#38BDF8",
    ))

    fig_cf.add_trace(go.Bar(
        x=cf_df["Year"],
        y=cf_df["Principal"],
        name="Principal",
        marker_color="#F59E0B",
    ))

    fig_cf.update_layout(
        barmode="stack",
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        xaxis_title="Years",
        yaxis_title="Cash Flow ($)",
        height=400,
    )

    st.plotly_chart(fig_cf, width="stretch")

    with st.expander("View Cash Flow Data"):
        st.dataframe(cf_df, width="stretch")

    st.info(
        "Cash flows are discounted using the bond's "
        "nominal annual YTM and coupon frequency."
    )

# ==========================================
# TAB 2 — RISK ANALYTICS
# ==========================================

with tab2:
    st.header("Interest Rate Risk Analytics")

    r1, r2, r3, r4 = st.columns(4)

    r1.metric(
        "Macaulay Duration",
        f"{macaulay_duration:.2f} years",
    )

    r2.metric(
        "Modified Duration",
        f"{modified_duration:.2f}",
    )

    r3.metric("DV01", f"${dv01:.4f}")

    r4.metric("Convexity", f"{convexity:.2f}")

    st.divider()

    st.subheader("Understanding the Risk Measures")

    st.markdown(f"""
**Macaulay Duration**

The present-value-weighted average time until the
bond's cash flows are received.

Current value: **{macaulay_duration:.2f} years**

**Modified Duration**

Measures first-order percentage price sensitivity
to a change in yield.

A 100-basis-point yield increase implies an
approximate **{modified_duration:.2f}% price decline**
using duration alone.

**DV01**

The approximate dollar price sensitivity to a
one-basis-point yield movement.

Current DV01: **${dv01:.4f}**

**Convexity**

Captures the curvature of the bond price-yield
relationship and improves duration-based estimates
for larger yield changes.
""")

# ==========================================
# SCENARIO CALCULATION
# ==========================================

shocks = list(range(-200, 201, 10))
scenario_data = []

for shock in shocks:
    dy = shock / 10000
    new_yield = base_yield + dy

    exact = bond_price(
        face,
        coupon_decimal,
        new_yield,
        years,
        frequency,
    )

    duration_est = price * (
        1 - modified_duration * dy
    )

    convexity_est = price * (
        1
        - modified_duration * dy
        + 0.5 * convexity * dy**2
    )

    scenario_data.append({
        "Shock (bps)": shock,
        "Exact Repricing": exact,
        "Duration Only": duration_est,
        "Duration + Convexity": convexity_est,
    })

scenario_df = pd.DataFrame(scenario_data)

# ==========================================
# TAB 3 — YIELD SENSITIVITY
# ==========================================

with tab3:
    st.header("Yield Sensitivity Analysis")

    st.caption(
        "Exact bond repricing compared with first-order "
        "and second-order risk approximations."
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=scenario_df["Shock (bps)"],
        y=scenario_df["Exact Repricing"],
        name="Exact Repricing",
        mode="lines",
        line=dict(color="#38BDF8", width=3),
    ))

    fig.add_trace(go.Scatter(
        x=scenario_df["Shock (bps)"],
        y=scenario_df["Duration Only"],
        name="Duration Only",
        mode="lines",
        line=dict(
            color="#F59E0B",
            width=2,
            dash="dash",
        ),
    ))

    fig.add_trace(go.Scatter(
        x=scenario_df["Shock (bps)"],
        y=scenario_df["Duration + Convexity"],
        name="Duration + Convexity",
        mode="lines",
        line=dict(
            color="#34D399",
            width=2,
            dash="dot",
        ),
    ))

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="#64748B",
    )

    fig.update_layout(
        title="Bond Price vs Yield Shock",
        xaxis_title="Yield Shock (bps)",
        yaxis_title="Bond Price ($)",
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        hovermode="x unified",
        height=500,
        legend=dict(orientation="h", y=1.12),
    )

    st.plotly_chart(fig, width="stretch")

    with st.expander("View Scenario Data"):
        st.dataframe(scenario_df, width="stretch")

# ==========================================
# TAB 4 — RATE SHOCK SIMULATOR
# ==========================================

with tab4:
    st.header("Interest Rate Shock Simulator")

    custom_shock = st.slider(
        "Yield Shock (Basis Points)",
        min_value=-200,
        max_value=200,
        value=100,
        step=25,
    )

    dy = custom_shock / 10000

    shocked_price = bond_price(
        face,
        coupon_decimal,
        base_yield + dy,
        years,
        frequency,
    )

    duration_estimate = price * (
        1 - modified_duration * dy
    )

    convexity_estimate = price * (
        1
        - modified_duration * dy
        + 0.5 * convexity * dy**2
    )

    actual_change = shocked_price - price
    approximation_error = abs(
        shocked_price - convexity_estimate
    )

    s1, s2, s3 = st.columns(3)

    s1.metric(
        "Exact Shocked Price",
        f"${shocked_price:,.2f}",
        delta=f"${actual_change:,.2f}",
    )

    s2.metric(
        "Duration + Convexity",
        f"${convexity_estimate:,.2f}",
    )

    s3.metric(
        "Approximation Error",
        f"${approximation_error:,.4f}",
    )

    st.divider()

    st.subheader("Scenario Comparison")

    comparison = pd.DataFrame({
        "Method": [
            "Original Price",
            "Exact Repricing",
            "Duration Only",
            "Duration + Convexity",
        ],
        "Bond Price": [
            price,
            shocked_price,
            duration_estimate,
            convexity_estimate,
        ],
    })

    st.bar_chart(
        comparison.set_index("Method"),
        color="#38BDF8",
    )

    st.caption(
        "This simulator assumes a change in the bond's "
        "yield to maturity, not a full yield-curve shift."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "RatesLab | Developed by Ritwik Tarneja | "
    "MSc Finance, National University of Singapore"
)

st.caption(
    "Educational analytics tool. Assumes regular "
    "fixed coupon payments and settlement on a "
    "coupon date. Excludes accrued interest, "
    "credit events, transaction costs and options."
)

# ==========================================
# TAB 5 — GLOBAL YIELD CURVES
# ==========================================

with tab5:
    st.header("Global Yield Curve Analytics")

    st.caption(
        "Official US Treasury and ECB government "
        "bond yield-curve observations."
    )

    with st.spinner("Loading market data..."):
        market_curves = load_market_curves()

    market = st.radio(
        "Select Market",
        ["USD", "EUR"],
        horizontal=True,
    )

    observation_date, curve = market_curves[market]

    st.caption(
        f"Observation date: {observation_date}"
    )

    if market == "USD":
        st.caption("Source: US Treasury — nominal par yields")
    else:
        st.caption(
            "Source: ECB — AAA euro-area government "
            "bond par yield curve"
        )

    tenors = sorted(curve)
    yields = [curve[t] for t in tenors]

    fig_curve = go.Figure()

    fig_curve.add_trace(go.Scatter(
        x=tenors,
        y=yields,
        mode="lines+markers",
        name=f"{market} Yield Curve",
        line=dict(color="#38BDF8", width=3),
        marker=dict(size=8),
    ))

    fig_curve.update_layout(
        title=f"{market} Government Bond Yield Curve",
        xaxis_title="Maturity (Years)",
        yaxis_title="Yield (%)",
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        height=450,
    )

    st.plotly_chart(fig_curve, width="stretch")

    st.subheader("Curve Spreads")

    s1, s2 = st.columns(2)

    s1.metric(
        "2s10s Spread",
        f"{curve_spread(curve, 2, 10):+.1f} bps",
    )

    s2.metric(
        "5s30s Spread",
        f"{curve_spread(curve, 5, 30):+.1f} bps",
    )

    st.divider()
    st.subheader("Curve Scenario Analysis")

    scenario_type = st.selectbox(
        "Scenario",
        ["Parallel Shift", "Steepener", "Flattener"],
    )

    if scenario_type == "Parallel Shift":
        shock = st.slider(
            "Parallel Shift (bps)",
            -200, 200, 50, 25,
        )

        shifted_curve = parallel_shift(curve, shock)

    elif scenario_type == "Steepener":
        shifted_curve = twist_curve(
            curve,
            short_shock_bps=-25,
            long_shock_bps=25,
        )

    else:
        shifted_curve = twist_curve(
            curve,
            short_shock_bps=25,
            long_shock_bps=-25,
        )

    fig_scenario = go.Figure()

    for label, data, color in [
        ("Original Curve", curve, "#38BDF8"),
        ("Scenario Curve", shifted_curve, "#F59E0B"),
    ]:
        x = sorted(data)

        fig_scenario.add_trace(go.Scatter(
            x=x,
            y=[data[t] for t in x],
            name=label,
            mode="lines+markers",
            line=dict(color=color, width=3),
        ))

    fig_scenario.update_layout(
        title="Yield Curve Scenario Comparison",
        xaxis_title="Maturity (Years)",
        yaxis_title="Yield (%)",
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        height=450,
    )

    st.plotly_chart(fig_scenario, width="stretch")

    st.caption(
        "Scenario shocks are hypothetical. "
        "USD and EUR benchmark curves have "
        "different underlying methodologies."
    )
