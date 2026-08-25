"""
Feature Engineering Module for Flood Risk and Water Level Forecasting.
Derives Antecedent Precipitation Index (API), Topographic Wetness Proxy,
Hydrological Runoff Potential, and standardized encoding.
"""

import numpy as np
import pandas as pd


def compute_derived_hydrological_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes domain-specific hydrological and physical indices.
    """
    engineered = df.copy()

    # 1. Total Rain Load = 24h Rainfall + 0.65 * Antecedent 3-Day Rainfall
    if "rainfall_24h_mm" in engineered.columns and "antecedent_rainfall_3d_mm" in engineered.columns:
        engineered["total_rain_load_mm"] = (
            engineered["rainfall_24h_mm"] + 0.65 * engineered["antecedent_rainfall_3d_mm"]
        )

    # 2. Runoff Potential Index = Rain Load * (Soil Moisture % / 100) / (1 + Elevation / 500)
    if "total_rain_load_mm" in engineered.columns and "soil_moisture_pct" in engineered.columns and "elevation_m" in engineered.columns:
        soil_sat = engineered["soil_moisture_pct"] / 100.0
        elev_factor = 1.0 + (engineered["elevation_m"] / 500.0)
        engineered["runoff_potential_index"] = (engineered["total_rain_load_mm"] * soil_sat) / elev_factor

    # 3. Topographic Wetness Proxy = ln(1 + Rain Load) / (tan(slope) + 0.05)
    if "total_rain_load_mm" in engineered.columns and "slope_degrees" in engineered.columns:
        slope_rad = np.radians(engineered["slope_degrees"].clip(lower=0.5, upper=45.0))
        engineered["topographic_wetness_index"] = np.log1p(engineered["total_rain_load_mm"]) / (np.tan(slope_rad) + 0.05)

    # 4. River Distance Attenuation = 1 / (1 + Distance to river in km)
    if "distance_to_river_km" in engineered.columns:
        engineered["river_proximity_factor"] = 1.0 / (1.0 + engineered["distance_to_river_km"])

    # 5. Hydrological Stress Indicator = Gauge Level / (Warning Level or Mean Gauge + 1)
    if "river_gauge_level_m" in engineered.columns:
        engineered["gauge_stress_ratio"] = engineered["river_gauge_level_m"] / 7.0

    return engineered
