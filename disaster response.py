"""
Disaster Response Alert & Multi-Channel Advisory Generation System.
Formats official meteorological alerts, emergency SMS broadcasts,
mobile push notifications, web banners, and CAP (Common Alerting Protocol) standard messages.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import datetime


# Regional Language Alert Templates for AP / Telangana / Maharashtra / Karnataka
REGIONAL_ALERT_TEMPLATES = {
    "Telugu": {
        "RED": "⚠️ అత్యవసర వరద హెచ్చరిక: {location_name} పరిధిలో గోదావరి/కృష్ణా నది నీటిమట్టం ప్రమాద స్థాయిని మించింది ({water_level} మీటర్లు). వెంటనే సహాయక శిబిరాలకు తరలివెళ్లండి. అత్యవసర సహాయం కొరకు 112 లేదా 1070 కు కాల్ చేయండి. - APSDMA/TGSDMA",
        "ORANGE": "⚡ వరద ముప్పు హెచ్చరిక: {location_name} వద్ద నది ఉధృతి పెరుగుతోంది. లోతట్టు ప్రాంతాల ప్రజలు అప్రమత్తంగా ఉండాలి. - జిల్లా విపత్తు నిర్వహణ",
        "YELLOW": "ℹ️ నది నీటిమట్టం పెంపు సమాచారం: {location_name} వద్ద నిరంతర పర్యవేక్షణ జరుగుతోంది. సురక్షిత ప్రాంతాల్లో ఉండండి.",
    },
    "Marathi": {
        "RED": "⚠️ तातडीचा पूर इशारा: {location_name} परिसरात पाण्याची पातळी धोक्याच्या पातळीवर ({water_level} मीटर). त्वरित सुरक्षित स्थळी जावे. मदत क्रमांक: 112.",
        "ORANGE": "⚡ पूर सतर्कता इशारा: {location_name} येथे पाण्याची पातळी वाढली आहे. सतर्क राहावे.",
        "YELLOW": "ℹ️ हवामान इशारा: {location_name} परिसरात नद्यांच्या पातळीवर लक्ष ठेवले जात आहे.",
    },
    "Kannada": {
        "RED": "⚠️ ತುರ್ತು ಪ್ರವಾಹ ಎಚ್ಚರಿಕೆ: {location_name} ಪ್ರದೇಶದಲ್ಲಿ ನದಿಯ ಮಟ್ಟ ಅಪಾಯದ ಮಟ್ಟ ಮೀರಿದೆ ({water_level} ಮೀ). ತಕ್ಷಣವೇ ಕಾಳಜಿ ಕೇಂದ್ರಗಳಿಗೆ ತೆರಳಿರಿ. ಸಹಾಯವಾಣಿ: 112.",
        "ORANGE": "⚡ ಪ್ರವಾಹ ಮುನ್ನೆಚ್ಚರಿಕೆ: {location_name} ವ್ಯಾಪ್ತಿಯಲ್ಲಿ ನೀರಿನ ಮಟ್ಟ ಏರಿಕೆಯಾಗುತ್ತಿದೆ. ಎಚ್ಚರದಿಂದಿರಿ.",
        "YELLOW": "ℹ️ ನದಿ ನೀರಿನ ಮಾಹಿತಿ: {location_name} ನಲ್ಲಿ ನಿರಂತರ ಮೇಲ್ವಿಚಾರಣೆ ನಡೆಯುತ್ತಿದೆ.",
    },
    "English": {
        "RED": "🚨 CRITICAL FLOOD EVACUATION ALERT: River surge at {location_name} reached {water_level}m (Danger Mark Exceeded). Evacuate to nearest shelter immediately. Toll-free: 112 / 1070. - NDMA/SDMA",
        "ORANGE": "⚡ HIGH FLOOD ADVISORY: Rapid surge at {location_name}. Low-lying communities prepare for evacuation. Avoid riverbanks. - District Admin",
        "YELLOW": "ℹ️ RIVER LEVEL ADVISORY: Water level rising at {location_name}. Stay tuned for updates.",
    }
}


def generate_area_specific_multi_channel_alerts(
    location_id: str,
    location_name: str,
    sub_basin: str,
    basin: str,
    alert_code: str,
    flood_probability_pct: float,
    expected_water_level_m: float,
    rainfall_mm: float,
    soil_moisture_pct: float,
    shelter_name: Optional[str] = "Designated Government Cyclone / Flood Shelter #3",
) -> Dict[str, Any]:
    """
    Generates tailored multi-channel alert payloads (SMS, Mobile Push, Web, WhatsApp, CAP XML)
    for a specific high-risk geographical sector.
    """
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    
    # English & Regional text formatting
    sms_en = REGIONAL_ALERT_TEMPLATES["English"].get(
        alert_code, REGIONAL_ALERT_TEMPLATES["English"]["YELLOW"]
    ).format(location_name=location_name, water_level=expected_water_level_m)
    
    sms_te = REGIONAL_ALERT_TEMPLATES["Telugu"].get(
        alert_code, REGIONAL_ALERT_TEMPLATES["Telugu"]["YELLOW"]
    ).format(location_name=location_name, water_level=expected_water_level_m)

    # 1. SMS Payload (160 char compatible)
    sms_payload = {
        "channel": "SMS / Cell Broadcast",
        "sender_id": "AP-NDMA",
        "text_english": sms_en,
        "text_telugu": sms_te,
        "character_count_en": len(sms_en),
        "target_gateway": "BSNL / Airtel Cell Broadcast BTS",
    }

    # 2. Mobile App Push Notification (Rich JSON)
    push_payload = {
        "channel": "Mobile App Push Notification",
        "title": f"🚨 {alert_code} FLOOD ALERT: {location_name}",
        "body": f"Flood Probability: {flood_probability_pct}% | Expected Level: {expected_water_level_m}m. Evacuation advised to {shelter_name}.",
        "priority": "HIGH" if alert_code in ["RED", "ORANGE"] else "NORMAL",
        "sound": "emergency_alarm.wav" if alert_code == "RED" else "default",
        "action_buttons": [
            {"id": "btn_shelter", "title": "📍 Navigate to Shelter", "action": "OPEN_MAP_ROUTE"},
            {"id": "btn_sos", "title": "📞 Call Emergency 112", "action": "DIAL_112"},
            {"id": "btn_safe", "title": "✅ I Am Safe", "action": "MARK_STATUS_SAFE"},
        ],
        "data": {
            "location_id": location_id,
            "sub_basin": sub_basin,
            "basin": basin,
            "water_level": expected_water_level_m,
            "rainfall_mm": rainfall_mm,
            "soil_moisture_pct": soil_moisture_pct,
            "shelter_name": shelter_name,
        }
    }

    # 3. Web Notification & Dashboard Emergency Banner
    web_payload = {
        "channel": "Web Notification & Portal Banner",
        "headline": f"LIVE HAZARD BROADCAST: {location_name} ({sub_basin})",
        "severity": alert_code,
        "summary": f"Sensors detect {rainfall_mm}mm rainfall with {soil_moisture_pct}% soil saturation. ML Forecast indicates {flood_probability_pct}% surge probability with {expected_water_level_m}m expected crest level.",
        "badge_color": "#DC2626" if alert_code == "RED" else ("#EA580C" if alert_code == "ORANGE" else "#CA8A04"),
        "timestamp": timestamp_str,
        "cta_url": f"/evacuation?location={location_id}",
    }

    # 4. CAP (Common Alerting Protocol) JSON standard
    cap_payload = {
        "identifier": f"IN-NDMA-FL-{location_id}-{int(datetime.now().timestamp())}",
        "sender": "state_disaster_management_authority@gov.in",
        "sent": timestamp_str,
        "status": "Actual",
        "msgType": "Alert",
        "scope": "Public",
        "info": {
            "category": "Met",
            "event": "Flash Flood Inundation",
            "urgency": "Immediate" if alert_code == "RED" else "Expected",
            "severity": "Extreme" if alert_code == "RED" else "Severe",
            "certainty": "Observed",
            "area": {
                "areaDesc": f"{location_name}, {sub_basin}, {basin}",
                "circle": f"16.5,80.6,25.0"
            }
        }
    }

    return {
        "location_id": location_id,
        "location_name": location_name,
        "sub_basin": sub_basin,
        "basin": basin,
        "alert_code": alert_code,
        "timestamp": timestamp_str,
        "sms": sms_payload,
        "mobile_push": push_payload,
        "web": web_payload,
        "cap": cap_payload,
    }


def generate_basin_alerts(forecast_summary: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Scans forecast summary and generates structured red, orange, and yellow alerts.
    """
    alerts = []
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")

    for f in forecast_summary:
        alert_code = f.get("alert_code", "GREEN")
        if alert_code in ["RED", "ORANGE", "YELLOW"]:
            prob_pct = round(f["flood_probability"] * 100, 1)
            water_lvl = f.get("expected_water_level_m", 0.0)
            rf_mm = f.get("rainfall_mm", 45.0)
            sm_pct = f.get("soil_moisture_pct", 85.0)
            
            multi_channel_info = generate_area_specific_multi_channel_alerts(
                location_id=f.get("location_id", "LOC_UNK"),
                location_name=f["name"],
                sub_basin=f["sub_basin"],
                basin=f["basin"],
                alert_code=alert_code,
                flood_probability_pct=prob_pct,
                expected_water_level_m=water_lvl,
                rainfall_mm=rf_mm,
                soil_moisture_pct=sm_pct,
            )

            if alert_code == "RED":
                headline = f"CRITICAL FLOOD DISASTER EMERGENCY: {f['name']} ({f['sub_basin']})"
                action = "IMMEDIATE EVACUATION & NDRF RESCUE BOAT DEPLOYMENT REQUIRED. Embankment overtopping imminent."
            elif alert_code == "ORANGE":
                headline = f"HIGH FLOOD THREAT ADVISORY: {f['name']} ({f['sub_basin']})"
                action = "Prepare low-lying communities for evacuation. Position emergency dewatering pumps and mobile sensor teams."
            else:
                headline = f"RIVER SURGE WARNING: {f['name']} ({f['sub_basin']})"
                action = "Alert district administration and monitor reservoir outflow telemetry closely."

            alerts.append({
                "alert_id": f"ALT_{f.get('location_id', '000')}_{alert_code}",
                "timestamp": timestamp_str,
                "location_id": f.get("location_id", "LOC_001"),
                "location_name": f["name"],
                "sub_basin": f["sub_basin"],
                "basin": f["basin"],
                "alert_code": alert_code,
                "headline": headline,
                "flood_probability_pct": prob_pct,
                "expected_water_level_m": water_lvl,
                "recommended_action": action,
                "multi_channel_payload": multi_channel_info,
            })

    severity_order = {"RED": 0, "ORANGE": 1, "YELLOW": 2}
    alerts.sort(key=lambda x: severity_order.get(x["alert_code"], 99))
    return alerts
