"""
Nairobi Moving Operations - Executive Dashboard
Run from the project root:  streamlit run visualizations/app.py
Data: synthetic dataset prepared for the AReL Data Science Capstone.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------- branding
ORANGE, BLUE, REDWOOD, COAL, TAN = "#ffa500", "#05668d", "#af5a5a", "#1e3032", "#edede0"
GRID = "#d9d9c8"

st.set_page_config(page_title="Nairobi Moving Operations", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Suez+One&family=Poppins:wght@400;500;600&display=swap');
    html, body, [class*="css"], .stApp {{ font-family: 'Poppins', sans-serif; color: {COAL}; }}
    .stApp {{ background: {TAN}; }}
    h1, h2, h3 {{ font-family: 'Suez One', serif !important; font-weight: 400 !important; color: {COAL}; }}
    section[data-testid="stSidebar"] {{ background: {COAL}; }}
    section[data-testid="stSidebar"] * {{ color: {TAN} !important; }}
    .hero {{ background: {COAL}; padding: 28px 32px; border-left: 10px solid {ORANGE}; margin-bottom: 18px; }}
    .hero h1 {{ color: {TAN}; margin: 0; font-size: 2.1rem; }}
    .hero p {{ color: {TAN}; margin: 6px 0 0 0; opacity: .85; }}
    .kpi {{ background: #fff; border-top: 6px solid {BLUE}; padding: 14px 18px; }}
    .kpi.o {{ border-top-color: {ORANGE}; }} .kpi.r {{ border-top-color: {REDWOOD}; }}
    .kpi .v {{ font-family: 'Suez One', serif; font-size: 2rem; color: {BLUE}; line-height: 1.1; }}
    .kpi .l {{ font-weight: 600; font-size: .85rem; }}
    .kpi .d {{ font-size: .72rem; opacity: .75; }}
    .take {{ background: {COAL}; color: {TAN}; padding: 14px 20px; border-left: 8px solid {ORANGE}; margin-top: 8px; }}
    .take b {{ color: {ORANGE}; }}
    button[data-baseweb="tab"] {{ font-family: 'Poppins', sans-serif; font-weight: 600; }}
    </style>
    """,
    unsafe_allow_html=True,
)

PROPERTY_ORDER = ["Bedsitter", "1 Bedroom", "2 Bedroom", "3 Bedroom", "Townhouse", "4+ Bedroom"]
SERVICE_ORDER = ["Transport Only", "Packing & Moving", "Full-Service Move"]
SHEETS = ["Jobs", "Property_Details", "Job_Timing", "Job_Costs"]

# --------------------------------------------------------------------- data
ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "processed" / "nairobi_moving_operations_cleaned.xlsx"
RAW = ROOT / "data" / "raw" / "nairobi_moving_operations_dataset.xlsx"


@st.cache_data(show_spinner="Loading data...")
def load_data() -> pd.DataFrame:
    src = CLEAN if CLEAN.exists() else RAW
    if not src.exists():
        return pd.DataFrame()
    t = pd.read_excel(src, sheet_name=SHEETS)
    jobs = t["Jobs"].drop_duplicates(subset="job_id").copy()

    # Rebuild service_type from the raw file if the cleaned copy is damaged.
    jobs["service_type"] = jobs["service_type"].astype(str).str.strip().str.title()
    jobs["service_type"] = jobs["service_type"].replace({"Packing & Moving": "Packing & Moving"})
    if not jobs["service_type"].isin(SERVICE_ORDER).all() and RAW.exists():
        raw = pd.read_excel(RAW, sheet_name="Jobs").drop_duplicates(subset="job_id")
        fix = raw.set_index("job_id")["service_type"].astype(str).str.strip().str.title()
        jobs["service_type"] = jobs["job_id"].map(fix)

    df = (jobs.merge(t["Property_Details"], on="job_id")
              .merge(t["Job_Timing"], on="job_id")
              .merge(t["Job_Costs"], on="job_id"))
    df = df[df["job_status"] == "Completed"].copy()
    df["move_year"] = pd.to_datetime(df["move_date"]).dt.year
    df["quoted_amount_kes"] = pd.to_numeric(df["quoted_amount_kes"], errors="coerce")
    df.loc[df["actual_duration_hours"] < 0, "actual_duration_hours"] = np.nan
    df["duration_gap"] = df["actual_duration_hours"] - df["planned_duration_hours"]
    df["crew_gap"] = df["actual_crew_size"] - df["planned_crew_size"]
    return df


df = load_data()
if df.empty:
    st.error("Data not found. Place the workbook in data/processed/ (or data/raw/) and rerun.")
    st.stop()

# ------------------------------------------------------------------ sidebar
st.sidebar.markdown("### Filters")
props = st.sidebar.multiselect("Property", PROPERTY_ORDER, default=PROPERTY_ORDER)
svcs = st.sidebar.multiselect("Service", SERVICE_ORDER, default=SERVICE_ORDER)
years = sorted(df["move_year"].dropna().unique().astype(int))
yrs = st.sidebar.multiselect("Move year", years, default=years)
st.sidebar.caption("Completed jobs only. Synthetic data: findings describe a simulated business case.")

f = df[df["property_type"].isin(props) & df["service_type"].isin(svcs) & df["move_year"].isin(yrs)]
dur = f.dropna(subset=["planned_duration_hours", "actual_duration_hours"])
cost = f.dropna(subset=["actual_total_cost_kes", "actual_duration_hours"])
crew = f.dropna(subset=["planned_crew_size", "actual_crew_size"])
if dur.empty:
    st.warning("No jobs match these filters.")
    st.stop()


# ------------------------------------------------------------------ helpers
def style(fig: go.Figure, height: int = 360, title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(family="Suez One", size=18, color=COAL), x=0),
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#ffffff",
        font=dict(family="Poppins", color=COAL, size=12), margin=dict(l=10, r=10, t=50, b=10),
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


def avg_bar(d, col, value, order=None, title="", unit="h", highlight="max", horizontal=True, fmt=".2f"):
    g = d.groupby(col).agg(avg=(value, "mean"), n=(value, "count")).reset_index()
    if order:
        g = g[g[col].isin(order)].set_index(col).reindex([o for o in order if o in set(g[col])]).reset_index()
    pick = g["avg"].idxmax() if highlight == "max" else None
    colors = [ORANGE if i == pick else BLUE for i in g.index]
    labels = [f"{v:{fmt}}{unit}" for v in g["avg"]]
    x, y = (g["avg"], g[col].astype(str)) if horizontal else (g[col].astype(str), g["avg"])
    fig = go.Figure(go.Bar(x=x, y=y, orientation="h" if horizontal else "v", marker_color=colors,
                           text=labels, textposition="outside", customdata=g["n"],
                           hovertemplate="Average: %{text}<br>Jobs: %{customdata:,}<extra></extra>"))
    if horizontal:
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(range=[0, g["avg"].max() * 1.18])
    else:
        fig.update_yaxes(range=[0, g["avg"].max() * 1.18])
    return style(fig, title=title)


def takeaway(text: str):
    st.markdown(f'<div class="take"><b>What this means:</b> {text}</div>', unsafe_allow_html=True)


def kpi(col, value, label, desc, cls=""):
    col.markdown(f'<div class="kpi {cls}"><div class="v">{value}</div><div class="l">{label}</div>'
                 f'<div class="d">{desc}</div></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------- header
st.markdown(
    '<div class="hero"><h1>Why moves run long, and how to plan them better</h1>'
    '<p>Nairobi residential moving operations · Jan 2024 to Nov 2026 · amounts in KES</p></div>',
    unsafe_allow_html=True,
)

over = (dur["duration_gap"] > 0).mean() * 100
c = st.columns(5)
kpi(c[0], f"{len(f):,}", "Completed jobs", "In current filter")
kpi(c[1], f"{dur['planned_duration_hours'].mean():.2f} h", "Avg planned duration", "Per job, hours")
kpi(c[2], f"{dur['actual_duration_hours'].mean():.2f} h", "Avg actual duration", "Per job, hours", "o")
kpi(c[3], f"{over:.1f}%", "Jobs that overran plan", "Actual > planned", "r")
kpi(c[4], f"{cost['actual_total_cost_kes'].mean():,.0f}", "Avg actual cost (KES)", "Internal cost per job")
st.write("")

tab1, tab2, tab3, tab4 = st.tabs(["Planning accuracy", "What drives duration", "Access conditions", "Crew, vehicle & cost"])

# ----------------------------------------------------------------- tab 1
with tab1:
    l, r = st.columns(2)
    fig = go.Figure(go.Histogram(x=dur["duration_gap"], nbinsx=40, marker_color=BLUE))
    fig.add_vline(x=0, line_dash="dash", line_color=REDWOOD, annotation_text="On plan")
    fig.update_xaxes(title="Actual minus planned (hours)")
    fig.update_yaxes(title="Jobs")
    l.plotly_chart(style(fig, title="Most jobs run longer than planned"), width="stretch")

    g = dur.groupby("property_type")["duration_gap"].apply(lambda s: (s > 0).mean() * 100).reset_index(name="pct")
    g = g.set_index("property_type").reindex([p for p in PROPERTY_ORDER if p in set(g["property_type"])]).reset_index()
    fig = go.Figure(go.Bar(x=g["pct"], y=g["property_type"], orientation="h",
                           marker_color=[ORANGE if v == g["pct"].max() else BLUE for v in g["pct"]],
                           text=[f"{v:.0f}%" for v in g["pct"]], textposition="outside"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[0, 100], title="% of jobs over plan")
    r.plotly_chart(style(fig, title="Share of jobs over plan, by property"), width="stretch")
    takeaway(f"Planned hours average {dur['planned_duration_hours'].mean():.2f} vs {dur['actual_duration_hours'].mean():.2f} "
             f"actual (a median gap of {dur['duration_gap'].median():.2f} h). Estimates are short across the board, "
             "so recalibrating planned hours against completed jobs is the first fix.")

# ----------------------------------------------------------------- tab 2
with tab2:
    l, r = st.columns(2)
    l.plotly_chart(avg_bar(dur, "property_type", "actual_duration_hours", PROPERTY_ORDER,
                           title="Average duration by property type"), width="stretch")
    r.plotly_chart(avg_bar(dur, "service_type", "actual_duration_hours", SERVICE_ORDER,
                           title="Average duration by service type"), width="stretch")
    items = dur.dropna(subset=["estimated_item_count"]).copy()
    items["band"] = pd.cut(items["estimated_item_count"], [0, 20, 40, 60, 90],
                           labels=["1-20", "21-40", "41-60", "61-90"])
    corr = items["estimated_item_count"].corr(items["actual_duration_hours"])
    st.plotly_chart(avg_bar(items, "band", "actual_duration_hours", ["1-20", "21-40", "41-60", "61-90"],
                            title=f"Average duration by estimated item count (r = {corr:.2f})",
                            horizontal=False), width="stretch")
    takeaway("Service type and property size set the baseline, and estimated item count adds a clear signal. "
             "One flat estimate cannot fit a bedsitter transport job and a large full-service move; "
             "estimate by service type and property type together.")

# ----------------------------------------------------------------- tab 3
with tab3:
    side = st.radio("Location", ["Origin", "Destination"], horizontal=True).lower()
    lift_order = ["Ground Floor", "Available", "Restricted", "Unavailable"]
    park_order = ["Near Entrance", "Moderate Carry", "Long Carry", "Restricted"]
    l, r = st.columns(2)
    l.plotly_chart(avg_bar(dur, f"{side}_lift_access", "actual_duration_hours", lift_order,
                           title="Average duration by lift access"), width="stretch")
    r.plotly_chart(avg_bar(dur, f"{side}_parking_access", "actual_duration_hours", park_order,
                           title="Average duration by parking / carry distance"), width="stretch")
    good = dur[dur[f"{side}_lift_access"].isin(["Ground Floor", "Available"])]["actual_duration_hours"].mean()
    bad = dur[dur[f"{side}_lift_access"].isin(["Restricted", "Unavailable"])]["actual_duration_hours"].mean()
    takeaway(f"Where the {side} lift is restricted or unavailable, jobs average {bad:.2f} h versus {good:.2f} h with "
             "a lift or ground floor. Capture lift, parking and carry distance at booking so the estimate allows for them.")

# ----------------------------------------------------------------- tab 4
with tab4:
    l, r = st.columns(2)
    if not crew.empty:
        cnt = pd.cut(crew["crew_gap"], [-9, -0.5, 0.5, 9], labels=["Smaller than planned", "As planned", "Larger than planned"])
        shares = (cnt.value_counts(normalize=True).reindex(["Smaller than planned", "As planned", "Larger than planned"]) * 100)
        fig = go.Figure(go.Bar(x=shares.index, y=shares.values, marker_color=[REDWOOD, BLUE, ORANGE],
                               text=[f"{v:.1f}%" for v in shares.values], textposition="outside"))
        fig.update_yaxes(range=[0, 100], title="% of jobs")
        l.plotly_chart(style(fig, title="Actual crew versus planned crew"), width="stretch")
    r.plotly_chart(avg_bar(cost, "actual_crew_size", "actual_total_cost_kes", title="Average cost by actual crew size (KES)",
                           unit="", highlight="max", horizontal=False, fmt=",.0f"), width="stretch")
    l, r = st.columns(2)
    l.plotly_chart(avg_bar(cost, "actual_vehicle_type", "actual_total_cost_kes", ["1.5-Tonne", "3-Tonne", "7-Tonne"],
                           title="Average cost by actual vehicle (KES)", unit="", fmt=",.0f"), width="stretch")
    samp = cost.sample(min(len(cost), 2500), random_state=1)
    fig = go.Figure(go.Scatter(x=samp["actual_duration_hours"], y=samp["actual_total_cost_kes"], mode="markers",
                               marker=dict(color=BLUE, opacity=.35, size=5)))
    fig.update_xaxes(title="Actual duration (hours)")
    fig.update_yaxes(title="Actual cost (KES)")
    rr = cost["actual_duration_hours"].corr(cost["actual_total_cost_kes"])
    r.plotly_chart(style(fig, title=f"Longer jobs cost more (r = {rr:.2f})"), width="stretch")
    takeaway("Duration, crew size and cost rise together, but larger crews and trucks are assigned to harder jobs, "
             "so this is association, not proof that crew size causes cost. Log why crews change to learn which "
             "changes were avoidable.")

# ----------------------------------------------------------------- notes
with st.expander("Data notes and limitations"):
    st.markdown(
        "- Synthetic data for a simulated business case; not facts about the real Nairobi moving industry.\n"
        "- Completed jobs only. Duration figures use jobs with both planned and actual duration recorded; "
        "cost figures use jobs with actual total cost recorded.\n"
        "- Cost is internal operating cost, not the customer quote, so quote versus cost is not a margin.\n"
        "- Planned 5-Tonne vehicles map to actual 7-Tonne in the data; no fleet availability data, so no utilisation claims.\n"
        "- Correlations show association, not cause. Total recorded item volume showed no relationship with duration (r = 0.00)."
    )