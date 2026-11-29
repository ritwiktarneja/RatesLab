import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from rateslab.bonds import bond_price

# Page configuration
st.set_page_config(
    page_title="RatesLab | Fixed Income Analytics",
    page_icon="📈",
    layout="wide"
)

# Header
st.title("RatesLab")
st.subheader("Fixed-Income Analytics Dashboard")
st.caption("Developed by Ritwik Tarneja")

st.divider()

# Sidebar
st.sidebar.header("Bond Parameters")

face = st.sidebar.number_input(
    "Face Value ($)",
    min_value=100.0,
    value=1000.0,
    step=100.0
)

coupon = st.sidebar.slider(
    "Annual Coupon Rate (%)",
    min_value=0.0,
    max_value=15.0,
    value=5.0,
    step=0.25
)

ytm = st.sidebar.slider(
    "Yield to Maturity (%)",
    min_value=0.0,
    max_value=15.0,
    value=6.0,
    step=0.25
)

years = st.sidebar.slider(
    "Years to Maturity",
    min_value=1,
    max_value=30,
    value=5
)

frequency = st.sidebar.selectbox(
    "Coupon Frequency",
    options=[1, 2, 4],
    index=1
)

# Calculate bond price
price = bond_price(
    face_value=face,
    coupon_rate=coupon / 100,
    ytm=ytm / 100,
    years=years,
    frequency=frequency
)

# Display results
st.header("Bond Valuation")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Bond Price",
        f"${price:,.2f}"
    )

with col2:
    st.metric(
        "Price (% of Par)",
        f"{price / face * 100:.2f}%"
    )

with col3:
    if price > face + 0.005:
        status = "Premium"
    elif price < face - 0.005:
        status = "Discount"
    else:
        status = "At Par"

    st.metric("Bond Status", status)

st.divider()

# Risk Analytics
from rateslab.bonds import bond_risk

risk = bond_risk(
    face_value=face,
    coupon_rate=coupon / 100,
    ytm=ytm / 100,
    years=years,
    frequency=frequency
)

st.header("Interest Rate Risk Analytics")

r1, r2, r3, r4 = st.columns(4)

r1.metric(
    "Macaulay Duration",
    f"{risk['macaulay_duration']:.2f} years"
)

r2.metric(
    "Modified Duration",
    f"{risk['modified_duration']:.2f}"
)

r3.metric(
    "DV01",
    f"${risk['dv01']:.4f}"
)

r4.metric(
    "Convexity",
    f"{risk['convexity']:.2f}"
)

st.divider()

# Interpretation
st.header("Market Interpretation")

if status == "Premium":
    st.success(
        "The bond trades above par because its coupon "
        "rate exceeds the market yield."
    )
elif status == "Discount":
    st.warning(
        "The bond trades below par because its coupon "
        "rate is lower than the market yield."
    )
else:
    st.info(
        "The bond trades at par because its coupon "
        "rate equals the market yield."
    )

st.caption(
    "Model assumptions: Fixed coupon payments, "
    "settlement on a coupon date, no accrued interest, "
    "and constant yield to maturity."
)


# ==========================================
# YIELD SENSITIVITY & RATE SHOCK SIMULATOR
# ==========================================

st.divider()
st.header("Yield Sensitivity & Rate Shock Simulator")

st.caption(
    "Compare exact bond repricing against duration "
    "and duration-convexity approximations."
)

# Current yield and risk measures
base_yield = ytm / 100
modified_duration = risk["modified_duration"]
convexity = risk["convexity"]

# Generate yield scenarios around current YTM
yield_shocks_bps = list(range(-200, 201, 10))

scenario_data = []

for shock_bps in yield_shocks_bps:
    delta_y = shock_bps / 10000
    scenario_yield = base_yield + delta_y

    # Exact repricing
    exact_price = bond_price(
        face_value=face,
        coupon_rate=coupon / 100,
        ytm=scenario_yield,
        years=years,
        frequency=frequency
    )

    # First-order duration approximation
    duration_price = price * (
        1 - modified_duration * delta_y
    )

    # Second-order duration-convexity approximation
    convexity_price = price * (
        1
        - modified_duration * delta_y
        + 0.5 * convexity * delta_y**2
    )

    scenario_data.append({
        "Shock (bps)": shock_bps,
        "Yield (%)": scenario_yield * 100,
        "Exact Price": exact_price,
        "Duration Approximation": duration_price,
        "Duration + Convexity": convexity_price
    })

df = pd.DataFrame(scenario_data)

# Interactive chart
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=df["Shock (bps)"],
    y=df["Exact Price"],
    mode="lines",
    name="Exact Repricing",
    line=dict(width=3)
))

fig.add_trace(go.Scatter(
    x=df["Shock (bps)"],
    y=df["Duration Approximation"],
    mode="lines",
    name="Duration Only",
    line=dict(dash="dash")
))

fig.add_trace(go.Scatter(
    x=df["Shock (bps)"],
    y=df["Duration + Convexity"],
    mode="lines",
    name="Duration + Convexity",
    line=dict(dash="dot")
))

fig.update_layout(
    title="Bond Price Sensitivity to Yield Changes",
    xaxis_title="Yield Shock (Basis Points)",
    yaxis_title="Bond Price ($)",
    hovermode="x unified",
    height=500,
    template="plotly_dark"
)

st.plotly_chart(fig, width="stretch")

# ==========================================
# CUSTOM RATE SHOCK
# ==========================================

st.subheader("Custom Interest Rate Shock")

custom_shock = st.slider(
    "Select Yield Shock (bps)",
    min_value=-200,
    max_value=200,
    value=100,
    step=25
)

delta_y = custom_shock / 10000

shocked_price = bond_price(
    face_value=face,
    coupon_rate=coupon / 100,
    ytm=base_yield + delta_y,
    years=years,
    frequency=frequency
)

estimated_price = price * (
    1
    - modified_duration * delta_y
    + 0.5 * convexity * delta_y**2
)

actual_change = shocked_price - price
estimated_change = estimated_price - price

c1, c2, c3 = st.columns(3)

c1.metric(
    "Exact Shocked Price",
    f"${shocked_price:,.2f}",
    delta=f"${actual_change:,.2f}"
)

c2.metric(
    "Duration + Convexity Estimate",
    f"${estimated_price:,.2f}",
    delta=f"${estimated_change:,.2f}"
)

c3.metric(
    "Approximation Error",
    f"${abs(shocked_price - estimated_price):,.4f}"
)

st.caption(
    "Parallel shifts in the bond's YTM are assumed. "
    "The model excludes credit spread changes, "
    "accrued interest and embedded options."
)
