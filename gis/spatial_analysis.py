"""GIS: outage density map, renewable siting analysis, grid coverage visualization."""
import pandas as pd
import numpy as np
import geopandas as gpd
from shapely.geometry import Point
import folium
from folium.plugins import HeatMap
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data.generate_data import generate_outage_logs, generate_renewable_sites


def build_outage_map(outages_df: pd.DataFrame, renewables_df: pd.DataFrame) -> folium.Map:
    m = folium.Map(location=[9.08, 8.67], zoom_start=6, tiles="CartoDB dark_matter")

    heat = [[r.lat, r.lon, r.duration_hours] for _, r in outages_df.iterrows()]
    HeatMap(heat, radius=16, blur=14, min_opacity=0.3,
            gradient={"0.2": "yellow", "0.5": "orange", "1.0": "red"}).add_to(m)

    for _, row in renewables_df.iterrows():
        color = "#f9a825" if row["solar_potential_mw"] > 200 else "#66bb6a"
        folium.CircleMarker(
            location=[row.lat, row.lon],
            radius=max(5, row["suitability_score"] * 18),
            color=color, fill=True, fill_opacity=0.75,
            popup=(f"<b>{row['state']}</b><br>"
                   f"Solar: {row['solar_potential_mw']} MW<br>"
                   f"Wind: {row['wind_potential_mw']} MW<br>"
                   f"Suitability: {row['suitability_score']:.2f}"),
            tooltip=f"{row['state']} - Renewable Site",
        ).add_to(m)
    return m


if __name__ == "__main__":
    outages = generate_outage_logs(500)
    renewables = generate_renewable_sites()
    m = build_outage_map(outages, renewables)
    os.makedirs("app", exist_ok=True)
    m.save("app/power_map.html")
    print("Map saved.")
