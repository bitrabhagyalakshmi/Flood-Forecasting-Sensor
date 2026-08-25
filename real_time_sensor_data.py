"""
Real-Time Live IoT Sensor Telemetry Streaming & Anomaly Simulation Engine.
Generates dynamic time-series streams of ultrasonic water level, radar velocity,
tipping bucket rainfall, battery levels, and LoRaWAN wireless telemetry packets.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List
import numpy as np
import pandas as pd

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.constants import IOT_SENSOR_TYPES, SUB_BASINS
from sensor_placement.generate_locations import get_candidate_locations


class LiveTelemetryManager:
    """
    Manages live IoT telemetry streaming, simulated real-time sensor updates,
    and threshold alerting across the Krishna–Godavari sensor network.
    """

    def __init__(self):
        self.locations_df = get_candidate_locations()
        self.num_locations = len(self.locations_df)
        self._init_sensor_profiles()

    def _init_sensor_profiles(self):
        """Assigns sensor hardware configurations to candidate locations."""
        np.random.seed(42)
        profiles = []
        sensor_type_ids = [t["name"] for t in IOT_SENSOR_TYPES]

        for idx, row in self.locations_df.iterrows():
            stype = sensor_type_ids[idx % len(sensor_type_ids)]
            # Baseline normal water level based on distance and elevation
            base_wl = 2.8 if "Delta" in row["sub_basin"] or "Lower" in row["sub_basin"] else 1.8
            danger_wl = 7.0 if "Vijayawada" in row["name"] or "Bhadrachalam" in row["name"] else 5.5

            profiles.append({
                "sensor_id": f"SENS_{idx+1:03d}",
                "location_id": row["location_id"],
                "name": row["name"],
                "sub_basin": row["sub_basin"],
                "basin": row["basin"],
                "lat": row["lat"],
                "lon": row["lon"],
                "sensor_type": stype,
                "base_water_level_m": base_wl,
                "danger_threshold_m": danger_wl,
                "battery_health_pct": np.random.uniform(85.0, 99.0),
                "rssi_dbm": np.random.uniform(-92.0, -65.0),
                "packet_delivery_pct": np.random.uniform(97.5, 100.0),
            })
        self.sensor_profiles = profiles

    def generate_current_telemetry_snapshot(
        self,
        storm_surge_sub_basins: Dict[str, float] = None,
        base_rainfall_mm: float = 35.0,
    ) -> List[Dict[str, Any]]:
        """
        Generates an instantaneous live telemetry packet from every active sensor.
        """
        now = datetime.now()
        timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S IST")
        surge_map = storm_surge_sub_basins or {}

        telemetry_records = []
        for s in self.sensor_profiles:
            sb = s["sub_basin"]
            rain_val = surge_map.get(sb, base_rainfall_mm)
            
            # Fluctuation & surge simulation
            surge_mult = (rain_val / 40.0)
            noise = np.random.normal(0, 0.08)
            current_wl = s["base_water_level_m"] * surge_mult + noise
            current_wl = max(0.5, round(current_wl, 2))

            rate_change = round(np.random.uniform(-0.05, 0.35) if surge_mult > 1.5 else np.random.uniform(-0.1, 0.05), 2)
            rain_rate = round(rain_val * np.random.uniform(0.08, 0.18), 1)
            flow_vel = round(max(0.4, np.sqrt(current_wl) * np.random.uniform(1.2, 1.9)), 2)
            discharge_cusecs = int(max(4000, (current_wl ** 2.3) * np.random.uniform(9000, 16000)))
            soil_moist = min(100.0, round(50.0 + (rain_val * 0.22) + np.random.uniform(-2, 3), 1))

            # Status classification
            danger = s["danger_threshold_m"]
            if current_wl >= danger:
                status = "CRITICAL / OVERFLOW"
                status_color = "#EF4444"
            elif current_wl >= (danger - 1.2):
                status = "WARNING / SURGING"
                status_color = "#F59E0B"
            else:
                status = "ONLINE / NORMAL"
                status_color = "#10B981"

            telemetry_records.append({
                "timestamp": timestamp_str,
                "sensor_id": s["sensor_id"],
                "name": s["name"],
                "sub_basin": s["sub_basin"],
                "basin": s["basin"],
                "lat": s["lat"],
                "lon": s["lon"],
                "sensor_type": s["sensor_type"],
                "water_level_m": current_wl,
                "rate_of_change_m_hr": rate_change,
                "danger_threshold_m": danger,
                "instantaneous_rain_rate_mm_hr": rain_rate,
                "cumulative_rainfall_24h_mm": round(rain_val, 1),
                "flow_velocity_mps": flow_vel,
                "discharge_cusecs": discharge_cusecs,
                "soil_moisture_pct": soil_moist,
                "battery_pct": round(s["battery_health_pct"] - np.random.uniform(0, 0.5), 1),
                "signal_rssi_dbm": round(s["rssi_dbm"] + np.random.uniform(-1.5, 1.5), 1),
                "packet_delivery_pct": round(s["packet_delivery_pct"], 1),
                "sensor_status": status,
                "status_color": status_color,
            })
        return telemetry_records

    def generate_sensor_time_series(
        self,
        sensor_id: str,
        num_points: int = 24,
        step_minutes: int = 30,
        is_flooding: bool = True,
    ) -> pd.DataFrame:
        """
        Generates realistic rolling historical telemetry points for a single sensor.
        """
        # Find sensor profile
        profile = next((s for s in self.sensor_profiles if s["sensor_id"] == sensor_id), self.sensor_profiles[0])
        now = datetime.now()

        times = [now - timedelta(minutes=(num_points - 1 - i) * step_minutes) for i in range(num_points)]
        base = profile["base_water_level_m"]

        if is_flooding:
            # S-curve / surge curve
            surge_profile = 1.0 / (1.0 + np.exp(-np.linspace(-4, 4, num_points)))
            water_levels = base + surge_profile * (profile["danger_threshold_m"] - base + 0.8) + np.random.normal(0, 0.05, num_points)
            rain_rates = (surge_profile * 45.0) + np.random.uniform(2, 10, num_points)
        else:
            water_levels = base + np.sin(np.linspace(0, 3.14, num_points)) * 0.4 + np.random.normal(0, 0.03, num_points)
            rain_rates = np.random.exponential(scale=4.0, size=num_points)

        df_ts = pd.DataFrame({
            "timestamp": times,
            "water_level_m": np.round(water_levels, 2),
            "rain_rate_mm_hr": np.round(rain_rates, 1),
            "flow_velocity_mps": np.round(np.sqrt(water_levels) * 1.4, 2),
            "soil_moisture_pct": np.round(np.clip(45.0 + np.cumsum(rain_rates * 0.08), 20.0, 98.0), 1),
            "battery_pct": np.round(np.linspace(98.0, 93.0, num_points), 1),
            "rssi_dbm": np.round(np.random.normal(-78.0, 2.0, num_points), 1),
        })
        return df_ts


# Global singleton instance
_live_telemetry_mgr = None

def get_live_telemetry_manager() -> LiveTelemetryManager:
    global _live_telemetry_mgr
    if _live_telemetry_mgr is None:
        _live_telemetry_mgr = LiveTelemetryManager()
    return _live_telemetry_mgr
