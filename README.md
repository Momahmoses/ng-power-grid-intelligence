[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=Momahmoses%2Fng-power-grid-intelligence&branch=main&mainModule=app.py)

# ⚡ Nigeria Power Grid Outage Intelligence

Analytics platform for understanding Nigeria's chronic power supply crisis across 12 Distribution Companies (DisCos), using **PySpark**, **GIS spatial analysis**, **Azure Synapse Analytics**, and a **Streamlit** dashboard.

## Problem Statement
Nigeria generates only ~4,000 MW for a population of 220 million — compared to South Africa's 44,000 MW for 60 million. Outages average 12–20 hours per day. This platform helps NERC regulators, DisCos, and policy makers identify reliability patterns and prioritize renewable siting.

## Tech Stack
| Layer | Technology |
|---|---|
| Geospatial | GeoPandas, Folium HeatMap |
| Big Data | PySpark on Azure Databricks |
| Cloud | Azure Blob Storage, Azure Synapse Analytics, Azure Time Series Insights |
| Dashboard | Streamlit + Plotly |

## Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Dashboard Features
- Outage density heatmap + renewable site overlays
- Outage cause breakdown bar chart
- Per-state supply hours vs 12-hr target
- Solar vs Wind potential scatter (renewable siting)
- DisCo reliability comparison table (MTTR, customers affected)

## Data Sources (Production)
- **NERC** — Nigerian Electricity Regulatory Commission
- **TCN** — Transmission Company of Nigeria grid data
- **12 DisCos** — Operational outage logs
- **World Bank ESMAP** — Solar/wind resource data
