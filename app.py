"""
app.py
------
Banking Data Analytics Dashboard – main entry point.

Run with:
    streamlit run app.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data_processing import (
    load_data,
    apply_filters,
    compute_kpis,
    AGE_LABELS,
)

# ---------------------------------------------------------------------------
# Page Config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Banking Analytics Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS – refined dark-financial aesthetic
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
    /* ── Global ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* App background */
    .stApp {
        background: #0d1117;
        color: #e6edf3;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #161b22 !important;
        border-right: 1px solid #30363d;
    }
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #58a6ff;
        font-size: 0.85rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    /* KPI metric cards */
    [data-testid="stMetric"] {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1.1rem 1.4rem !important;
        transition: border-color 0.2s;
    }
    [data-testid="stMetric"]:hover {
        border-color: #58a6ff;
    }
    [data-testid="stMetricLabel"] {
        color: #8b949e !important;
        font-size: 0.78rem !important;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        font-weight: 500;
    }
    [data-testid="stMetricValue"] {
        color: #e6edf3 !important;
        font-size: 1.8rem !important;
        font-weight: 600;
        font-family: 'DM Mono', monospace;
    }
    [data-testid="stMetricDelta"] svg { display: none; }

    /* Section headers */
    .section-header {
        color: #58a6ff;
        font-size: 0.75rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        font-weight: 600;
        border-bottom: 1px solid #21262d;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }

    /* Chart containers */
    .chart-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.5rem;
    }

    /* Divider */
    hr { border-color: #21262d; }

    /* Plotly chart bg fix */
    .js-plotly-plot .plotly { background: transparent !important; }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0d1117; }
    ::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }

    /* Warning / info banners */
    .stAlert { border-radius: 8px; }

    /* Sidebar widget labels */
    [data-testid="stSidebar"] label {
        color: #c9d1d9 !important;
        font-size: 0.82rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Plotly theme helper
# ---------------------------------------------------------------------------

CHART_THEME = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor":  "rgba(0,0,0,0)",
    "font_color":    "#8b949e",
    "gridcolor":     "#21262d",
    "colorway": ["#58a6ff", "#3fb950", "#f78166", "#d2a8ff",
                 "#ffa657", "#79c0ff", "#56d364", "#ff7b72"],
}


def styled_fig(fig: go.Figure, title: str = "") -> go.Figure:
    """Apply consistent dark theme to every Plotly figure."""
    fig.update_layout(
        paper_bgcolor=CHART_THEME["paper_bgcolor"],
        plot_bgcolor =CHART_THEME["plot_bgcolor"],
        font         =dict(color=CHART_THEME["font_color"], family="DM Sans"),
        title        =dict(text=title, font=dict(color="#e6edf3", size=14)),
        legend       =dict(bgcolor="rgba(0,0,0,0)", bordercolor="#30363d"),
        margin       =dict(l=20, r=20, t=45, b=20),
        colorway     =CHART_THEME["colorway"],
    )
    fig.update_xaxes(
        gridcolor=CHART_THEME["gridcolor"],
        zeroline=False,
        linecolor="#30363d",
    )
    fig.update_yaxes(
        gridcolor=CHART_THEME["gridcolor"],
        zeroline=False,
        linecolor="#30363d",
    )
    return fig


# ---------------------------------------------------------------------------
# Load Data
# ---------------------------------------------------------------------------

try:
    df_raw = load_data("data/bank_data.csv")
except FileNotFoundError:
    st.error(
        "⚠️ Dataset not found at `data/bank_data.csv`.  "
        "Please run `python generate_data.py` first."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar – Filters
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 🏦 Banking Dashboard")
    st.markdown("---")

    st.markdown("## Filters")

    # Age range
    age_min, age_max = int(df_raw["Age"].min()), int(df_raw["Age"].max())
    age_range = st.slider(
        "Age Range",
        min_value=age_min,
        max_value=age_max,
        value=(age_min, age_max),
        step=1,
    )

    # Gender multi-select
    all_genders = sorted(df_raw["Gender"].unique().tolist())
    selected_genders = st.multiselect(
        "Gender",
        options=all_genders,
        default=all_genders,
    )

    # City dropdown
    cities = ["All"] + sorted(df_raw["City"].unique().tolist())
    selected_city = st.selectbox("City", options=cities)

    # Account Type
    account_types = ["All"] + sorted(df_raw["Account_Type"].unique().tolist())
    selected_account = st.selectbox("Account Type", options=account_types)

    # Loan Status
    loan_statuses = ["All"] + sorted(df_raw["Loan_Status"].unique().tolist())
    selected_loan = st.selectbox("Loan Status", options=loan_statuses)

    st.markdown("---")
    st.caption("Data refreshes automatically on filter change.")

# ---------------------------------------------------------------------------
# Apply Filters
# ---------------------------------------------------------------------------

df = apply_filters(
    df_raw,
    age_range=age_range,
    genders=selected_genders if selected_genders else all_genders,
    city=selected_city,
    account_type=selected_account,
    loan_status=selected_loan,
)

# ---------------------------------------------------------------------------
# Empty-state guard
# ---------------------------------------------------------------------------

if df.empty:
    st.warning(
        "⚠️ No records match the current filter selection.  "
        "Try widening your criteria."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    "<h1 style='color:#e6edf3;font-size:1.8rem;font-weight:600;"
    "margin-bottom:0.2rem;'>Banking Data Analytics</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p style='color:#8b949e;font-size:0.85rem;margin-top:0;'>"
    f"Showing <b style='color:#58a6ff'>{len(df):,}</b> of "
    f"<b style='color:#58a6ff'>{len(df_raw):,}</b> customers</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# KPI Row
# ---------------------------------------------------------------------------

kpis = compute_kpis(df)

st.markdown(
    "<div class='section-header'>Key Performance Indicators</div>",
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    label="Total Customers",
    value=f"{kpis['total_customers']:,}",
)
k2.metric(
    label="Total Deposits",
    value=f"₹{kpis['total_deposits'] / 1e7:.2f} Cr",
)
k3.metric(
    label="Avg Credit Score",
    value=f"{kpis['avg_credit_score']:.0f}",
)
k4.metric(
    label="Loan Approval Rate",
    value=f"{kpis['loan_approval_rate']:.1f}%",
)

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Row 1: Bar Chart + Pie Chart
# ---------------------------------------------------------------------------

st.markdown(
    "<div class='section-header'>Portfolio Breakdown</div>",
    unsafe_allow_html=True,
)

col1, col2 = st.columns([3, 2])

# ── 1. Loan Approval by Age Group (Bar) ──────────────────────────────────

with col1:
    age_loan = (
        df.groupby(["Age_Group", "Loan_Status"], observed=True)
        .size()
        .reset_index(name="Count")
    )

    fig_bar = px.bar(
        age_loan,
        x="Age_Group",
        y="Count",
        color="Loan_Status",
        barmode="group",
        color_discrete_map={"Approved": "#3fb950", "Rejected": "#f78166"},
        category_orders={"Age_Group": AGE_LABELS},
    )
    fig_bar = styled_fig(fig_bar, "Loan Approval by Age Group")
    fig_bar.update_traces(marker_line_width=0)

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ── 2. Account Type Distribution (Pie) ───────────────────────────────────

with col2:
    acc_dist = df["Account_Type"].value_counts().reset_index()
    acc_dist.columns = ["Account_Type", "Count"]

    fig_pie = px.pie(
        acc_dist,
        names="Account_Type",
        values="Count",
        hole=0.52,
        color_discrete_sequence=["#58a6ff", "#d2a8ff"],
    )
    fig_pie = styled_fig(fig_pie, "Account Type Distribution")
    fig_pie.update_traces(
        textfont_color="#e6edf3",
        textinfo="percent+label",
        marker=dict(line=dict(color="#0d1117", width=2)),
    )
    fig_pie.update_layout(showlegend=False)

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Row 2: Histogram + Line Chart
# ---------------------------------------------------------------------------

st.markdown(
    "<div class='section-header'>Credit & Transaction Analysis</div>",
    unsafe_allow_html=True,
)

col3, col4 = st.columns(2)

# ── 3. Credit Score Distribution (Histogram) ─────────────────────────────

with col3:
    fig_hist = px.histogram(
        df,
        x="Credit_Score",
        nbins=40,
        color_discrete_sequence=["#58a6ff"],
    )
    fig_hist = styled_fig(fig_hist, "Credit Score Distribution")
    fig_hist.update_traces(marker_line_width=0, opacity=0.85)
    fig_hist.update_layout(bargap=0.05)
    fig_hist.update_xaxes(title_text="Credit Score")
    fig_hist.update_yaxes(title_text="Number of Customers")

    # Vertical lines for score bands
    for score, label, color in [
        (580, "Fair", "#ffa657"),
        (670, "Good", "#3fb950"),
        (740, "Very Good", "#d2a8ff"),
    ]:
        fig_hist.add_vline(
            x=score,
            line_dash="dash",
            line_color=color,
            opacity=0.6,
            annotation_text=label,
            annotation_font_color=color,
            annotation_font_size=11,
        )

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_hist, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ── 4. Transaction Trends by Age Group (Line) ────────────────────────────

with col4:
    txn_trend = (
        df.groupby(["Age_Group", "Transaction_Type"], observed=True)["Transaction_Amount"]
        .sum()
        .reset_index()
    )
    txn_trend["Transaction_Amount"] = txn_trend["Transaction_Amount"] / 1e6  # → millions

    fig_line = px.line(
        txn_trend,
        x="Age_Group",
        y="Transaction_Amount",
        color="Transaction_Type",
        markers=True,
        color_discrete_map={"Credit": "#3fb950", "Debit": "#f78166"},
        category_orders={"Age_Group": AGE_LABELS},
    )
    fig_line = styled_fig(fig_line, "Transaction Volume by Age Group")
    fig_line.update_traces(line_width=2.5, marker_size=8)
    fig_line.update_yaxes(title_text="Volume (₹ Millions)")
    fig_line.update_xaxes(title_text="Age Group")

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_line, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Row 3: Scatter Plot (full width)
# ---------------------------------------------------------------------------

st.markdown(
    "<div class='section-header'>Income vs Account Balance</div>",
    unsafe_allow_html=True,
)

# Sample for performance if dataset is large
scatter_df = df.sample(min(len(df), 800), random_state=1)

fig_scatter = px.scatter(
    scatter_df,
    x="Income",
    y="Account_Balance",
    color="Balance_Category",
    size="Credit_Score",
    hover_data=["Customer_ID", "City", "Age", "Credit_Score"],
    color_discrete_map={
        "Low (<1L)":       "#f78166",
        "Medium (1L–5L)":  "#ffa657",
        "High (>5L)":      "#3fb950",
    },
    opacity=0.72,
)
fig_scatter = styled_fig(fig_scatter, "Income vs Account Balance (bubble size = Credit Score)")
fig_scatter.update_traces(marker_line_width=0)
fig_scatter.update_xaxes(
    title_text="Annual Income (₹)",
    tickprefix="₹",
    tickformat=",",
)
fig_scatter.update_yaxes(
    title_text="Account Balance (₹)",
    tickprefix="₹",
    tickformat=",",
)
fig_scatter.update_layout(height=420)

st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
st.plotly_chart(fig_scatter, use_container_width=True, config={"displayModeBar": False})
st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Row 4: City Analysis + Balance Category
# ---------------------------------------------------------------------------

st.markdown(
    "<div class='section-header'>Geographic & Balance Insights</div>",
    unsafe_allow_html=True,
)

col5, col6 = st.columns(2)

# ── 5. Avg Credit Score by City ──────────────────────────────────────────

with col5:
    city_credit = (
        df.groupby("City")["Credit_Score"]
        .mean()
        .reset_index()
        .sort_values("Credit_Score", ascending=True)
    )

    fig_city = px.bar(
        city_credit,
        x="Credit_Score",
        y="City",
        orientation="h",
        color="Credit_Score",
        color_continuous_scale=["#f78166", "#ffa657", "#3fb950"],
    )
    fig_city = styled_fig(fig_city, "Avg Credit Score by City")
    fig_city.update_traces(marker_line_width=0)
    fig_city.update_coloraxes(showscale=False)
    fig_city.update_xaxes(title_text="Average Credit Score", range=[300, 600])

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_city, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ── 6. Loan Approval Rate by Balance Category ────────────────────────────

with col6:
    bal_loan = (
        df.groupby(["Balance_Category", "Loan_Status"], observed=True)
        .size()
        .reset_index(name="Count")
    )
    bal_total = df.groupby("Balance_Category", observed=True).size().reset_index(name="Total")
    bal_merge = bal_loan.merge(bal_total, on="Balance_Category")
    bal_merge["Rate"] = bal_merge["Count"] / bal_merge["Total"] * 100
    bal_approved = bal_merge[bal_merge["Loan_Status"] == "Approved"]

    bal_order = ["Low (<1L)", "Medium (1L–5L)", "High (>5L)"]

    fig_bal = px.bar(
        bal_approved,
        x="Balance_Category",
        y="Rate",
        color="Balance_Category",
        color_discrete_map={
            "Low (<1L)":       "#f78166",
            "Medium (1L–5L)":  "#ffa657",
            "High (>5L)":      "#3fb950",
        },
        category_orders={"Balance_Category": bal_order},
    )
    fig_bal = styled_fig(fig_bal, "Loan Approval Rate by Balance Category")
    fig_bal.update_traces(marker_line_width=0, showlegend=False)
    fig_bal.update_yaxes(title_text="Approval Rate (%)", range=[0, 100])
    fig_bal.update_xaxes(title_text="Balance Category")

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_bal, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Raw Data Expander
# ---------------------------------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)
with st.expander("📋 View Raw Data", expanded=False):
    st.dataframe(
        df.head(500),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(f"Showing up to 500 of {len(df):,} filtered rows.")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#484f58;font-size:0.76rem;'>"
    "Banking Analytics Dashboard · Built with Streamlit & Plotly"
    "</p>",
    unsafe_allow_html=True,
)
