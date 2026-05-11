"""
Nigeria Power Grid Outage Intelligence — Streamlit Dashboard
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import folium
from streamlit_folium import st_folium
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from data.generate_data import generate_outage_logs, generate_power_supply_stats, generate_renewable_sites
from gis.spatial_analysis import build_outage_map

st.set_page_config(page_title="NG Power Grid Intelligence", page_icon="⚡", layout="wide")
st.markdown("""
<style>
.kpi{background:#1a1a2e;color:white;padding:14px;border-radius:8px;text-align:center;border-left:4px solid #ffd600;}
.kpi-val{font-size:1.9rem;font-weight:700;}
.kpi-lbl{font-size:.8rem;opacity:.8;}
</style>""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    return generate_outage_logs(2000), generate_power_supply_stats(), generate_renewable_sites()


def main():
    outages_df, supply_df, renewables_df = load_data()
    outages_df["timestamp"] = pd.to_datetime(outages_df["timestamp"])
    supply_df["month"] = pd.to_datetime(supply_df["month"])

    with st.sidebar:
        st.title("⚡ Power Grid Intel")
        st.caption("Nigeria Outage Analytics")
        st.divider()
        disco_filter = st.multiselect(
            "DisCo", outages_df["disco"].unique().tolist(),
            default=outages_df["disco"].unique().tolist()[:6]
        )
        cause_filter = st.multiselect(
            "Outage Cause", outages_df["cause"].unique().tolist(),
            default=outages_df["cause"].unique().tolist()
        )
        st.divider()
        st.markdown("**Azure Services**")
        st.success("Azure Synapse Analytics")
        st.info("Azure Databricks")
        st.warning("Azure Time Series Insights")

    filtered = outages_df[
        outages_df["disco"].isin(disco_filter) &
        outages_df["cause"].isin(cause_filter)
    ]

    st.title("⚡ Nigeria Power Grid Outage Intelligence")
    st.caption("Outage pattern mining · Renewable siting · DisCo reliability · GIS + PySpark + Azure Synapse")
    st.divider()

    c1, c2, c3, c4 = st.columns(4)
    avg_supply = supply_df["avg_hours_per_day"].mean()
    total_outages = len(filtered)
    avg_mttr = filtered["duration_hours"].mean()
    total_mw_lost = filtered["mw_lost"].sum()
    for col, val, lbl in zip(
        [c1, c2, c3, c4],
        [f"{avg_supply:.1f} hrs/day", total_outages, f"{avg_mttr:.1f} hrs", f"{total_mw_lost:,.0f} MW"],
        ["Avg Grid Supply", "Total Outages", "Avg MTTR", "Total MW Lost"]
    ):
        col.markdown(f'<div class="kpi"><div class="kpi-val">{val}</div>'
                     f'<div class="kpi-lbl">{lbl}</div></div>', unsafe_allow_html=True)

    st.divider()
    col_map, col_chart = st.columns([3, 2])

    with col_map:
        st.subheader("🗺 Outage Density & Renewable Sites")
        m = build_outage_map(filtered, renewables_df)
        st_folium(m, width=700, height=460)

    with col_chart:
        st.subheader("📊 Outages by Cause")
        cause_counts = filtered["cause"].value_counts().reset_index()
        cause_counts.columns = ["cause", "count"]
        fig = px.bar(cause_counts, x="count", y="cause", orientation="h",
                     color="count", color_continuous_scale="YlOrRd",
                     labels={"count": "Outage Count", "cause": ""},
                     height=460)
        fig.update_layout(coloraxis_showscale=False,
                          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          margin=dict(l=0, r=10, t=5, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    col_supply, col_renewable = st.columns(2)

    with col_supply:
        st.subheader("🔋 Avg Supply Hours by State")
        state_supply = supply_df.groupby("state")["avg_hours_per_day"].mean().sort_values()
        fig_s = px.bar(state_supply.reset_index(), x="avg_hours_per_day", y="state",
                       orientation="h", color="avg_hours_per_day",
                       color_continuous_scale="RdYlGn",
                       labels={"avg_hours_per_day": "Hours/Day", "state": ""})
        fig_s.add_vline(x=12, line_dash="dash", line_color="white",
                        annotation_text="12hr target")
        fig_s.update_layout(coloraxis_showscale=False,
                            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                            margin=dict(l=0, r=0, t=5, b=0))
        st.plotly_chart(fig_s, use_container_width=True)

    with col_renewable:
        st.subheader("☀ Renewable Siting Potential")
        fig_r = px.scatter(
            renewables_df, x="solar_potential_mw", y="wind_potential_mw",
            color="suitability_score", size="suitability_score",
            hover_name="state", size_max=30,
            color_continuous_scale="Viridis",
            labels={"solar_potential_mw": "Solar Potential (MW)",
                    "wind_potential_mw": "Wind Potential (MW)"},
        )
        fig_r.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                            margin=dict(l=0, r=0, t=5, b=0))
        st.plotly_chart(fig_r, use_container_width=True)

    st.divider()
    st.subheader("📋 DisCo Reliability Summary")
    disco_stats = (
        filtered.groupby("disco")
        .agg(
            outage_count=("outage_id", "count"),
            avg_mttr_hrs=("duration_hours", "mean"),
            total_customers=("customers_affected", "sum"),
            total_mw_lost=("mw_lost", "sum"),
        )
        .round(2).reset_index().sort_values("outage_count", ascending=False)
    )
    st.dataframe(
        disco_stats.style.background_gradient(subset=["avg_mttr_hrs"], cmap="RdYlGn_r"),
        use_container_width=True, height=280,
    )
    st.caption("Data: Synthetic — replace with NERC, PHCN/DisCo operational data. "
               "Pipeline: Azure Databricks PySpark + Azure Synapse Analytics.")


if __name__ == "__main__":
    main()
