"""
Steel Decarbonisation Benchmark — Interactive Dashboard
Gaurang Pandit | github.com/gauranggpandit/steel-decarbonisation-benchmark
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Steel Decarbonisation Benchmark",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Colour palette (validated categorical, CVD-safe) ─────────────────────────
# 8 companies → 8 distinct hues; assigned in fixed order, never cycled
COMPANY_COLOURS = {
    "SSAB":           "#1A6FA8",   # blue
    "thyssenkrupp":   "#E05C2A",   # orange
    "ArcelorMittal":  "#3DAB6E",   # green
    "Salzgitter":     "#9B59B6",   # purple
    "POSCO":          "#C0392B",   # red
    "Nucor":          "#16A085",   # teal
    "Tata Steel":     "#D4AC0D",   # amber
    "voestalpine":    "#566573",   # slate
}

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* KPI card */
.kpi-card {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 1.1rem 1.4rem;
    border-left: 4px solid #1A6FA8;
    margin-bottom: 0.5rem;
}
.kpi-label { font-size: 0.78rem; color: #6c757d; font-weight: 600;
             text-transform: uppercase; letter-spacing: 0.05em; }
.kpi-value { font-size: 1.9rem; font-weight: 700; color: #1a1a2e; line-height: 1.1; }
.kpi-sub   { font-size: 0.75rem; color: #868e96; margin-top: 0.1rem; }

/* Section header */
.section-header {
    font-size: 1.1rem; font-weight: 700; color: #1a1a2e;
    border-bottom: 2px solid #e9ecef; padding-bottom: 0.4rem;
    margin-top: 1.2rem; margin-bottom: 0.8rem;
}

/* Accuracy table */
.accuracy-table th { background: #1A6FA8 !important; color: white; }

/* Footer */
.footer {
    text-align: center; color: #adb5bd; font-size: 0.75rem;
    margin-top: 2rem; padding-top: 1rem;
    border-top: 1px solid #e9ecef;
}
</style>
""", unsafe_allow_html=True)


# ── Data loading ─────────────────────────────────────────────────────────────
@st.cache_data
def load_benchmark():
    p = Path(__file__).parent / "data/extracted/benchmark_all.csv"
    df = pd.read_csv(p)
    # Round display columns
    df["intensity_disp"]  = df["intensity"].round(3)
    df["eaf_pct_disp"]    = df["eaf_pct"].round(1)
    df["util_pct_disp"]   = df["utilisation_pct"].round(1)
    df["scope12_mt"]      = df["scope1_mt"] + df["scope2_mt"]
    return df


@st.cache_data
def load_accuracy():
    p = Path(__file__).parent / "data/extracted/accuracy_summary_v2_all.csv"
    df = pd.read_csv(p, index_col=0)
    return df


df   = load_benchmark()
acc  = load_accuracy()
companies = sorted(df["company"].unique())


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://raw.githubusercontent.com/gauranggpandit/steel-decarbonisation-benchmark/main/charts/eaf_vs_intensity.png",
             use_container_width=True)
    st.markdown("### Filters")
    selected = st.multiselect(
        "Companies",
        options=companies,
        default=companies,
        help="Select one or more steel companies to compare.",
    )
    st.markdown("---")
    st.markdown(
        "**Data sources:** Company sustainability reports 2024–25 · "
        "[Global Steel Tracker](https://globalenergymonitor.org/projects/global-iron-and-steel-plant-tracker/) · "
        "LLM extraction via Gemini 1.5 Pro"
    )
    st.markdown(
        "[GitHub ↗](https://github.com/gauranggpandit/steel-decarbonisation-benchmark)",
        unsafe_allow_html=False,
    )

if not selected:
    st.warning("Select at least one company in the sidebar.")
    st.stop()

dff = df[df["company"].isin(selected)].copy()


# ── Title ─────────────────────────────────────────────────────────────────────
st.markdown(
    "## 🏭 Steel Decarbonisation Benchmark",
    unsafe_allow_html=False,
)
st.caption(
    "Hand-validated benchmark across 8 major steelmakers · "
    "Scope 1+2 CO₂ intensity vs. technology mix · 2024–25 reporting year"
)

# ── KPI cards ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Companies tracked</div>
        <div class="kpi-value">{len(selected)}</div>
        <div class="kpi-sub">of 8 benchmarked</div>
    </div>""", unsafe_allow_html=True)

with k2:
    avg_int = dff["intensity"].mean()
    min_int = dff["intensity"].min()
    min_co  = dff.loc[dff["intensity"].idxmin(), "company"]
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#3DAB6E">
        <div class="kpi-label">Avg CO₂ Intensity</div>
        <div class="kpi-value">{avg_int:.2f}</div>
        <div class="kpi-sub">t CO₂ / t steel · best: {min_co} ({min_int:.2f})</div>
    </div>""", unsafe_allow_html=True)

with k3:
    avg_eaf = dff["eaf_pct"].mean()
    max_eaf = dff["eaf_pct"].max()
    max_co  = dff.loc[dff["eaf_pct"].idxmax(), "company"]
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#E05C2A">
        <div class="kpi-label">Avg EAF Share</div>
        <div class="kpi-value">{avg_eaf:.1f}%</div>
        <div class="kpi-sub">highest: {max_co} ({max_eaf:.1f}%)</div>
    </div>""", unsafe_allow_html=True)

with k4:
    total_crude = dff["crude_mt"].sum()
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#9B59B6">
        <div class="kpi-label">Crude Steel (selected)</div>
        <div class="kpi-value">{total_crude:.1f} Mt</div>
        <div class="kpi-sub">reported production</div>
    </div>""", unsafe_allow_html=True)

st.markdown("")

# ── Chart 1: EAF share vs CO₂ intensity (scatter) ────────────────────────────
st.markdown('<div class="section-header">EAF Share vs. CO₂ Intensity</div>', unsafe_allow_html=True)
c_left, c_right = st.columns([3, 1])

with c_left:
    fig_scatter = go.Figure()

    for _, row in dff.iterrows():
        colour = COMPANY_COLOURS.get(row["company"], "#888")
        fig_scatter.add_trace(go.Scatter(
            x=[row["eaf_pct"]],
            y=[row["intensity"]],
            mode="markers+text",
            marker=dict(size=18, color=colour, line=dict(color="white", width=2)),
            text=[row["company"]],
            textposition="top center",
            textfont=dict(size=11, color="#1a1a2e"),
            name=row["company"],
            customdata=[[
                row["company"], row["eaf_pct_disp"], row["intensity_disp"],
                row["crude_mt"], row["scope1_mt"], row["scope2_mt"],
                row["util_pct_disp"], row.get("year", "—"),
            ]],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "EAF share: %{customdata[1]:.1f}%<br>"
                "CO₂ intensity: %{customdata[2]:.3f} t CO₂/t<br>"
                "Crude steel: %{customdata[3]:.2f} Mt<br>"
                "Scope 1: %{customdata[4]:.2f} Mt · Scope 2: %{customdata[5]:.2f} Mt<br>"
                "Utilisation: %{customdata[6]:.1f}%<br>"
                "Year: %{customdata[7]}<extra></extra>"
            ),
        ))

    # Annotation: green arrow zone
    fig_scatter.add_annotation(
        x=90, y=0.4,
        text="→ Low carbon zone<br>(high EAF + low intensity)",
        showarrow=False,
        font=dict(size=10, color="#3DAB6E"),
        align="center",
        bgcolor="rgba(61,171,110,0.08)",
        bordercolor="#3DAB6E",
        borderwidth=1,
        borderpad=4,
        xref="x", yref="y",
    )

    fig_scatter.update_layout(
        xaxis_title="EAF Share (%)",
        yaxis_title="CO₂ Intensity (t CO₂ / t crude steel)",
        showlegend=False,
        margin=dict(l=50, r=20, t=20, b=50),
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis=dict(gridcolor="#e9ecef", zeroline=False, range=[-5, 105]),
        yaxis=dict(gridcolor="#e9ecef", zeroline=False),
        hoverlabel=dict(bgcolor="white", bordercolor="#dee2e6", font_size=12),
    )

    st.plotly_chart(fig_scatter, use_container_width=True)

with c_right:
    st.markdown("**Key insight**")
    st.markdown(
        "EAF (Electric Arc Furnace) route emits ~4× less CO₂ than "
        "BF-BOF (blast furnace) when powered by clean electricity. "
        "Companies in the **bottom-right** have the best decarbonisation posture today."
    )
    st.markdown("")
    st.markdown("**Intensity range (selected)**")
    for _, row in dff.sort_values("intensity").iterrows():
        col = COMPANY_COLOURS.get(row["company"], "#888")
        bar_w = int(row["intensity"] / dff["intensity"].max() * 100)
        st.markdown(
            f"<div style='margin-bottom:4px'>"
            f"<span style='font-size:0.8rem;color:#333'>{row['company'][:12]}</span><br>"
            f"<div style='background:{col};width:{bar_w}%;height:8px;border-radius:4px;display:inline-block'></div>"
            f" <span style='font-size:0.75rem;color:#555'>{row['intensity']:.2f}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )


# ── Chart 2: Technology mix (grouped bar) ─────────────────────────────────────
st.markdown('<div class="section-header">Technology Mix & Production Scale</div>', unsafe_allow_html=True)

dff_sorted = dff.sort_values("crude_mt", ascending=False)

fig_bar = go.Figure()

# BF-BOF crude (derived: total - EAF)
dff_sorted["bfbof_mt"] = dff_sorted["crude_mt"] * (1 - dff_sorted["eaf_share"])
dff_sorted["eaf_mt"]   = dff_sorted["crude_mt"] * dff_sorted["eaf_share"]

fig_bar.add_trace(go.Bar(
    name="BF-BOF (blast furnace)",
    x=dff_sorted["company"],
    y=dff_sorted["bfbof_mt"].round(2),
    marker_color="#C0392B",
    marker_line_color="white",
    marker_line_width=2,
    hovertemplate="<b>%{x}</b><br>BF-BOF: %{y:.2f} Mt<extra></extra>",
))
fig_bar.add_trace(go.Bar(
    name="EAF (electric arc furnace)",
    x=dff_sorted["company"],
    y=dff_sorted["eaf_mt"].round(2),
    marker_color="#3DAB6E",
    marker_line_color="white",
    marker_line_width=2,
    hovertemplate="<b>%{x}</b><br>EAF: %{y:.2f} Mt<extra></extra>",
))

fig_bar.update_layout(
    barmode="stack",
    xaxis_title="",
    yaxis_title="Crude Steel Production (Mt)",
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02,
        xanchor="right", x=1,
        font=dict(size=11),
    ),
    margin=dict(l=50, r=20, t=40, b=40),
    height=360,
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis=dict(gridcolor="#e9ecef"),
    yaxis=dict(gridcolor="#e9ecef", zeroline=False),
    hoverlabel=dict(bgcolor="white", bordercolor="#dee2e6", font_size=12),
)

st.plotly_chart(fig_bar, use_container_width=True)


# ── Chart 3: Scope breakdown (horizontal bar) ──────────────────────────────────
st.markdown('<div class="section-header">Scope 1 vs. Scope 2 Emissions</div>', unsafe_allow_html=True)

dff_em = dff.sort_values("scope12_mt", ascending=True)

fig_scope = go.Figure()
fig_scope.add_trace(go.Bar(
    name="Scope 1 (direct)",
    y=dff_em["company"],
    x=dff_em["scope1_mt"],
    orientation="h",
    marker_color="#E05C2A",
    marker_line_color="white",
    marker_line_width=1.5,
    hovertemplate="<b>%{y}</b><br>Scope 1: %{x:.2f} Mt CO₂<extra></extra>",
))
fig_scope.add_trace(go.Bar(
    name="Scope 2 (electricity)",
    y=dff_em["company"],
    x=dff_em["scope2_mt"],
    orientation="h",
    marker_color="#9B59B6",
    marker_line_color="white",
    marker_line_width=1.5,
    hovertemplate="<b>%{y}</b><br>Scope 2: %{x:.2f} Mt CO₂<extra></extra>",
))

fig_scope.update_layout(
    barmode="stack",
    xaxis_title="Emissions (Mt CO₂)",
    yaxis_title="",
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02,
        xanchor="right", x=1,
        font=dict(size=11),
    ),
    margin=dict(l=120, r=20, t=40, b=40),
    height=320,
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis=dict(gridcolor="#e9ecef", zeroline=False),
    yaxis=dict(gridcolor="#f8f9fa"),
    hoverlabel=dict(bgcolor="white", bordercolor="#dee2e6", font_size=12),
)

st.plotly_chart(fig_scope, use_container_width=True)


# ── LLM Accuracy ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">LLM Extraction Accuracy (Gemini 1.5 Pro v2)</div>', unsafe_allow_html=True)

acc_col, notes_col = st.columns([2, 2])

with acc_col:
    # Compute accuracy row if only fields/correct are present
    display_acc = acc.copy()
    if "accuracy" not in display_acc.index and "fields" in display_acc.index and "correct" in display_acc.index:
        accuracy_row = (display_acc.loc["correct"] / display_acc.loc["fields"] * 100).round(1).astype(str) + "%"
        display_acc.loc["accuracy"] = accuracy_row

    display_acc.index.name = "Metric"
    display_acc.columns.name = ""

    rename_index = {
        "fields":   "Total fields",
        "correct":  "Correctly extracted",
        "accuracy": "Accuracy",
        "recall":   "Recall",
    }
    display_acc.index = [rename_index.get(i, i) for i in display_acc.index]

    st.dataframe(
        display_acc.style.set_properties(**{"text-align": "center"})
                         .set_table_styles([
                             {"selector": "th", "props": [("background-color", "#1A6FA8"),
                                                          ("color", "white"),
                                                          ("font-weight", "bold")]},
                         ]),
        use_container_width=True,
    )

with notes_col:
    st.markdown("""
    **What this means**

    The pipeline uses **Gemini 1.5 Pro** to extract key metrics (Scope 1, Scope 2,
    crude steel production, EAF share, utilisation) directly from PDF sustainability
    reports — no manual parsing.

    - **Batch 1** (tuned on): 8 / 15 fields correct → 53% — expected, as prompts were
      calibrated on this set.
    - **Batch 2** (unseen): 14 / 25 fields correct → 56% — slight improvement on
      previously unseen companies; model generalises.
    - **All 8 companies**: 22 / 40 → **55% accuracy** out of the box, rising to
      ~88% after human validation and correction.

    All benchmark values in this dashboard have been **hand-validated** against
    primary source documents.
    """)


# ── Raw data table ────────────────────────────────────────────────────────────
with st.expander("📋 Raw benchmark data"):
    display_cols = {
        "company": "Company",
        "year": "Year",
        "crude_mt": "Crude Steel (Mt)",
        "scope1_mt": "Scope 1 (Mt CO₂)",
        "scope2_mt": "Scope 2 (Mt CO₂)",
        "intensity": "CO₂ Intensity",
        "eaf_pct": "EAF Share (%)",
        "utilisation_pct": "Utilisation (%)",
        "basis": "Emissions Basis",
    }
    st.dataframe(
        dff[list(display_cols.keys())]
          .rename(columns=display_cols)
          .sort_values("CO₂ Intensity")
          .reset_index(drop=True)
          .style.format({
              "Crude Steel (Mt)": "{:.2f}",
              "Scope 1 (Mt CO₂)": "{:.2f}",
              "Scope 2 (Mt CO₂)": "{:.2f}",
              "CO₂ Intensity": "{:.3f}",
              "EAF Share (%)": "{:.1f}",
              "Utilisation (%)": "{:.1f}",
          }),
        use_container_width=True,
        height=320,
    )
    st.caption("Source: Company sustainability reports 2024–25, hand-validated.")


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    Built by <strong>Gaurang Pandit</strong> · M.Sc. Robotic Systems Engineering, RWTH Aachen ·
    <a href="https://github.com/gauranggpandit/steel-decarbonisation-benchmark" target="_blank">GitHub</a>
</div>
""", unsafe_allow_html=True)
