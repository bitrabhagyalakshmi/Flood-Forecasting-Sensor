"""
Real-time Flood Risk & Water Level Inference Engine.
Loads saved ML models, scales input parameters, and returns comprehensive predictions.
"""

import sys
from pathlib import Path
from typing import Dict, Any
import numpy as np
import pandas as pd
import joblib

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.config import (
    MODEL_CLASSIFIER,
    MODEL_REGRESSOR,
    SCALER_FILE,
    ENCODER_FILE,
    FEATURE_COLUMNS,
)
from utils.constants import RISK_LEVEL_MAP, RISK_COLOR_MAP, ALERT_LEVEL_MAP


class FloodPredictor:
    """Singleton/Cached wrapper for flood prediction models."""

    def __init__(self):
        self.classifier = None
        self.regressor = None
        self.scaler = None
        self.encoder = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Loads fitted models and preprocessors from disk."""
        if not MODEL_CLASSIFIER.exists() or not MODEL_REGRESSOR.exists():
            print("[Predictor] Models not found on disk. Triggering auto-training...")
            from forecasting.train_model import train_and_evaluate_all_models
            train_and_evaluate_all_models()

        self.classifier = joblib.load(MODEL_CLASSIFIER)
        self.regressor = joblib.load(MODEL_REGRESSOR)
        self.scaler = joblib.load(SCALER_FILE)
        self.encoder = joblib.load(ENCODER_FILE)

    def predict_single(
        self,
        sub_basin: str,
        rainfall_24h_mm: float,
        antecedent_rainfall_3d_mm: float,
        river_gauge_level_m: float,
        discharge_rate_cusecs: float = 85000.0,
        flow_velocity_mps: float = 2.4,
        soil_moisture_pct: float = 75.0,
        elevation_m: float = 45.0,
        slope_degrees: float = 2.0,
        distance_to_river_km: float = 0.8,
        temperature_c: float = 28.5,
        humidity_pct: float = 88.0,
        historical_flood_count: int = 2,
        drainage_density_index: float = 0.65,
    ) -> Dict[str, Any]:
        """
        Runs real-time inference for a given hydrological and meteorological scenario.
        """
        # Encode sub-basin
        try:
            sub_basin_enc = self.encoder.transform([sub_basin])[0]
        except Exception:
            sub_basin_enc = 0

        # Construct raw features dict
        input_dict = {
            "rainfall_24h_mm": [rainfall_24h_mm],
            "antecedent_rainfall_3d_mm": [antecedent_rainfall_3d_mm],
            "river_gauge_level_m": [river_gauge_level_m],
            "discharge_rate_cusecs": [discharge_rate_cusecs],
            "flow_velocity_mps": [flow_velocity_mps],
            "soil_moisture_pct": [soil_moisture_pct],
            "elevation_m": [elevation_m],
            "slope_degrees": [slope_degrees],
            "distance_to_river_km": [distance_to_river_km],
            "temperature_c": [temperature_c],
            "humidity_pct": [humidity_pct],
            "historical_flood_count": [historical_flood_count],
            "drainage_density_index": [drainage_density_index],
            "sub_basin_encoded": [sub_basin_enc],
        }

        df_in = pd.DataFrame(input_dict)[FEATURE_COLUMNS]
        X_scaled = self.scaler.transform(df_in)

        # 1. Classification Prediction
        pred_class = int(self.classifier.predict(X_scaled)[0])
        pred_probs = self.classifier.predict_proba(X_scaled)[0]
        
        # Overall flood probability (probability of Medium, High, or Critical risk)
        flood_prob = float(np.sum(pred_probs[1:])) if len(pred_probs) > 1 else float(pred_probs[0])
        # Probability of severe risk (High + Critical)
        severe_prob = float(np.sum(pred_probs[2:])) if len(pred_probs) > 2 else 0.0

        risk_label = RISK_LEVEL_MAP.get(pred_class, "UNKNOWN")
        risk_color = RISK_COLOR_MAP.get(risk_label, "#10B981")

        # 2. Water Level Regression
        pred_water_level = float(self.regressor.predict(X_scaled)[0])
        warning_mark = 5.5
        danger_mark = 7.0
        surge_above_danger = max(0.0, pred_water_level - danger_mark)

        # Alert level determination
        if pred_class == 3 or pred_water_level >= danger_mark + 1.5:
            alert_code = "RED"
        elif pred_class == 2 or pred_water_level >= danger_mark:
            alert_code = "ORANGE"
        elif pred_class == 1 or pred_water_level >= warning_mark:
            alert_code = "YELLOW"
        else:
            alert_code = "GREEN"

        return {
            "sub_basin": sub_basin,
            "predicted_risk_level": pred_class,
            "risk_label": risk_label,
            "risk_color": risk_color,
            "flood_probability": round(flood_prob, 4),
            "severe_probability": round(severe_prob, 4),
            "class_probabilities": {
                RISK_LEVEL_MAP[i]: round(float(p), 4) for i, p in enumerate(pred_probs)
            },
            "expected_water_level_m": round(pred_water_level, 2),
            "warning_mark_m": warning_mark,
            "danger_mark_m": danger_mark,
            "surge_above_danger_m": round(surge_above_danger, 2),
            "danger_threshold_exceeded": bool(pred_water_level >= danger_mark),
            "alert_code": alert_code,
            "alert_description": ALERT_LEVEL_MAP.get(alert_code, "Normal"),
        }


# Global predictor instance
_predictor = None


def get_flood_predictor() -> FloodPredictor:
    """Returns singleton flood predictor."""
    global _predictor
    if _predictor is None:
        _predictor = FloodPredictor()
    return _predictor


def predict_single_instance(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function that accepts a dictionary payload of hydrological inputs
    and returns comprehensive flood inference metrics.
    """
    predictor = get_flood_predictor()
    
    # Map common aliases if present in dictionary
    sub_basin = payload.get("sub_basin", "Lower Krishna (Nagarjuna Sagar / Vijayawada)")
    rainfall_24h = payload.get("rainfall_24h_mm", payload.get("rainfall_mm", 45.0))
    antecedent_3d = payload.get("antecedent_rainfall_3d_mm", payload.get("api_3day_mm", rainfall_24h * 1.5))
    gauge_level = payload.get("river_gauge_level_m", payload.get("water_level_m", 6.0))
    discharge = payload.get("discharge_rate_cusecs", payload.get("upstream_discharge_m3s", 85000.0) * 35.3147) # convert m3/s to cusecs if needed
    soil_moist = payload.get("soil_moisture_pct", 75.0)
    elevation = payload.get("elevation_m", 45.0)
    slope = payload.get("slope_degrees", 2.0)
    dist_river = payload.get("distance_to_river_km", 0.8)
    temp_c = payload.get("temperature_c", 28.5)
    humidity = payload.get("humidity_pct", 85.0)
    hist_count = payload.get("historical_flood_count", 2)
    drainage_index = payload.get("drainage_density_index", payload.get("drainage_density", 0.65))

    res = predictor.predict_single(
        sub_basin=sub_basin,
        rainfall_24h_mm=float(rainfall_24h),
        antecedent_rainfall_3d_mm=float(antecedent_3d),
        river_gauge_level_m=float(gauge_level),
        discharge_rate_cusecs=float(discharge),
        soil_moisture_pct=float(soil_moist),
        elevation_m=float(elevation),
        slope_degrees=float(slope),
        distance_to_river_km=float(dist_river),
        temperature_c=float(temp_c),
        humidity_pct=float(humidity),
        historical_flood_count=int(hist_count),
        drainage_density_index=float(drainage_index),
    )
    
    # Add alias key risk_level for compatibility
    res["risk_level"] = res.get("risk_label", "Low")
    return res

