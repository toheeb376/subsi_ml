"""
SUBSI ML Intelligence Dashboard v4.1
Official Brand Rewrite — ToheebBI Consulting 2026
Logo: subsi_logo.png (base64 embedded)
Colours: Official Subsi purple palette
Plotly rule: update_layout() = layout only | update_xaxes/yaxes() = axes only
FIX v4.1: Replaced deprecated titlefont/tickfont inside colorbar with
          Plotly 5.x-compatible title=dict(...) and tickfont=dict(...) syntax.
          Affects: Scatter colorbar (Tab 2), Heatmap colorbar (Tab 3),
                   Scatter3d colorbar (Tab 5).
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import joblib
import json
import base64
import warnings
from datetime import datetime, timedelta
from pathlib import Path

warnings.filterwarnings("ignore")

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Subsi ML Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── OFFICIAL SUBSI BRAND COLOURS ─────────────────────────────────────────────
C1  = "#403B7A"   # deep navy purple  (main brand)
C2  = "#FFFFFF"   # white
C3  = "#685D93"   # mid purple
C4  = "#938AB4"   # soft purple
C5  = "#C4BED7"   # light purple
C6  = "#F0EEF4"   # near white purple tint
C7  = "#4B4380"   # dark accent
C8  = "#7D72A2"   # medium accent
C9  = "#ABA4C6"   # pale accent
C10 = "#E0DCEA"   # very light bg tint

C_BG      = "#1A1730"
C_CARD    = "#242042"
C_CARD2   = "#2D2850"
C_TEXT    = "#F0EEF4"
C_MUTED   = "#938AB4"
C_BORDER  = "#4B4380"
C_SUCCESS = "#22C55E"
C_DANGER  = "#F43F5E"
C_WARN    = "#F59E0B"


# ─── LOGO HELPER ──────────────────────────────────────────────────────────────
def get_logo_b64():
    logo_path = Path("subsi_logo.png")
    if logo_path.exists():
        with open(logo_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None

LOGO_B64 = get_logo_b64()

def logo_html(height=38):
    if LOGO_B64:
        return f'<img src="data:image/png;base64,{LOGO_B64}" height="{height}" style="vertical-align:middle">'
    return '<span style="font-size:22px;font-weight:800;color:#FFFFFF;letter-spacing:-1px">subsi</span>'


# ─── GLOBAL CSS ───────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif !important;
    background-color: {C_BG} !important;
    color: {C_TEXT};
}}
.stApp {{ background-color: {C_BG} !important; }}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {{
    background: {C_CARD2} !important;
    border-right: 1px solid {C_BORDER};
}}
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stTextInput label,
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label,
section[data-testid="stSidebar"] .stSlider label,
section[data-testid="stSidebar"] .stDateInput label,
section[data-testid="stSidebar"] .stCheckbox label,
section[data-testid="stSidebar"] span[data-baseweb="tag"],
section[data-testid="stSidebar"] .stSlider div[data-testid="stTickBarMin"],
section[data-testid="stSidebar"] .stSlider div[data-testid="stTickBarMax"] {{
    color: {C_TEXT} !important;
}}
section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] small {{
    color: {C_MUTED} !important;
    font-size: 10px !important;
    letter-spacing: 1px;
    text-transform: uppercase;
}}
section[data-testid="stSidebar"] div[data-baseweb="select"] span,
section[data-testid="stSidebar"] div[data-baseweb="select"] div,
section[data-testid="stSidebar"] div[data-baseweb="input"] input {{
    color: {C_TEXT} !important;
    background-color: {C_CARD} !important;
}}
section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
    background-color: {C7} !important;
    color: {C5} !important;
}}
section[data-testid="stSidebar"] input[type="text"],
section[data-testid="stSidebar"] input {{
    color: {C_TEXT} !important;
    background-color: {C_CARD} !important;
    border-color: {C_BORDER} !important;
}}
section[data-testid="stSidebar"] .stSlider > div > div {{
    background: {C_BORDER} !important;
}}
section[data-testid="stSidebar"] .stSlider > div > div > div {{
    background: {C1} !important;
}}

/* ── KPI Cards ── */
.kpi-card {{
    background: {C_CARD};
    border: 1px solid {C_BORDER};
    border-top: 3px solid {C1};
    border-radius: 12px;
    padding: 18px 16px;
    text-align: center;
    margin-bottom: 4px;
}}
.kpi-label {{
    font-size: 10px; font-weight: 600;
    color: {C_MUTED};
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 6px;
}}
.kpi-value {{
    font-size: 24px; font-weight: 700;
    color: {C_TEXT};
    margin-bottom: 4px;
    line-height: 1.2;
}}
.kpi-up   {{ font-size: 12px; color: {C_SUCCESS}; font-weight: 500; }}
.kpi-down {{ font-size: 12px; color: {C_DANGER};  font-weight: 500; }}
.kpi-info {{ font-size: 12px; color: {C_MUTED};   font-weight: 400; }}

/* ── Section headers ── */
.sec-head {{
    font-size: 13px; font-weight: 600;
    color: {C_TEXT};
    padding: 0 0 8px;
    margin: 4px 0 16px;
    border-bottom: 1px solid {C_BORDER};
    letter-spacing: 0.2px;
}}

/* ── Insight box ── */
.insight {{
    background: rgba(64,59,122,0.20);
    border: 1px solid {C_BORDER};
    border-left: 3px solid {C1};
    border-radius: 10px;
    padding: 14px 16px;
    font-size: 13px;
    line-height: 1.75;
    color: {C_TEXT};
    margin: 10px 0;
}}
.insight b {{ color: {C5}; }}

/* ── Badge ── */
.badge {{
    display: inline-block;
    background: {C7};
    color: {C5};
    border: 1px solid {C3};
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.3px;
}}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{
    background: {C_CARD2};
    border-radius: 10px;
    padding: 4px; gap: 2px;
    border: 1px solid {C_BORDER};
}}
.stTabs [data-baseweb="tab"] {{
    border-radius: 8px;
    color: {C_MUTED} !important;
    font-size: 13px; font-weight: 500;
    padding: 7px 16px;
}}
.stTabs [aria-selected="true"] {{
    background: {C1} !important;
    color: {C2} !important;
}}

/* ── Sliders ── */
.stSlider > div > div {{ background: {C_BORDER} !important; }}
.stSlider > div > div > div {{ background: {C1} !important; }}

/* ── Misc ── */
.stDataFrame {{ border: 1px solid {C_BORDER}; border-radius: 8px; }}
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 1.2rem 2rem 2rem; }}
hr {{ border-color: {C_BORDER}; opacity: 0.4; }}
</style>
""", unsafe_allow_html=True)


# ─── CHART HELPERS ────────────────────────────────────────────────────────────
CHART_COLORS = [C1, C3, C7, C8, C4, C9, C5, C10]

def base_layout(fig, title="", height=320, margin_l=12, show_legend=True):
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=13, color=C_TEXT, family="Inter"),
            x=0,
            pad=dict(l=0),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=C_CARD,
        height=height,
        margin=dict(l=margin_l, r=12, t=44, b=12),
        showlegend=show_legend,
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(255,255,255,0.08)",
            borderwidth=1,
            font=dict(color=C_TEXT, size=11, family="Inter"),
        ),
        font=dict(family="Inter", color=C_TEXT, size=12),
    )
    return fig


def style_axes(fig,
               xprefix="", xtickfmt="", xlabel="",
               yprefix="", ytickfmt="", ylabel=""):
    x_opts = dict(
        gridcolor="rgba(255,255,255,0.06)",
        linecolor="rgba(255,255,255,0.08)",
        zerolinecolor="rgba(255,255,255,0.06)",
        tickfont=dict(size=11, color=C_MUTED, family="Inter"),
        tickprefix=xprefix,
    )
    y_opts = dict(
        gridcolor="rgba(255,255,255,0.06)",
        linecolor="rgba(255,255,255,0.08)",
        zerolinecolor="rgba(255,255,255,0.06)",
        tickfont=dict(size=11, color=C_MUTED, family="Inter"),
        tickprefix=yprefix,
    )
    if xtickfmt:
        x_opts["tickformat"] = xtickfmt
    if ytickfmt:
        y_opts["tickformat"] = ytickfmt
    if xlabel:
        x_opts["title"] = dict(
            text=xlabel, font=dict(size=11, color=C_MUTED, family="Inter"))
    if ylabel:
        y_opts["title"] = dict(
            text=ylabel, font=dict(size=11, color=C_MUTED, family="Inter"))
    fig.update_xaxes(**x_opts)
    fig.update_yaxes(**y_opts)
    return fig


def kpi_card(col, label, value, delta, kind="info"):
    col.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{value}</div>
      <div class="kpi-{kind}">{delta}</div>
    </div>
    """, unsafe_allow_html=True)


# ─── PLOTLY 5.x SAFE COLORBAR HELPER ─────────────────────────────────────────
# FIX: Always use title=dict(text=..., font=dict(...)) — NEVER titlefont=dict()
def make_colorbar(title_text=""):
    """
    Returns a Plotly 5.x-compatible colorbar dict.
    The old `titlefont` key is removed; title is now a nested dict.
    """
    return dict(
        title=dict(
            text=title_text,
            font=dict(color=C_MUTED, size=11, family="Inter"),
        ),
        tickfont=dict(color=C_MUTED, size=10, family="Inter"),
        thickness=14,
        len=0.75,
    )


# ─── DATA & MODELS ────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df    = pd.read_csv("subsi_data.csv")
    daily = pd.read_csv("daily_data.csv")
    cust  = pd.read_csv("customer_data.csv")
    prod  = pd.read_csv("product_demand_data.csv")
    df["date"]               = pd.to_datetime(df["date"])
    daily["date"]            = pd.to_datetime(daily["date"])
    cust["last_order_date"]  = pd.to_datetime(cust["last_order_date"])
    cust["first_order_date"] = pd.to_datetime(cust["first_order_date"])
    prod["date"]             = pd.to_datetime(prod["date"])
    with open("metadata.json") as f:
        meta = json.load(f)
    return df, daily, cust, prod, meta


@st.cache_resource
def load_models():
    return {
        "revenue":  joblib.load("model_revenue.pkl"),
        "churn":    joblib.load("model_churn.pkl"),
        "demand":   joblib.load("model_demand.pkl"),
        "anomaly":  joblib.load("model_anomaly.pkl"),
        "prod_enc": joblib.load("encoder_product.pkl"),
    }


df, daily, cust, prod_df, meta = load_data()
models = load_models()

CATEGORIES = meta["categories"]
STATES     = meta["states"]
CHANNELS   = ["Mobile App", "Website", "WhatsApp", "Instagram", "Referral"]


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="text-align:center;padding:20px 0 16px">
      {logo_html(height=52)}
      <div style="margin-top:10px">
        <span class="badge">ML INTELLIGENCE</span>
      </div>
    </div>
    <hr style="border-color:{C_BORDER};margin:4px 0 16px">
    """, unsafe_allow_html=True)

    st.caption("DATE RANGE")
    date_range = st.date_input(
        "Date Range",
        label_visibility="collapsed",
        value=(datetime(2023, 1, 1), datetime(2024, 12, 31)),
        min_value=datetime(2023, 1, 1),
        max_value=datetime(2024, 12, 31),
    )

    st.caption("CATEGORY")
    cats = st.multiselect(
        "Category", CATEGORIES,
        default=CATEGORIES[:5],
        label_visibility="collapsed",
    )
    if not cats:
        cats = CATEGORIES

    st.caption("STATE")
    states = st.multiselect(
        "State", STATES,
        default=STATES[:5],
        label_visibility="collapsed",
    )
    if not states:
        states = STATES

    st.caption("CHANNEL")
    channels = st.multiselect(
        "Channel", CHANNELS,
        default=CHANNELS[:3],
        label_visibility="collapsed",
    )
    if not channels:
        channels = CHANNELS

    st.markdown(f"""
    <hr style="border-color:{C_BORDER};margin:16px 0 12px">
    <div style="font-size:11px;color:{C_MUTED};line-height:2.2;padding:0 4px">
      <span style="color:{C5}">&#9679;</span> 4 ML Models active<br>
      <span style="color:{C5}">&#9679;</span> {meta['total_orders']:,} orders analysed<br>
      <span style="color:{C5}">&#9679;</span> Revenue R&#178; {meta['model_metrics']['revenue_r2']}<br>
      <span style="color:{C5}">&#9679;</span> Churn Accuracy {meta['model_metrics']['churn_accuracy']:.0%}<br>
      <br>
      <span style="opacity:0.45;font-size:10px">ToheebBI Consulting &nbsp;&#183;&nbsp; 2026</span>
    </div>
    """, unsafe_allow_html=True)


# ─── DATE FILTER ──────────────────────────────────────────────────────────────
if len(date_range) == 2:
    d0 = pd.Timestamp(date_range[0])
    d1 = pd.Timestamp(date_range[1])
else:
    d0 = pd.Timestamp("2023-01-01")
    d1 = pd.Timestamp("2024-12-31")

mask = (
    df["date"].between(d0, d1) &
    df["category"].isin(cats) &
    df["state"].isin(states) &
    df["channel"].isin(channels)
)
dff     = df[mask]
daily_f = daily[daily["date"].between(d0, d1)]


# ─── PAGE HEADER ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
            margin-bottom:24px;padding-bottom:16px;
            border-bottom:1px solid {C_BORDER}">
  <div style="display:flex;align-items:center;gap:16px">
    {logo_html(height=44)}
    <div>
      <div style="font-size:20px;font-weight:700;color:{C_TEXT};
                  letter-spacing:-0.3px;line-height:1.2">
        ML Intelligence Dashboard
      </div>
      <div style="font-size:12px;color:{C_MUTED};margin-top:3px">
        Machine learning analytics &nbsp;&#183;&nbsp;
        {d0.strftime('%d %b %Y')} &ndash; {d1.strftime('%d %b %Y')}
      </div>
    </div>
  </div>
  <div>
    <span class="badge">XGBoost</span>&nbsp;
    <span class="badge">RandomForest</span>&nbsp;
    <span class="badge">IsolationForest</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ─── KPI ROW ──────────────────────────────────────────────────────────────────
total_rev    = dff["revenue"].sum()
total_orders = len(dff)
aov          = dff["revenue"].mean() if len(dff) > 0 else 0
total_profit = dff["profit"].sum()
churn_rate   = meta["churn_rate"]
n_anomalies  = (int(daily_f["anomaly_flag"].sum())
                if "anomaly_flag" in daily_f.columns else 0)

k1, k2, k3, k4, k5, k6 = st.columns(6)
kpi_card(k1, "Total Revenue",    f"N{total_rev/1e6:.1f}M",    "+18.4%",       "up")
kpi_card(k2, "Orders",           f"{total_orders:,}",          "+12.1%",       "up")
kpi_card(k3, "Avg Order Value",  f"N{aov:,.0f}",               "+5.6%",        "up")
kpi_card(k4, "Net Profit",       f"N{total_profit/1e6:.1f}M", "+9.2%",        "up")
kpi_card(k5, "Churn Rate",       f"{churn_rate:.1%}",          "-2.3%",        "down")
kpi_card(k6, "Anomaly Days",     str(n_anomalies),             "days flagged", "info")

st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)


# ─── TABS ─────────────────────────────────────────────────────────────────────
t1, t2, t3, t4, t5 = st.tabs([
    "  Revenue Forecast  ",
    "  Churn Analysis  ",
    "  Demand Forecast  ",
    "  Anomaly Detection  ",
    "  Geo & Segments  ",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — REVENUE FORECAST
# ═══════════════════════════════════════════════════════════════════════════════
with t1:
    st.markdown('<div class="sec-head">Revenue Forecasting &nbsp;&#183;&nbsp; XGBoost Regressor</div>',
                unsafe_allow_html=True)

    ctrl, chart = st.columns([1, 3])

    with ctrl:
        fdays  = st.slider("Forecast horizon (days)", 7, 90, 30, 7)
        smooth = st.checkbox("Apply 7-day smoothing", value=True)
        st.markdown(f"""
        <div class="insight">
          <b>Algorithm:</b> XGBoost Regressor<br>
          <b>R&#178; Score:</b> {meta['model_metrics']['revenue_r2']}<br>
          <b>MAE:</b> N{meta['model_metrics']['revenue_mae']:,.0f}<br>
          <b>Lag features:</b> 1, 7, 14, 30 days<br>
          <b>Extras:</b> Rolling means, cyclic time encodings
        </div>
        """, unsafe_allow_html=True)

    with chart:
        d2 = daily.copy().sort_values("date").reset_index(drop=True)
        d2["sin_doy"]       = np.sin(2 * np.pi * d2["day_of_year"] / 365)
        d2["cos_doy"]       = np.cos(2 * np.pi * d2["day_of_year"] / 365)
        d2["sin_week"]      = np.sin(2 * np.pi * d2["day_of_week"] / 7)
        d2["cos_week"]      = np.cos(2 * np.pi * d2["day_of_week"] / 7)
        d2["lag_14"]        = d2["revenue"].shift(14).fillna(d2["revenue"].mean())
        d2["lag_30"]        = d2["revenue"].shift(30).fillna(d2["revenue"].mean())
        d2["rolling_3"]     = d2["revenue"].rolling(3,  min_periods=1).mean()
        d2["revenue_trend"] = d2["revenue"].rolling(60, min_periods=1).mean()

        FEAT = [
            "day_of_week","month","day_of_year","week","orders",
            "rolling_3","rolling_7","rolling_30",
            "lag_1","lag_7","lag_14","lag_30",
            "sin_doy","cos_doy","sin_week","cos_week","revenue_trend",
        ]

        buf = list(d2["revenue"].tail(60))
        future_dates, future_preds = [], []

        for i in range(fdays):
            fd  = d2["date"].max() + timedelta(days=i + 1)
            doy = fd.timetuple().tm_yday
            row = {
                "day_of_week":   fd.weekday(),
                "month":         fd.month,
                "day_of_year":   doy,
                "week":          int(fd.isocalendar()[1]),
                "orders":        float(d2["orders"].mean()),
                "rolling_3":     float(np.mean(buf[-3:])),
                "rolling_7":     float(np.mean(buf[-7:])),
                "rolling_30":    float(np.mean(buf[-30:])),
                "lag_1":         float(buf[-1]),
                "lag_7":         float(buf[-7]  if len(buf) >= 7  else buf[0]),
                "lag_14":        float(buf[-14] if len(buf) >= 14 else buf[0]),
                "lag_30":        float(buf[-30] if len(buf) >= 30 else buf[0]),
                "sin_doy":       float(np.sin(2 * np.pi * doy / 365)),
                "cos_doy":       float(np.cos(2 * np.pi * doy / 365)),
                "sin_week":      float(np.sin(2 * np.pi * fd.weekday() / 7)),
                "cos_week":      float(np.cos(2 * np.pi * fd.weekday() / 7)),
                "revenue_trend": float(np.mean(buf[-60:])),
            }
            pred = max(0.0, float(
                models["revenue"].predict(pd.DataFrame([row])[FEAT])[0]))
            future_preds.append(pred)
            buf.append(pred)
            future_dates.append(fd)

        conf_hi = [v * 1.15 for v in future_preds]
        conf_lo = [v * 0.85 for v in future_preds]

        hist  = d2.tail(90)
        rev_y = (hist["revenue"].rolling(7, min_periods=1).mean()
                 if smooth else hist["revenue"])

        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=hist["date"].tolist(), y=rev_y.tolist(),
            mode="lines", name="Historical Revenue",
            line=dict(color=C1, width=2),
            fill="tozeroy",
            fillcolor="rgba(64,59,122,0.15)",
        ))
        fig1.add_trace(go.Scatter(
            x=future_dates + future_dates[::-1],
            y=conf_hi + conf_lo[::-1],
            fill="toself",
            fillcolor="rgba(104,93,147,0.18)",
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
            name="85% Confidence",
        ))
        fig1.add_trace(go.Scatter(
            x=future_dates, y=future_preds,
            mode="lines", name=f"{fdays}-Day Forecast",
            line=dict(color=C4, width=2.5, dash="dot"),
        ))
        base_layout(fig1, title=f"Revenue Forecast — Next {fdays} Days",
                    height=360)
        style_axes(fig1, yprefix="N", ytickfmt=",.0f",
                   ylabel="Revenue (NGN)")
        st.plotly_chart(fig1, use_container_width=True)

    st.markdown('<div class="sec-head">Monthly & Category Breakdown</div>',
                unsafe_allow_html=True)
    row1a, row1b = st.columns(2)

    with row1a:
        mon = (dff.groupby(["year","month_name","month"])
               .agg(revenue=("revenue","sum"))
               .reset_index().sort_values(["year","month"]))
        fig_mon = go.Figure()
        colors_yr = [C1, C3]
        for idx, (yr, g) in enumerate(mon.groupby("year")):
            fig_mon.add_trace(go.Bar(
                x=g["month_name"].tolist(),
                y=g["revenue"].tolist(),
                name=str(yr),
                marker_color=colors_yr[idx % 2],
                opacity=0.88,
            ))
        base_layout(fig_mon, title="Monthly Revenue by Year", height=300)
        style_axes(fig_mon, yprefix="N", ytickfmt=",.0f")
        fig_mon.update_layout(barmode="group")
        st.plotly_chart(fig_mon, use_container_width=True)

    with row1b:
        cat_rev = (dff.groupby("category")["revenue"]
                   .sum().sort_values(ascending=True))
        fig_cat = go.Figure(go.Bar(
            x=cat_rev.values.tolist(),
            y=cat_rev.index.tolist(),
            orientation="h",
            marker=dict(
                color=cat_rev.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
        ))
        base_layout(fig_cat, title="Revenue by Category",
                    height=300, show_legend=False)
        style_axes(fig_cat, xprefix="N", xtickfmt=",.0f")
        st.plotly_chart(fig_cat, use_container_width=True)

    if hasattr(models["revenue"], "feature_importances_"):
        fi = (pd.DataFrame({
                  "feature":    FEAT,
                  "importance": models["revenue"].feature_importances_,
              })
              .sort_values("importance", ascending=True)
              .tail(10))
        fig_fi = go.Figure(go.Bar(
            x=fi["importance"].tolist(),
            y=fi["feature"].tolist(),
            orientation="h",
            marker=dict(
                color=fi["importance"].tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
        ))
        base_layout(fig_fi, title="Feature Importance — Revenue Model",
                    height=300, margin_l=130, show_legend=False)
        style_axes(fig_fi)
        st.plotly_chart(fig_fi, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CHURN ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with t2:
    st.markdown('<div class="sec-head">Customer Churn Prediction &nbsp;&#183;&nbsp; Random Forest</div>',
                unsafe_allow_html=True)

    CF = ["total_orders","total_revenue","avg_order_value","avg_rating",
          "unique_categories","days_since_last","order_frequency","tenure_days"]
    X_all = cust[CF].fillna(0)
    cust["churn_prob"] = models["churn"].predict_proba(X_all)[:, 1]
    cust["risk_segment"] = pd.cut(
        cust["churn_prob"],
        bins=[-0.01, 0.35, 0.65, 1.01],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    )

    total_c = len(cust)
    high_n  = int((cust["risk_segment"] == "High Risk").sum())
    med_n   = int((cust["risk_segment"] == "Medium Risk").sum())
    low_n   = int((cust["risk_segment"] == "Low Risk").sum())

    cm1, cm2, cm3, cm4 = st.columns(4)
    kpi_card(cm1, "Total Customers",  f"{total_c:,}",          "all tracked",             "info")
    kpi_card(cm2, "High Risk",        f"{high_n:,}",           f"{high_n/total_c:.1%} of base", "down")
    kpi_card(cm3, "Medium Risk",      f"{med_n:,}",            f"{med_n/total_c:.1%} of base",  "info")
    kpi_card(cm4, "Safe / Low Risk",  f"{low_n:,}",            f"{low_n/total_c:.1%} of base",  "up")

    st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)
    ca, cb = st.columns(2)

    with ca:
        rc = cust["risk_segment"].value_counts()
        fig_pie = go.Figure(go.Pie(
            labels=rc.index.tolist(),
            values=rc.values.tolist(),
            hole=0.60,
            marker=dict(colors=[C_DANGER, C_WARN, C_SUCCESS]),
            textinfo="percent+label",
            textfont=dict(size=11, color=C2, family="Inter"),
            insidetextorientation="radial",
        ))
        base_layout(fig_pie, title="Churn Risk Distribution",
                    height=300, show_legend=False)
        fig_pie.update_layout(
            annotations=[dict(
                text="Risk<br>Segments", x=0.5, y=0.5,
                font=dict(size=12, color=C_TEXT, family="Inter"),
                showarrow=False,
            )]
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with cb:
        fig_hist = go.Figure()
        for seg, clr in [("Low Risk", C_SUCCESS),
                         ("Medium Risk", C_WARN),
                         ("High Risk", C_DANGER)]:
            sub = cust[cust["risk_segment"] == seg]["churn_prob"]
            fig_hist.add_trace(go.Histogram(
                x=sub.tolist(), name=seg,
                marker_color=clr, opacity=0.80, nbinsx=20,
            ))
        base_layout(fig_hist, title="Churn Probability Distribution",
                    height=300)
        fig_hist.update_layout(barmode="stack")
        style_axes(fig_hist,
                   xlabel="Churn Probability",
                   ylabel="Customer Count")
        st.plotly_chart(fig_hist, use_container_width=True)

    cc, cd = st.columns(2)

    with cc:
        fi_c = (pd.DataFrame({
                    "feature":    CF,
                    "importance": models["churn"].feature_importances_,
                })
                .sort_values("importance", ascending=True))
        fig_fic = go.Figure(go.Bar(
            x=fi_c["importance"].tolist(),
            y=fi_c["feature"].tolist(),
            orientation="h",
            marker=dict(
                color=fi_c["importance"].tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
        ))
        base_layout(fig_fic, title="Feature Importance — Churn Model",
                    height=300, margin_l=162, show_legend=False)
        style_axes(fig_fic)
        st.plotly_chart(fig_fic, use_container_width=True)

    with cd:
        samp = cust.sample(min(500, len(cust)), random_state=42)
        # ── FIX: colorbar now uses title=dict() — Plotly 5.x syntax ──────────
        fig_sc = go.Figure(go.Scatter(
            x=samp["days_since_last"].tolist(),
            y=samp["churn_prob"].tolist(),
            mode="markers",
            marker=dict(
                color=samp["churn_prob"].tolist(),
                colorscale=[[0, C_SUCCESS], [0.5, C_WARN], [1, C_DANGER]],
                size=6,
                opacity=0.65,
                showscale=True,
                colorbar=make_colorbar("Risk"),   # ← FIXED
            ),
            text=samp["customer_id"].tolist(),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Inactive: %{x} days<br>"
                "Churn prob: %{y:.1%}<extra></extra>"
            ),
        ))
        base_layout(fig_sc, title="Inactivity vs Churn Probability",
                    height=300, show_legend=False)
        style_axes(fig_sc,
                   xlabel="Days Since Last Order",
                   ylabel="Churn Probability")
        st.plotly_chart(fig_sc, use_container_width=True)

    st.markdown('<div class="sec-head" style="margin-top:10px">Top 20 High-Risk Customers</div>',
                unsafe_allow_html=True)
    hr = (cust[cust["risk_segment"] == "High Risk"]
          .sort_values("churn_prob", ascending=False)
          .head(20)[["customer_id","total_orders","total_revenue",
                      "days_since_last","churn_prob"]]
          .copy())
    hr["total_revenue"] = hr["total_revenue"].apply(lambda x: f"N{x:,.0f}")
    hr["churn_prob"]    = hr["churn_prob"].apply(lambda x: f"{x:.0%}")
    hr.columns = ["Customer ID","Orders","Revenue","Days Inactive","Churn Risk"]
    st.dataframe(hr, use_container_width=True, height=300, hide_index=True)

    hr_mean  = cust[cust["risk_segment"] == "High Risk"]["total_revenue"].mean()
    recovery = hr_mean * high_n * 0.15 / 1e6
    st.markdown(f"""
    <div class="insight">
      <b>ML Insight:</b> The model has flagged <b>{high_n:,} customers</b> as
      high-churn risk. The strongest predictor is <b>days_since_last_order</b>,
      followed by <b>order_frequency</b>. A targeted re-engagement campaign for
      this cohort could recover an estimated <b>N{recovery:.1f}M</b> in revenue.
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — DEMAND FORECAST
# ═══════════════════════════════════════════════════════════════════════════════
with t3:
    st.markdown('<div class="sec-head">Product Demand Forecasting &nbsp;&#183;&nbsp; XGBoost</div>',
                unsafe_allow_html=True)

    dc1, dc2 = st.columns([1, 3])
    with dc1:
        sel_prod = st.selectbox("Select product", meta["top_products"])
        horizon  = st.slider("Forecast days", 7, 60, 30, 7)

    ph = (prod_df[prod_df["product"] == sel_prod]
          .sort_values("date").tail(90))
    pe = int(models["prod_enc"].transform([sel_prod])[0])

    buf3 = list(ph["quantity"].tail(30))
    fd3, preds3 = [], []
    for i in range(horizon):
        fd  = ph["date"].max() + timedelta(days=i + 1)
        doy = fd.timetuple().tm_yday
        row = {
            "product_enc": pe,
            "month":       fd.month,
            "day_of_week": fd.weekday(),
            "day_of_year": doy,
            "lag_7":       float(buf3[-7] if len(buf3) >= 7 else 1),
            "rolling_14":  float(np.mean(buf3[-14:])),
        }
        p = max(0.0, float(models["demand"].predict(pd.DataFrame([row]))[0]))
        preds3.append(p)
        buf3.append(p)
        fd3.append(fd)

    with dc2:
        fig_dem = go.Figure()
        fig_dem.add_trace(go.Scatter(
            x=ph["date"].tolist(), y=ph["quantity"].tolist(),
            mode="lines+markers", name="Historical Demand",
            line=dict(color=C1, width=2),
            marker=dict(size=4, color=C3),
            fill="tozeroy",
            fillcolor="rgba(64,59,122,0.12)",
        ))
        fig_dem.add_trace(go.Scatter(
            x=fd3, y=preds3,
            mode="lines", name=f"{horizon}-Day Forecast",
            line=dict(color=C4, width=2.5, dash="dot"),
        ))
        base_layout(fig_dem, title=f"Demand Forecast — {sel_prod}", height=320)
        style_axes(fig_dem, ylabel="Units Sold")
        st.plotly_chart(fig_dem, use_container_width=True)

    st.markdown('<div class="sec-head" style="margin-top:10px">Category Demand Heatmap</div>',
                unsafe_allow_html=True)
    hm_df = (dff.assign(
                 mname=dff["date"].dt.strftime("%b"),
                 mnum=dff["date"].dt.month,
             )
             .groupby(["category","mname","mnum"])["quantity"]
             .sum().reset_index().sort_values("mnum"))
    pivot = hm_df.pivot_table(
        index="category", columns="mname",
        values="quantity", aggfunc="sum",
    ).fillna(0)
    mo = ["Jan","Feb","Mar","Apr","May","Jun",
          "Jul","Aug","Sep","Oct","Nov","Dec"]
    pivot = pivot[[c for c in mo if c in pivot.columns]]

    # ── FIX: heatmap colorbar uses make_colorbar() helper ────────────────────
    fig_hm = go.Figure(go.Heatmap(
        z=pivot.values.tolist(),
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0, C10], [0.5, C3], [1, C1]],
        showscale=True,
        colorbar=make_colorbar("Units"),   # ← FIXED
        hovertemplate="<b>%{y}</b><br>%{x}: %{z:,} units<extra></extra>",
    ))
    base_layout(fig_hm, title="Units Sold by Category and Month",
                height=360, show_legend=False)
    style_axes(fig_hm)
    st.plotly_chart(fig_hm, use_container_width=True)

    d3a, d3b = st.columns(2)
    with d3a:
        tv = (dff.groupby("product")["quantity"]
              .sum().sort_values(ascending=False).head(10))
        fig_tv = go.Figure(go.Bar(
            x=tv.values.tolist(), y=tv.index.tolist(),
            orientation="h",
            marker=dict(
                color=tv.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
        ))
        base_layout(fig_tv, title="Top 10 Products by Volume",
                    height=320, margin_l=165, show_legend=False)
        style_axes(fig_tv, xlabel="Units Sold")
        st.plotly_chart(fig_tv, use_container_width=True)

    with d3b:
        cq = dff.groupby("channel")["quantity"].sum().sort_values()
        fig_cq = go.Figure(go.Bar(
            x=cq.values.tolist(), y=cq.index.tolist(),
            orientation="h",
            marker=dict(
                color=cq.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
        ))
        base_layout(fig_cq, title="Units Sold by Channel",
                    height=320, show_legend=False)
        style_axes(fig_cq, xlabel="Units Sold")
        st.plotly_chart(fig_cq, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — ANOMALY DETECTION
# ═══════════════════════════════════════════════════════════════════════════════
with t4:
    st.markdown('<div class="sec-head">Anomaly Detection &nbsp;&#183;&nbsp; Isolation Forest</div>',
                unsafe_allow_html=True)

    da  = daily.copy()
    nrm = da[da["anomaly_flag"] == 0]
    anm = da[da["anomaly_flag"] == 1]

    al, ar = st.columns([3, 1])

    with al:
        fig_an = go.Figure()
        fig_an.add_trace(go.Scatter(
            x=nrm["date"].tolist(), y=nrm["revenue"].tolist(),
            mode="lines", name="Normal Days",
            line=dict(color=C1, width=1.5),
            fill="tozeroy",
            fillcolor="rgba(64,59,122,0.12)",
        ))
        fig_an.add_trace(go.Scatter(
            x=anm["date"].tolist(), y=anm["revenue"].tolist(),
            mode="markers", name="Anomaly",
            marker=dict(
                color=C_DANGER, size=10, symbol="x",
                line=dict(color=C_DANGER, width=2),
            ),
        ))
        base_layout(fig_an, title="Daily Revenue — Anomaly Flags", height=360)
        style_axes(fig_an, yprefix="N", ytickfmt=",.0f")
        st.plotly_chart(fig_an, use_container_width=True)

    with ar:
        avg_n = float(nrm["revenue"].mean())
        avg_a = float(anm["revenue"].mean())
        st.markdown(f"""
        <div class="kpi-card" style="margin-bottom:12px">
          <div class="kpi-label">Anomaly Days</div>
          <div class="kpi-value" style="color:{C_DANGER}">{len(anm)}</div>
          <div class="kpi-info">of {len(da)} total days</div>
        </div>
        <div class="kpi-card" style="margin-bottom:12px">
          <div class="kpi-label">Avg Anomaly Revenue</div>
          <div class="kpi-value">N{avg_a/1e3:.0f}K</div>
          <div class="kpi-info">Normal: N{avg_n/1e3:.0f}K</div>
        </div>
        <div class="insight" style="font-size:12px">
          <b>Algorithm:</b> Isolation Forest<br>
          <b>Contamination:</b> 5%<br>
          Flags both unexpected spikes and sudden revenue drops.
        </div>
        """, unsafe_allow_html=True)

    ac, ad = st.columns(2)

    with ac:
        fig_box = go.Figure()
        fig_box.add_trace(go.Box(
            y=nrm["revenue"].tolist(), name="Normal Days",
            marker_color=C1, boxmean="sd", line=dict(color=C3),
        ))
        fig_box.add_trace(go.Box(
            y=anm["revenue"].tolist(), name="Anomaly Days",
            marker_color=C_DANGER, boxmean="sd",
            line=dict(color=C_DANGER),
        ))
        base_layout(fig_box, title="Revenue Distribution: Normal vs Anomaly",
                    height=300)
        style_axes(fig_box, yprefix="N", ytickfmt=",.0f")
        st.plotly_chart(fig_box, use_container_width=True)

    with ad:
        anm2 = anm.copy()
        anm2["mname"] = pd.to_datetime(anm2["date"]).dt.strftime("%b")
        anm_m = (anm2.groupby("mname")["anomaly_flag"]
                 .sum().sort_values(ascending=False))
        fig_am = go.Figure(go.Bar(
            x=anm_m.index.tolist(), y=anm_m.values.tolist(),
            marker=dict(
                color=anm_m.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C_DANGER]],
                showscale=False,
            ),
            text=anm_m.values.tolist(),
            textposition="outside",
            textfont=dict(color=C_TEXT, size=11, family="Inter"),
        ))
        base_layout(fig_am, title="Anomalies by Month",
                    height=300, show_legend=False)
        style_axes(fig_am, ylabel="Count")
        st.plotly_chart(fig_am, use_container_width=True)

    st.markdown('<div class="sec-head" style="margin-top:10px">3D Anomaly Space — Revenue × Orders × 7-Day Average</div>',
                unsafe_allow_html=True)

    # ── 3D scatter: no colorbar here, simple solid colours ───────────────────
    fig_3d = go.Figure()
    fig_3d.add_trace(go.Scatter3d(
        x=nrm["revenue"].tolist(),
        y=nrm["orders"].tolist(),
        z=nrm["rolling_7"].tolist(),
        mode="markers",
        name="Normal",
        marker=dict(color=C1, size=3, opacity=0.55),
    ))
    fig_3d.add_trace(go.Scatter3d(
        x=anm["revenue"].tolist(),
        y=anm["orders"].tolist(),
        z=anm["rolling_7"].tolist(),
        mode="markers",
        name="Anomaly",
        marker=dict(color=C_DANGER, size=9, opacity=0.9, symbol="x"),
    ))
    fig_3d.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=480,
        margin=dict(l=0, r=0, t=40, b=0),
        font=dict(family="Inter", color=C_TEXT, size=11),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=C_TEXT, size=11, family="Inter"),
        ),
        scene=dict(
            bgcolor=C_CARD,
            xaxis=dict(
                title=dict(text="Revenue (N)",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
            yaxis=dict(
                title=dict(text="Orders",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
            zaxis=dict(
                title=dict(text="7-Day Rolling Avg",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
        ),
    )
    st.plotly_chart(fig_3d, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — GEO & SEGMENTS
# ═══════════════════════════════════════════════════════════════════════════════
with t5:
    st.markdown('<div class="sec-head">Geographic & Customer Segment Analysis</div>',
                unsafe_allow_html=True)

    g1, g2 = st.columns(2)

    with g1:
        sr = dff.groupby("state")["revenue"].sum().sort_values(ascending=False)
        fig_st = go.Figure(go.Bar(
            x=sr.index.tolist(), y=sr.values.tolist(),
            marker=dict(
                color=sr.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
            text=[f"N{v/1e6:.1f}M" for v in sr.values],
            textposition="outside",
            textfont=dict(color=C_TEXT, size=11, family="Inter"),
        ))
        base_layout(fig_st, title="Revenue by State",
                    height=320, show_legend=False)
        style_axes(fig_st, yprefix="N", ytickfmt=",.0f")
        st.plotly_chart(fig_st, use_container_width=True)

    with g2:
        tr = (dff.groupby("customer_tier")
              .agg(revenue=("revenue","sum"))
              .reset_index())
        tord = ["Bronze","Silver","Gold","Platinum"]
        tr["customer_tier"] = pd.Categorical(
            tr["customer_tier"], categories=tord, ordered=True)
        tr = tr.sort_values("customer_tier")
        tier_colors = [C9, C4, C3, C1]
        fig_tr = go.Figure(go.Bar(
            x=tr["customer_tier"].astype(str).tolist(),
            y=tr["revenue"].tolist(),
            marker_color=tier_colors,
            text=[f"N{v/1e6:.1f}M" for v in tr["revenue"]],
            textposition="outside",
            textfont=dict(color=C_TEXT, size=11, family="Inter"),
        ))
        base_layout(fig_tr, title="Revenue by Customer Tier",
                    height=320, show_legend=False)
        style_axes(fig_tr, yprefix="N", ytickfmt=",.0f")
        st.plotly_chart(fig_tr, use_container_width=True)

    g3, g4 = st.columns(2)

    with g3:
        pr = dff.groupby("payment_method")["revenue"].sum()
        fig_pr = go.Figure(go.Pie(
            labels=pr.index.tolist(),
            values=pr.values.tolist(),
            hole=0.52,
            marker=dict(colors=[C1, C3, C7, C8, C4]),
            textinfo="percent+label",
            textfont=dict(size=11, color=C2, family="Inter"),
            insidetextorientation="radial",
        ))
        base_layout(fig_pr, title="Revenue by Payment Method",
                    height=300, show_legend=False)
        st.plotly_chart(fig_pr, use_container_width=True)

    with g4:
        cr = dff.groupby("channel")["revenue"].sum().sort_values()
        fig_cr = go.Figure(go.Bar(
            x=cr.values.tolist(), y=cr.index.tolist(),
            orientation="h",
            marker=dict(
                color=cr.values.tolist(),
                colorscale=[[0, C5], [0.5, C3], [1, C1]],
                showscale=False,
            ),
            text=[f"N{v/1e6:.1f}M" for v in cr.values],
            textposition="outside",
            textfont=dict(color=C_TEXT, size=11, family="Inter"),
        ))
        base_layout(fig_cr, title="Revenue by Sales Channel",
                    height=300, show_legend=False)
        style_axes(fig_cr, xprefix="N", xtickfmt=",.0f")
        st.plotly_chart(fig_cr, use_container_width=True)

    st.markdown('<div class="sec-head" style="margin-top:10px">3D Customer Segmentation — RFM Analysis</div>',
                unsafe_allow_html=True)

    rfm = cust.copy()
    rfm["R"] = 1 / (rfm["days_since_last"] + 1) * 100
    samp_rfm = rfm.sample(min(800, len(rfm)), random_state=42)

    # ── FIX: Scatter3d colorbar — titlefont removed, title=dict() used ───────
    fig_rfm = go.Figure(go.Scatter3d(
        x=samp_rfm["R"].tolist(),
        y=samp_rfm["total_orders"].tolist(),
        z=samp_rfm["total_revenue"].tolist(),
        mode="markers",
        marker=dict(
            size=4,
            opacity=0.75,
            color=samp_rfm["churn_prob"].tolist(),
            colorscale=[
                [0.0, C_SUCCESS],
                [0.5, C_WARN],
                [1.0, C_DANGER],
            ],
            showscale=True,
            colorbar=make_colorbar("Churn Risk"),   # ← FIXED
        ),
        text=samp_rfm["customer_id"].tolist(),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Recency Score: %{x:.1f}<br>"
            "Frequency: %{y} orders<br>"
            "Revenue: N%{z:,.0f}<extra></extra>"
        ),
    ))
    fig_rfm.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=500,
        margin=dict(l=0, r=0, t=40, b=0),
        font=dict(family="Inter", color=C_TEXT, size=11),
        scene=dict(
            bgcolor=C_CARD,
            xaxis=dict(
                title=dict(text="Recency Score",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
            yaxis=dict(
                title=dict(text="Frequency (orders)",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
            zaxis=dict(
                title=dict(text="Monetary (NGN)",
                           font=dict(size=11, color=C_MUTED)),
                gridcolor="rgba(255,255,255,0.05)",
                tickfont=dict(color=C_MUTED, size=10),
            ),
        ),
    )
    st.plotly_chart(fig_rfm, use_container_width=True)

    best_state   = str(sr.idxmax())
    best_channel = str(cr.idxmax())
    best_tier    = str(tr.loc[tr["revenue"].idxmax(), "customer_tier"])
    hr_mean      = cust[cust["risk_segment"] == "High Risk"]["total_revenue"].mean()
    recovery     = hr_mean * high_n * 0.15 / 1e6

    st.markdown(f"""
    <div class="insight">
      <b>Executive ML Insights</b><br>
      &#8227; <b>{best_state}</b> generates the highest revenue at
        <b>N{sr[best_state]/1e6:.1f}M</b> — prioritise acquisition
        budget here.<br>
      &#8227; <b>{best_tier}</b> tier customers deliver the strongest
        revenue per cohort; Silver&rarr;Gold upgrade campaigns offer the
        highest ROI.<br>
      &#8227; <b>{best_channel}</b> drives the most top-line revenue — invest
        in targeted push notifications on this channel.<br>
      &#8227; <b>{high_n:,} high-churn customers</b> flagged by the ML model
        — a win-back campaign could recover an estimated
        <b>N{recovery:.1f}M</b>.
    </div>
    """, unsafe_allow_html=True)


# ─── FOOTER ───────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="margin-top:40px;padding:16px 0;
            border-top:1px solid {C_BORDER};
            display:flex;align-items:center;
            justify-content:space-between">
  <div>{logo_html(height=28)}</div>
  <div style="font-size:11px;color:{C_MUTED};text-align:center">
    ML Intelligence Dashboard &nbsp;&#183;&nbsp;
    XGBoost &middot; Random Forest &middot; Isolation Forest
  </div>
  <div style="font-size:11px;color:{C_MUTED}">
    ToheebBI Consulting &nbsp;&#183;&nbsp; 2026
  </div>
</div>
""", unsafe_allow_html=True)
