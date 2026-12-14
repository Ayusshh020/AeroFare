from pathlib import Path

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="AeroFare — Flight Fare Estimator",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Reference-matched AeroFare styling
st.markdown(
    """
    <style>
        [data-testid="stHeader"] {
            background: transparent;
            height: 0.4rem;
            min-height: 0;
        }
        .block-container {
            padding-top: 0.55rem;
            padding-bottom: 1.5rem;
            padding-left: 1.75rem;
            padding-right: 1.75rem;
            max-width: 100%;
        }
        @media (max-width: 768px) {
            .block-container {
                padding-left: 0.9rem;
                padding-right: 0.9rem;
            }
        }
        .aerofare-header {
            position: relative;
            overflow: hidden;
            background: linear-gradient(115deg, #0D2E59 0%, #13447E 55%, #1B59A1 100%);
            border-radius: 10px;
            padding: 0 1.4rem;
            min-height: 66px;
            margin-bottom: 0.85rem;
            box-shadow: 0 2px 8px rgba(13, 46, 89, 0.16);
            display: flex;
            align-items: center;
        }
        .header-wave {
            position: absolute;
            right: 0;
            top: 0;
            height: 100%;
            width: 55%;
            pointer-events: none;
        }
        .header-content {
            position: relative;
            z-index: 1;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.45rem 0.9rem;
        }
        .brand-logo-box {
            width: 36px;
            height: 36px;
            border-radius: 9px;
            background-color: #2563EB;
            border: 1px solid rgba(255, 255, 255, 0.28);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }
        .brand-name {
            color: #FFFFFF;
            font-size: 1.4rem;
            font-weight: 800;
            letter-spacing: -0.015em;
            margin: 0;
            line-height: 1.1;
        }
        .brand-divider {
            width: 1px;
            height: 20px;
            background-color: rgba(255, 255, 255, 0.32);
        }
        .brand-tagline {
            color: #DCEBFF;
            font-size: 0.95rem;
            font-weight: 500;
            margin: 0;
        }
        .section-heading {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            color: #0F172A;
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0 0 0.7rem 0;
        }
        .input-label {
            display: flex;
            align-items: center;
            gap: 0.42rem;
            color: #1E293B;
            font-size: 0.87rem;
            font-weight: 600;
            margin-bottom: 0.3rem;
        }
        .fare-estimate-card {
            background: linear-gradient(180deg, #F3F7FE 0%, #F9FBFF 100%);
            border: 1px solid #DCE7F7;
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            margin-bottom: 0.85rem;
        }
        .fare-card-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #0F172A;
            font-size: 1.08rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }
        .fare-hero-price {
            color: #0D2E59;
            font-size: clamp(2.25rem, 3.2vw, 2.85rem);
            font-weight: 800;
            line-height: 1.1;
            margin: 0.1rem 0 0.85rem 0;
        }
        .pill-group {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }
        .info-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            background-color: #FFFFFF;
            border: 1px solid #DCE5F2;
            border-radius: 999px;
            padding: 0.28rem 0.72rem;
            color: #1E293B;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .insight-card {
            background-color: #EFFAF3;
            border: 1px solid #CBEAD7;
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
        }
        .insight-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #0F172A;
            font-size: 1.05rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }
        .insight-body {
            color: #1E3A2F;
            font-size: 0.92rem;
            line-height: 1.5;
            margin: 0;
        }
        .insight-highlight {
            color: #15803D;
            font-weight: 700;
        }
        .cmp-card {
            background-color: #FFFFFF;
            border: 1px solid #DCE5F2;
            border-radius: 12px;
            padding: 1rem 1.25rem;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
            height: 100%;
        }
        .cmp-card-selected {
            background: linear-gradient(180deg, #F3F8FF 0%, #FFFFFF 100%);
            border: 2px solid #2563EB;
            border-radius: 12px;
            padding: 0.95rem 1.25rem;
            box-shadow: 0 2px 10px rgba(37, 99, 235, 0.1);
            height: 100%;
        }
        .cmp-header {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            color: #475569;
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.45rem;
        }
        .cmp-price {
            color: #0D2E59;
            font-size: 1.65rem;
            font-weight: 800;
            line-height: 1.15;
            margin-bottom: 0.25rem;
        }
        .cmp-delta-red {
            color: #DC2626;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .cmp-delta-blue {
            color: #2563EB;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .cmp-delta-green {
            color: #15803D;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .footer-bar {
            margin-top: 1.15rem;
            padding-top: 0.55rem;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.4rem;
            color: #64748B;
            font-size: 0.82rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "flight_fare_model.pkl"

AIRLINES = ["IndiGo", "Air India", "SpiceJet"]
STOPS_OPTIONS = [0, 1, 2]
TIME_SLOTS = ["Morning", "Afternoon", "Evening", "Night"]

# Inline SVG Icons
ICON_PLANE_WHITE = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>'
ICON_PLANE_NAVY = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>'
ICON_PLANE_SM = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>'
ICON_AIRLINE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V7l8-4v18"/><path d="M19 21V11l-6-4"/><path d="M9 9v.01"/><path d="M9 12v.01"/><path d="M9 15v.01"/><path d="M9 18v.01"/></svg>'
ICON_STOPS = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>'
ICON_STOPS_SM = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>'
ICON_CLOCK = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
ICON_SUN_SM = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>'
ICON_CALENDAR = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>'
ICON_CALENDAR_BLUE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>'
ICON_CALENDAR_SM = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>'
ICON_TAG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="#13447E" stroke="#13447E" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1.5" fill="#FFFFFF"/></svg>'
ICON_BULB = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#15803D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>'
ICON_TRENDS = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><rect x="7" y="10" width="3" height="7" fill="#93C5FD" stroke="#13447E"/><rect x="12" y="6" width="3" height="11" fill="#3B82F6" stroke="#13447E"/><rect x="17" y="13" width="3" height="4" fill="#1D4ED8" stroke="#13447E"/></svg>'
ICON_SCALE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#13447E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/></svg>'
ICON_INFO = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'


@st.cache_resource
def load_model():
    """Load the serialized Scikit-Learn fare prediction pipeline."""
    return joblib.load(MODEL_PATH)


def predict_single_fare(pipeline, airline: str, stops: int, time_slot: str, days: int) -> float:
    """Predict a ticket fare in INR using the saved pipeline."""
    row = pd.DataFrame(
        [
            {
                "airline": airline,
                "stops": int(stops),
                "time_slot": time_slot,
                "days_before_departure": int(days),
            }
        ]
    )
    return float(pipeline.predict(row)[0])


def generate_fare_curve(pipeline, airline: str, stops: int, time_slot: str) -> pd.DataFrame:
    """Loop over days 1 to 60 to generate the predicted fare curve."""
    records = []
    for day in range(1, 61):
        fare = predict_single_fare(pipeline, airline, stops, time_slot, day)
        records.append(
            {
                "Days Before Departure": day,
                "Estimated Fare (₹)": round(fare, 2),
            }
        )
    return pd.DataFrame(records)


def format_stops(stops_val: int) -> str:
    """Return a readable stop label."""
    if stops_val == 0:
        return "0 (Non-stop)"
    if stops_val == 1:
        return "1 Stop"
    return "2 Stops"


def format_inr(amount: float) -> str:
    """Format an INR amount with comma grouping."""
    return f"₹{round(amount):,}"


def build_fare_trend_chart(curve_df: pd.DataFrame, selected_day: int, selected_fare: float, day1_fare: float, day60_fare: float) -> go.Figure:
    """Create a polished interactive Plotly fare curve matching the AeroFare theme."""
    x_vals = curve_df["Days Before Departure"].tolist()
    y_vals = curve_df["Estimated Fare (₹)"].tolist()

    fig = go.Figure()

    # Main trend line with soft blue shaded area
    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=y_vals,
            mode="lines",
            name="Predicted Fare",
            line=dict(color="#1D63D8", width=2.6),
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.09)",
            hovertemplate="Day %{x} before departure<br><b>Estimated Fare: ₹%{y:,.0f}</b><extra></extra>",
        )
    )

    # Highlighted marker points (Day 1, Selected Day, Day 60)
    marker_x = [1, 60]
    marker_y = [day1_fare, day60_fare]
    if selected_day not in (1, 60):
        marker_x.insert(1, selected_day)
        marker_y.insert(1, selected_fare)

    fig.add_trace(
        go.Scatter(
            x=marker_x,
            y=marker_y,
            mode="markers",
            showlegend=False,
            marker=dict(size=9, color="#1D63D8", line=dict(color="#FFFFFF", width=2)),
            hoverinfo="skip",
        )
    )

    # Vertical dashed guide for selected day
    fig.add_vline(
        x=selected_day,
        line_dash="dot",
        line_color="#CBD5E1",
        line_width=1.4,
    )

    # Callout annotations (prevent overlap when selected day is very close to 1 or 60)
    if selected_day > 6:
        fig.add_annotation(
            x=1,
            y=day1_fare,
            text=f"<b>Day 1:</b><br><b>{format_inr(day1_fare)}</b>",
            showarrow=False,
            xshift=22,
            yshift=26,
            bgcolor="#EEF4FF",
            bordercolor="#BFDBFE",
            borderwidth=1,
            borderpad=5,
            font=dict(color="#0D2E59", size=11),
        )

    fig.add_annotation(
        x=selected_day,
        y=selected_fare,
        text=f"<b>Day {selected_day}:</b><br><b>{format_inr(selected_fare)}</b>",
        showarrow=False,
        xshift=14 if selected_day <= 4 else (-14 if selected_day >= 56 else 0),
        yshift=30,
        bgcolor="#123B65",
        bordercolor="#123B65",
        borderwidth=1,
        borderpad=6,
        font=dict(color="#FFFFFF", size=11),
    )

    if selected_day < 54:
        fig.add_annotation(
            x=60,
            y=day60_fare,
            text=f"<b>Day 60:</b><br><b>{format_inr(day60_fare)}</b>",
            showarrow=False,
            xshift=-8,
            yshift=28,
            bgcolor="#EEF4FF",
            bordercolor="#BFDBFE",
            borderwidth=1,
            borderpad=5,
            font=dict(color="#0D2E59", size=11),
        )

    y_max = max(y_vals) * 1.24
    fig.update_layout(
        height=275,
        margin=dict(l=16, r=24, t=18, b=16),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        showlegend=False,
        hovermode="x unified",
        xaxis=dict(
            title=dict(text="Days Before Departure", font=dict(color="#334155", size=12)),
            tickmode="linear",
            tick0=0,
            dtick=5,
            range=[-1.5, 62.5],
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False,
            tickfont=dict(color="#475569", size=11),
        ),
        yaxis=dict(
            title=dict(text="Estimated Fare (₹)", font=dict(color="#334155", size=12)),
            range=[0, y_max],
            tickprefix="₹",
            tickformat=",",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=True,
            zerolinecolor="#CBD5E1",
            tickfont=dict(color="#475569", size=11),
        ),
    )
    return fig


# Synchronized state callbacks for Days Before Departure
if "days_before_departure" not in st.session_state:
    st.session_state.days_before_departure = 15
if "days_input" not in st.session_state:
    st.session_state.days_input = st.session_state.days_before_departure
if "days_slider" not in st.session_state:
    st.session_state.days_slider = st.session_state.days_before_departure


def sync_from_input():
    """Keep slider and shared state in sync when numeric input changes."""
    val = int(st.session_state.days_input)
    st.session_state.days_before_departure = val
    st.session_state.days_slider = val


def sync_from_slider():
    """Keep numeric input and shared state in sync when slider changes."""
    val = int(st.session_state.days_slider)
    st.session_state.days_before_departure = val
    st.session_state.days_input = val


# A. Gradient Header Bar
st.markdown(
    f"""
    <div class="aerofare-header">
        <svg class="header-wave" viewBox="0 0 600 100" preserveAspectRatio="none" aria-hidden="true">
            <path d="M0,70 C180,10 340,110 600,20 L600,100 L0,100 Z" fill="rgba(255,255,255,0.06)"/>
            <path d="M120,100 C280,25 430,85 600,5 L600,100 Z" fill="rgba(255,255,255,0.05)"/>
        </svg>
        <div class="header-content">
            <div class="brand-logo-box" aria-hidden="true">{ICON_PLANE_WHITE}</div>
            <h1 class="brand-name">AeroFare</h1>
            <div class="brand-divider"></div>
            <p class="brand-tagline">Predict fares. Travel smarter.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not MODEL_PATH.exists():
    st.error("Saved fare model (`flight_fare_model.pkl`) was not found.")
    st.stop()

pipeline = load_model()

# B. Flight Search Panel
with st.container(border=True):
    st.markdown(
        f'<div class="section-heading">{ICON_PLANE_NAVY}<span>Find Your Estimated Flight Fare</span></div>',
        unsafe_allow_html=True,
    )
    col_air, col_stop, col_slot, col_days = st.columns([1.1, 1.1, 1.1, 1.25], gap="medium")

    with col_air:
        st.markdown(f'<div class="input-label">{ICON_AIRLINE}<span>Airline</span></div>', unsafe_allow_html=True)
        airline = st.selectbox("Airline", AIRLINES, index=0, label_visibility="collapsed")
    with col_stop:
        st.markdown(f'<div class="input-label">{ICON_STOPS}<span>Number of Stops</span></div>', unsafe_allow_html=True)
        stops = st.selectbox("Number of Stops", STOPS_OPTIONS, index=0, format_func=format_stops, label_visibility="collapsed")
    with col_slot:
        st.markdown(f'<div class="input-label">{ICON_CLOCK}<span>Departure Time Slot</span></div>', unsafe_allow_html=True)
        time_slot = st.selectbox("Departure Time Slot", TIME_SLOTS, index=0, label_visibility="collapsed")
    with col_days:
        st.markdown(f'<div class="input-label">{ICON_CALENDAR}<span>Days Before Departure</span></div>', unsafe_allow_html=True)
        st.number_input(
            "Days Before Departure",
            min_value=1,
            max_value=60,
            step=1,
            key="days_input",
            on_change=sync_from_input,
            label_visibility="collapsed",
        )
        st.slider(
            "Days Before Departure Slider",
            min_value=1,
            max_value=60,
            step=1,
            key="days_slider",
            on_change=sync_from_slider,
            label_visibility="collapsed",
        )

days_before_departure = int(st.session_state.days_before_departure)

# Dynamic model predictions
estimated_fare = predict_single_fare(pipeline, airline, stops, time_slot, days_before_departure)
fare_day_1 = predict_single_fare(pipeline, airline, stops, time_slot, 1)
fare_day_60 = predict_single_fare(pipeline, airline, stops, time_slot, 60)

# C. Fare Estimate + Booking Insight (Left) & D. Interactive Fare Trend Chart (Right)
col_left, col_right = st.columns([1.0, 1.78], gap="medium")

with col_left:
    st.markdown(
        f"""
        <div class="fare-estimate-card">
            <div class="fare-card-header">{ICON_TAG}<span>Estimated Flight Fare</span></div>
            <div class="fare-hero-price">{format_inr(estimated_fare)}</div>
            <div class="pill-group">
                <span class="info-pill">{ICON_PLANE_SM}<span>{airline}</span></span>
                <span class="info-pill">{ICON_STOPS_SM}<span>{format_stops(stops)}</span></span>
                <span class="info-pill">{ICON_SUN_SM}<span>{time_slot}</span></span>
                <span class="info-pill">{ICON_CALENDAR_SM}<span>{days_before_departure} Day(s) Out</span></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if days_before_departure == 60:
        insight_html = (
            f'You are at the earliest 60-day booking window (<span class="insight-highlight">{format_inr(fare_day_60)}</span>), '
            f'while waiting until 1 day out adds <span class="insight-highlight">{format_inr(fare_day_1 - fare_day_60)}</span>.'
        )
    elif days_before_departure == 1:
        insight_html = (
            f'Last-minute 1-day bookings carry the highest fare (<span class="insight-highlight">{format_inr(fare_day_1)}</span>); '
            f'booking 60 days ahead lowers it by <span class="insight-highlight">{format_inr(fare_day_1 - fare_day_60)}</span>.'
        )
    else:
        insight_html = (
            f'Booking at 60 days ahead lowers this fare by <span class="insight-highlight">{format_inr(estimated_fare - fare_day_60)}</span> '
            f'<span class="insight-highlight">(to {format_inr(fare_day_60)})</span>, whereas waiting until 1 day out adds '
            f'<span class="insight-highlight">{format_inr(fare_day_1 - estimated_fare)}</span>.'
        )

    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-header">{ICON_BULB}<span>Booking Window Insight</span></div>
            <p class="insight-body">{insight_html}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_right:
    with st.container(border=True):
        st.markdown(
            f'<div class="section-heading" style="margin-bottom:0.15rem;">{ICON_TRENDS}<span>Flight Fare Trends</span></div>',
            unsafe_allow_html=True,
        )
        st.caption(
            f"60-day fare curve for {airline} ({format_stops(stops)}, {time_slot}). Fares rise as the departure date approaches."
        )
        curve_df = generate_fare_curve(pipeline, airline, stops, time_slot)
        trend_fig = build_fare_trend_chart(curve_df, days_before_departure, estimated_fare, fare_day_1, fare_day_60)
        st.plotly_chart(trend_fig, width="stretch", config={"displayModeBar": False})

# E. Fare Comparison Section
st.markdown(
    f'<div class="section-heading" style="margin-top:0.55rem; margin-bottom:0.55rem;">{ICON_SCALE}<span>Fare Comparison</span></div>',
    unsafe_allow_html=True,
)
cmp1, cmp2, cmp3 = st.columns(3, gap="medium")

with cmp1:
    is_day1 = days_before_departure == 1
    card_cls_1 = "cmp-card-selected" if is_day1 else "cmp-card"
    icon_1 = ICON_CALENDAR_BLUE if is_day1 else ICON_CALENDAR
    delta_1 = (
        '<div class="cmp-delta-blue">Your current itinerary</div>'
        if is_day1
        else f'<div class="cmp-delta-red">+{format_inr(fare_day_1 - estimated_fare)} vs Day {days_before_departure}</div>'
    )
    st.markdown(
        f"""
        <div class="{card_cls_1}">
            <div class="cmp-header">{icon_1}<span>1 Day Before Departure</span></div>
            <div class="cmp-price">{format_inr(fare_day_1)}</div>
            {delta_1}
        </div>
        """,
        unsafe_allow_html=True,
    )

with cmp2:
    day_word = "Day" if days_before_departure == 1 else "Days"
    st.markdown(
        f"""
        <div class="cmp-card-selected">
            <div class="cmp-header">{ICON_CALENDAR_BLUE}<span>Selected ({days_before_departure} {day_word} Before)</span></div>
            <div class="cmp-price">{format_inr(estimated_fare)}</div>
            <div class="cmp-delta-blue">Your current itinerary</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with cmp3:
    is_day60 = days_before_departure == 60
    card_cls_3 = "cmp-card-selected" if is_day60 else "cmp-card"
    icon_3 = ICON_CALENDAR_BLUE if is_day60 else ICON_CALENDAR
    delta_3 = (
        '<div class="cmp-delta-green">Your current itinerary (lowest)</div>'
        if is_day60
        else f'<div class="cmp-delta-green">-{format_inr(estimated_fare - fare_day_60)} lower than Day {days_before_departure}</div>'
    )
    st.markdown(
        f"""
        <div class="{card_cls_3}">
            <div class="cmp-header">{icon_3}<span>60 Days Before Departure</span></div>
            <div class="cmp-price">{format_inr(fare_day_60)}</div>
            {delta_3}
        </div>
        """,
        unsafe_allow_html=True,
    )

# F. Minimal Footer
st.markdown(
    f"""
    <div class="footer-bar">
        {ICON_INFO}
        <span>Fare estimates use simulated data and may differ from actual airline prices.</span>
    </div>
    """,
    unsafe_allow_html=True,
)
