""
Citizen and Device Registry for Geofenced Emergency Alert Dispatch.
Manages registered citizens, emergency response teams (NDRF/SDRF), ward officers,
and mobile device push tokens across the Krishna and Godavari river basins.
"""

from typing import List, Dict, Any, Optional
import random
import pandas as pd
from sensor_placement.generate_locations import get_candidate_locations


SAMPLE_NAMES = [
    ("K. Venkateswara Rao", "Resident / Fisherman", "Telugu", "+91 98480 *****"),
    ("S. Lakshmi Devi", "Resident / Homemaker", "Telugu", "+91 94401 *****"),
    ("M. Srinivas Reddy", "Village Panchayat Head (Sarpanch)", "Telugu", "+91 98492 *****"),
    ("Dr. A. Ramesh Babu", "Primary Health Center In-charge", "Telugu", "+91 99890 *****"),
    ("Inspector V. Subrahmanyam", "Local Police Station SHO", "Telugu", "+91 94407 *****"),
    ("Commander Rajesh Deshmukh", "NDRF 10th Battalion Commander", "English", "+91 94220 *****"),
    ("Sunil Patil", "Irrigation Executive Engineer", "Marathi", "+91 98230 *****"),
    ("P. Mallikarjuna", "Revenue Ward Officer", "Kannada", "+91 94481 *****"),
    ("B. Anjaiah", "Farmer / Lowland Resident", "Telugu", "+91 98660 *****"),
    ("G. Hymavathi", "Anganwadi Worker / Community Lead", "Telugu", "+91 99081 *****"),
    ("N. Satyanarayana", "Boat Owners Association Rep", "Telugu", "+91 98485 *****"),
    ("R. Chaitanya", "Resident / Student", "Telugu", "+91 97010 *****"),
    ("V. Nageswara Rao", "Disaster Volunteer Coordinator", "Telugu", "+91 94901 *****"),
    ("T. Venkanna", "Fisheries Cooperative President", "Telugu", "+91 98499 *****"),
    ("Anita Shinde", "Primary School Teacher / Shelter Lead", "Marathi", "+91 98500 *****"),
]


def generate_registered_population_db() -> pd.DataFrame:
    """
    Generates a realistic registry of citizens and emergency personnel registered
    for real-time geo-targeted flood warnings across candidate locations.
    """
    df_locs = get_candidate_locations()
    records = []
    
    user_id_counter = 1001

    for _, loc in df_locs.iterrows():
        loc_id = loc["location_id"]
        loc_name = loc["name"]
        sub_basin = loc["sub_basin"]
        basin = loc["basin"]
        pop = loc["population"]
        
        num_contacts = min(12, max(5, int(pop / 80_000)))
        
        random.seed(int(loc_id.split("_")[1]) + 42)
        selected_samples = random.sample(SAMPLE_NAMES, min(num_contacts, len(SAMPLE_NAMES)))
        
        for idx, (name, role, lang, phone_mask) in enumerate(selected_samples):
            suffix = f"{user_id_counter % 9000 + 1000}"
            full_phone_masked = phone_mask.replace("*****", suffix)
            device_token = f"fcm_token_{loc_id.lower()}_{user_id_counter}"
            
            is_officer = any(k in role for k in ["Commander", "SHO", "Engineer", "Officer", "Sarpanch", "Doctor", "Lead"])
            
            records.append({
                "user_id": f"USR_{user_id_counter}",
                "name": name,
                "role": role,
                "is_emergency_official": is_officer,
                "phone_number": full_phone_masked,
                "preferred_language": lang,
                "device_token": device_token,
                "app_installed": True if is_officer or (idx % 2 == 0) else False,
                "sms_subscribed": True,
                "whatsapp_subscribed": True if (idx % 3 != 0) else False,
                "location_id": loc_id,
                "location_name": loc_name,
                "sub_basin": sub_basin,
                "basin": basin,
                "lat": loc["lat"],
                "lon": loc["lon"],
                "distance_to_river_km": loc["distance_to_river_km"],
                "vulnerability_tier": "High" if loc["distance_to_river_km"] < 0.5 else "Medium",
            })
            user_id_counter += 1

    return pd.DataFrame(records)


_CACHED_REGISTRY: Optional[pd.DataFrame] = None


def get_citizen_registry() -> pd.DataFrame:
    """Returns singleton dataframe of registered recipients."""
    global _CACHED_REGISTRY
    if _CACHED_REGISTRY is None:
        _CACHED_REGISTRY = generate_registered_population_db()
    return _CACHED_REGISTRY


def find_recipients_for_alert_areas(
    high_risk_location_ids: List[str],
    include_adjacent_sub_basins: bool = False,
) -> pd.DataFrame:
    """
    Finds and filters all registered citizens, officers, and devices
    within the identified high-risk zones.
    """
    df = get_citizen_registry()
    if not high_risk_location_ids:
        return df.iloc[0:0]
    
    if include_adjacent_sub_basins:
        target_sub_basins = df[df["location_id"].isin(high_risk_location_ids)]["sub_basin"].unique()
        return df[df["sub_basin"].isin(target_sub_basins)].copy()
    
    return df[df["location_id"].isin(high_risk_location_ids)].copy()
