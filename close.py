import streamlit as st
import folium
from streamlit_folium import st_folium
import geopandas as gpd
import pandas as pd

# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(layout="wide")
st.markdown('<h1 style="color:black;">🌍 Pachaimalai Hills Villages - AI Analysis Map</h1>', unsafe_allow_html=True)
st.markdown(
    """
    <style>
    .stApp {
        background-color: white;
    }
    /* Additional CSS to control map width */
    .stDeckGlJsonChart {
        width: 100% !important;
    }
    .element-container {
        max-width: 100% !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Load GeoJSON and AI dataset
# -----------------------------
geojson_path = "D:/villages.geojson"
csv_path = "D:/15_villages_updated.csv"

gdf = gpd.read_file(geojson_path)
ai_data = pd.read_csv(csv_path)

# -----------------------------
# Normalize village names for matching
# -----------------------------
name_map = {
    "Suklampatti Kombai": "Suklampatti",
    "Kovilpatti (hill)": "Kovilpatti",
    "Pudur (hill)": "Pudur",
    "Sirumugai": "Sirumugai Tribal Hamlets",
    "Irungalur": "Irungalur Tribal Settlements",
    "Moolakadu": "Moolakadu Tribal Hamlets",
}

gdf["Name_normalized"] = gdf["Name"].replace(name_map)
ai_data["Village_normalized"] = ai_data["Village"].str.strip()

# Merge datasets
gdf = gdf.merge(ai_data, left_on="Name_normalized", right_on="Village_normalized", how="left")

# -----------------------------
# Map setup
# -----------------------------
center = [gdf.geometry.y.mean(), gdf.geometry.x.mean()]
m = folium.Map(location=center, zoom_start=12, tiles=None)

# Google Satellite Hybrid (satellite + labels)
folium.TileLayer(
    tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
    attr=" ",
    name="Google Satellite with Labels",
    overlay=False,
    control=False
).add_to(m)

# -----------------------------
# Helper: color based on forest density
# -----------------------------
def forest_color(details):
    if pd.isna(details):
        return "gray"
    if "40–70%" in str(details):
        return "darkgreen"
    elif "<40%" in str(details):
        return "orange"
    else:
        return "lightgreen"

# -----------------------------
# Add markers with AI popups
# -----------------------------
for _, row in gdf.iterrows():
    popup_html = f"""
    <b>{row['Name']}</b><br>
    Nadu: {row['Nadu']}<br><br>
    🌳 <b>Nearby Forest:</b> {row.get('Nearby Forest','N/A')}<br>
    {row.get('Forest Details','N/A')}<br><br>
    💧 <b>Water Bodies:</b> {row.get('Water Bodies','N/A')}<br>
    {row.get('Water Bodies Details','N/A')}<br><br>
    🦋 <b>Biodiversity Zone:</b> {row.get('Biodiversity Zone','N/A')}<br>
    {row.get('Biodiversity Details','N/A')}
    """
    
    folium.Marker(
        location=[row.geometry.y, row.geometry.x],
        popup=folium.Popup(popup_html, max_width=400),
        tooltip=row['Name'],
        icon=folium.Icon(color="green", icon="leaf")
    ).add_to(m)

    folium.CircleMarker(
        location=[row.geometry.y, row.geometry.x],
        radius=8,
        color=forest_color(row.get("Forest Details")),
        fill=True,
        fill_opacity=0.6,
        tooltip=row["Name"]
    ).add_to(m)
m.get_root().html.add_child(
    folium.Element("<style>.leaflet-control-attribution {display:none !important;}</style>")
)
# -----------------------------
# Render map in Streamlit
# -----------------------------
st_folium(m, width=1200, height=700)
