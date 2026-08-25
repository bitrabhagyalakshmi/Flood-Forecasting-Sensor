"""
Interactive Flood Risk Map Generator using Folium.
Overlays sub-basin risk heatmaps, river gauge stations, and candidate vulnerability anchors.
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
import folium
from folium.plugins import HeatMap

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.constants import MONITORING_STATIONS, RISK_COLOR_MAP
from sensor_placement.generate_locations import get_candidate_locations


def create_flood_risk_map(
    forecast_results: List[Dict[str, Any]] = None,
    candidate_locations_df=None,
    center_lat: float = 17.2,
    center_lon: float = 79.5,
    zoom_start: int = 7,
) -> folium.Map:
    """
    Builds an interactive Folium map displaying flood risk zones,
    river stations, and predicted vulnerability across Krishna & Godavari basins.
    """
    if candidate_locations_df is None:
        candidate_locations_df = get_candidate_locations()

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom_start,
        tiles="CartoDB positron",
        control_scale=True,
    )

    # 1. Monitoring Stations Overlay
    for st in MONITORING_STATIONS:
        html_popup = f"""
        <div style="font-family: Arial; min-width: 220px;">
            <h4 style="margin:0; color:#1E3A8A;">🌊 {st['name']}</h4>
            <p style="margin:4px 0 2px 0; font-size:12px; color:#555;"><b>Basin:</b> {st['basin']}</p>
            <p style="margin:2px 0; font-size:12px; color:#555;"><b>Sub-basin:</b> {st['sub_basin']}</p>
            <hr style="margin:6px 0; border:0; border-top:1px solid #ddd;" />
            <p style="margin:2px 0; font-size:12px;"><b>Warning Level:</b> <span style="color:#D97706;">{st['warning_level']} m</span></p>
            <p style="margin:2px 0; font-size:12px;"><b>Danger Level:</b> <span style="color:#DC2626;">{st['danger_level']} m</span></p>
            <p style="margin:2px 0; font-size:11px; color:#777;">Max Discharge: {st['historical_max_discharge']:,} cusecs</p>
        </div>
        """
        folium.Marker(
            location=[st["lat"], st["lon"]],
            popup=folium.Popup(html_popup, max_width=300),
            tooltip=f"Station: {st['name']} (Danger: {st['danger_level']}m)",
            icon=folium.Icon(color="darkblue", icon="tint", prefix="fa"),
        ).add_to(m)

    # 2. Risk Points / Forecasted Locations Overlay
    if forecast_results:
        # Create heatmap data [lat, lon, weight]
        heat_data = []
        for f in forecast_results:
            prob = f.get("flood_probability", 0.5)
            # Find coordinates
            row_match = candidate_locations_df[candidate_locations_df["location_id"] == f["location_id"]]
            if not row_match.empty:
                lat = row_match.iloc[0]["lat"]
                lon = row_match.iloc[0]["lon"]
                heat_data.append([lat, lon, prob])

                color = f.get("risk_color", "#10B981")
                risk_label = f.get("risk_label", "LOW")
                water_lvl = f.get("expected_water_level_m", 3.0)

                html_marker = f"""
                <div style="font-family: Arial; min-width: 200px;">
                    <h4 style="margin:0; color:{color};">📍 {f['name']}</h4>
                    <p style="margin:3px 0; font-size:12px; color:#444;"><b>Sub-Basin:</b> {f['sub_basin']}</p>
                    <p style="margin:3px 0; font-size:12px;"><b>Risk Level:</b> <b style="color:{color};">{risk_label}</b></p>
                    <p style="margin:3px 0; font-size:12px;"><b>Flood Probability:</b> {prob * 100:.1f}%</p>
                    <p style="margin:3px 0; font-size:12px;"><b>Expected Water Level:</b> {water_lvl:.2f} m</p>
                </div>
                """
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=8 + int(prob * 10),
                    popup=folium.Popup(html_marker, max_width=300),
                    tooltip=f"{f['name']} | Risk: {risk_label} ({prob*100:.0f}%)",
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.75,
                    weight=2,
                ).add_to(m)

        if heat_data:
            HeatMap(heat_data, radius=22, blur=15, min_opacity=0.35).add_to(m)
    else:
        # Default baseline risk markers
        for _, row in candidate_locations_df.iterrows():
            risk = row["baseline_risk_score"]
            color = "#EF4444" if risk >= 0.8 else ("#F59E0B" if risk >= 0.55 else "#10B981")
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=8,
                popup=f"{row['name']} (Baseline Risk: {risk*100:.0f}%)",
                tooltip=row["name"],
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
            ).add_to(m)

    return m