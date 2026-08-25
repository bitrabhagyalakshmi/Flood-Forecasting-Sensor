"""
Main Streamlit Application: AI Flood Forecasting & Disaster-Response Sensor Placement System.
Krishna–Godavari River Basins.
"""

import sys
from pathlib import Path
import streamlit as st

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard import render_dashboard_overview
from frontend.components.forecast import render_flood_forecast_component
from frontend.components.risk_map import render_risk_map_component
from frontend.components.sensor_map import render_sensor_placement_component
from frontend.components.communication_network import render_communication_network_component
from frontend.components.disaster_response import render_disaster_response_component
from frontend.components.system_performance import render_system_performance_component
from frontend.components.live_telemetry import render_live_telemetry_component
from frontend.components.dam_simulation import render_dam_simulation_component
from frontend.components.evacuation_planner import render_evacuation_planner_component
from frontend.components.citizen_alerts import render_citizen_alerts_component


# Page Configuration
st.set_page_config(
    page_title="Krishna-Godavari Flood AI & Sensor Command",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    .stMetric {
        background-color: #F8FAFC;
        padding: 12px 16px;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
    }
    h1, h2, h3 {
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
        color: #0F172A;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar Navigation
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/flood.png", width=64)
    st.markdown("### 🌊 Krishna–Godavari")
    st.markdown("**AI Flood & Sensor Command**")
    st.caption("Coupled Hydrological & Spatial Intelligence")
    st.markdown("---")

    selected_page = st.radio(
        "Navigation",
        [
            "🏠 Executive Overview",
            "📲 Citizen & Device Alert Dispatch",
            "📡 Live IoT Sensor Telemetry",
            "🌧️ Flood Forecasting Simulator",
            "🌊 Dam Cascade & Spillway Simulator",
            "🗺️ Basin Flood Risk Map",
            "📡 Sensor Placement Optimizer",
            "📶 Communication Network",
            "🚨 Dynamic Coupled Response",
            "🚶 Evacuation Routes & Shelters",
            "📈 System Performance & ML",
        ],
        index=0,
    )

    st.markdown("---")
    st.markdown("#### 📍 Operational Status")
    st.success("🟢 ML Models: Active (XGBoost / Ridge)")
    st.info("🟢 Citizen Registry: 60 Geofenced Sectors")
    st.info("🟢 Telemetry Gateways: 5 Active")
    st.info("🟢 IoT Sensors: 60 Stream Channels")
    st.caption("Basin: Krishna & Godavari | Version 1.3.0")


# Routing
if selected_page == "🏠 Executive Overview":
    render_dashboard_overview()

elif selected_page == "📲 Citizen & Device Alert Dispatch":
    render_citizen_alerts_component()

elif selected_page == "📡 Live IoT Sensor Telemetry":
    render_live_telemetry_component()

elif selected_page == "🌧️ Flood Forecasting Simulator":
    render_flood_forecast_component()

elif selected_page == "🌊 Dam Cascade & Spillway Simulator":
    render_dam_simulation_component()

elif selected_page == "🗺️ Basin Flood Risk Map":
    render_risk_map_component()

elif selected_page == "📡 Sensor Placement Optimizer":
    render_sensor_placement_component()

elif selected_page == "📶 Communication Network":
    render_communication_network_component()

elif selected_page == "🚨 Dynamic Coupled Response":
    render_disaster_response_component()

elif selected_page == "🚶 Evacuation Routes & Shelters":
    render_evacuation_planner_component()

elif selected_page == "📈 System Performance & ML":
    render_system_performance_component()
