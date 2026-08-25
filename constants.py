"""
Constants and Domain Configurations for Krishna and Godavari River Basins.
Includes hydrological thresholds, spatial extents, major gauge stations, dam telemetry,
IoT sensor specifications, and critical infrastructure types.
"""

# Geographical Bounding Box for Krishna & Godavari Basins in Southern/Central India
BASIN_BOUNDS = {
    "min_lat": 14.5,
    "max_lat": 20.5,
    "min_lon": 73.5,
    "max_lon": 82.8,
}

# Major River Basins
BASINS = ["Krishna Basin", "Godavari Basin"]

# Sub-basins and Key Vulnerable Districts / Nodes
SUB_BASINS = {
    "Krishna Basin": [
        "Upper Krishna (Mahabaleshwar / Almatti)",
        "Middle Krishna (Raichur / Kurnool / Srisailam)",
        "Lower Krishna (Nagarjuna Sagar / Vijayawada)",
        "Krishna Delta (Amaravati / Machilipatnam)",
        "Tungabhadra Reach (Hospet / Mantralayam)",
        "Bhima Reach (Solapur / Yadgir)",
        "Ghataprabha & Malaprabha Valley (Bagalkot)",
        "Munneru & Paleru Tributary Reach (Khammam / Jaggayyapeta)",
    ],
    "Godavari Basin": [
        "Upper Godavari (Nashik / Trimbakeshwar / Nanded)",
        "Middle Godavari (Nizamabad / Mancherial / Ramagundam)",
        "Lower Godavari (Bhadrachalam / Polavaram)",
        "Godavari Delta (Rajahmundry / Dowleswaram / Kakinada)",
        "Pranhita Reach (Kaleshwaram / Gadchiroli)",
        "Indravati Reach (Jagdalpur / Bastar)",
        "Sabari & Sileru Confluence (Kunavaram / Chintoor)",
        "Manjara Tributary Reach (Latur / Sangareddy)",
    ],
}

# IoT Sensor Types & Capabilities
IOT_SENSOR_TYPES = [
    {
        "type_id": "SENS_ULTRASONIC_WL",
        "name": "Ultrasonic River Water Level Sensor",
        "measurement": "Water Level (m) & Surge Velocity (m/s)",
        "sampling_rate": "10 seconds",
        "power_source": "Solar Powered + 12V LiFePO4 Battery",
        "communication": "LoRaWAN / 4G Cellular Fallback",
        "range_accuracy": "+/- 2 mm accuracy up to 25m depth",
    },
    {
        "type_id": "SENS_RADAR_FLOW",
        "name": "Non-Contact Radar Discharge & Velocity Sensor",
        "measurement": "Surface Velocity (m/s) & Discharge (cusecs)",
        "sampling_rate": "30 seconds",
        "power_source": "Solar Panel + Supercapacitor",
        "communication": "Sub-GHz Wireless Mesh / LoRaWAN",
        "range_accuracy": "+/- 0.01 m/s up to 15 m/s flow velocity",
    },
    {
        "type_id": "SENS_TIPPING_RAIN",
        "name": "Precision Tipping-Bucket Rain Gauge",
        "measurement": "Instantaneous Rain Intensity (mm/h) & 24h Accumulation",
        "sampling_rate": "Event Driven / 1 min aggregate",
        "power_source": "Battery Powered (3-year lifespan)",
        "communication": "LoRaWAN Class A",
        "range_accuracy": "0.2 mm per tip resolution",
    },
    {
        "type_id": "SENS_SOIL_CAPACITIVE",
        "name": "Multi-Depth Capacitive Soil Moisture Sensor",
        "measurement": "Volumetric Water Content (VWC %) & Soil Temp (°C)",
        "sampling_rate": "5 minutes",
        "power_source": "Solar Micro-Harvester",
        "communication": "LoRaWAN",
        "range_accuracy": "+/- 1.5% VWC across 10cm, 30cm, 60cm depths",
    },
    {
        "type_id": "SENS_PIEZOMETER_EMBANKMENT",
        "name": "Piezometer Embankment Pore Pressure Sensor",
        "measurement": "Pore Water Pressure & Levee Seepage (kPa)",
        "sampling_rate": "1 minute",
        "power_source": "Hardwired / Long-life D-cell Lithium",
        "communication": "RS485 to Wireless Node",
        "range_accuracy": "Early warning for levee & embankment collapse",
    },
]

# Major Hydrological Monitoring Stations & Dam Gate Telemetries
MONITORING_STATIONS = [
    {
        "station_id": "ST_KRI_01",
        "name": "Prakasam Barrage (Vijayawada)",
        "basin": "Krishna Basin",
        "sub_basin": "Lower Krishna (Nagarjuna Sagar / Vijayawada)",
        "lat": 16.5097,
        "lon": 80.6066,
        "warning_level": 5.5,
        "danger_level": 7.0,
        "historical_max_discharge": 1114000,
        "gates_count": 70,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_KRI_02",
        "name": "Srisailam Dam & Spillway",
        "basin": "Krishna Basin",
        "sub_basin": "Middle Krishna (Raichur / Kurnool / Srisailam)",
        "lat": 16.0886,
        "lon": 78.8973,
        "warning_level": 8.0,
        "danger_level": 10.5,
        "historical_max_discharge": 1380000,
        "gates_count": 12,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_KRI_03",
        "name": "Nagarjuna Sagar Dam Hub",
        "basin": "Krishna Basin",
        "sub_basin": "Lower Krishna (Nagarjuna Sagar / Vijayawada)",
        "lat": 16.5777,
        "lon": 79.3137,
        "warning_level": 7.5,
        "danger_level": 9.8,
        "historical_max_discharge": 950000,
        "gates_count": 26,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_KRI_04",
        "name": "Kurnool Tungabhadra Confluence",
        "basin": "Krishna Basin",
        "sub_basin": "Middle Krishna (Raichur / Kurnool / Srisailam)",
        "lat": 15.8281,
        "lon": 78.0373,
        "warning_level": 6.0,
        "danger_level": 8.2,
        "historical_max_discharge": 720000,
        "gates_count": 0,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_KRI_05",
        "name": "Almatti Dam Inflow/Outflow Gauge",
        "basin": "Krishna Basin",
        "sub_basin": "Upper Krishna (Mahabaleshwar / Almatti)",
        "lat": 16.3315,
        "lon": 75.8872,
        "warning_level": 6.8,
        "danger_level": 9.0,
        "historical_max_discharge": 650000,
        "gates_count": 26,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_GOD_01",
        "name": "Dowleswaram Barrage (Rajahmundry)",
        "basin": "Godavari Basin",
        "sub_basin": "Godavari Delta (Rajahmundry / Dowleswaram / Kakinada)",
        "lat": 16.9400,
        "lon": 81.7640,
        "warning_level": 5.2,
        "danger_level": 7.3,
        "historical_max_discharge": 2200000,
        "gates_count": 175,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_GOD_02",
        "name": "Bhadrachalam Gauge Station",
        "basin": "Godavari Basin",
        "sub_basin": "Lower Godavari (Bhadrachalam / Polavaram)",
        "lat": 17.6689,
        "lon": 80.8936,
        "warning_level": 14.6,
        "danger_level": 16.2,
        "historical_max_discharge": 2400000,
        "gates_count": 0,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_GOD_03",
        "name": "Polavaram Project Spillway Gauge",
        "basin": "Godavari Basin",
        "sub_basin": "Lower Godavari (Bhadrachalam / Polavaram)",
        "lat": 17.2562,
        "lon": 81.6521,
        "warning_level": 8.5,
        "danger_level": 11.0,
        "historical_max_discharge": 2100000,
        "gates_count": 48,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_GOD_04",
        "name": "Kaleshwaram Confluence (Pranhita)",
        "basin": "Godavari Basin",
        "sub_basin": "Pranhita Reach (Kaleshwaram / Gadchiroli)",
        "lat": 18.8167,
        "lon": 79.9056,
        "warning_level": 9.0,
        "danger_level": 12.0,
        "historical_max_discharge": 1850000,
        "gates_count": 85,
        "live_telemetry_enabled": True,
    },
    {
        "station_id": "ST_GOD_05",
        "name": "Nashik Gangapur Outflow Gauge",
        "basin": "Godavari Basin",
        "sub_basin": "Upper Godavari (Nashik / Trimbakeshwar / Nanded)",
        "lat": 19.9975,
        "lon": 73.7898,
        "warning_level": 4.5,
        "danger_level": 6.2,
        "historical_max_discharge": 450000,
        "gates_count": 9,
        "live_telemetry_enabled": True,
    },
]

# Emergency Operation Command Centers (Base Station Gateways)
COMMAND_GATEWAYS = [
    {
        "gateway_id": "GW_HYD_01",
        "name": "State Disaster Emergency Ops Center (Hyderabad)",
        "lat": 17.3850,
        "lon": 78.4867,
        "range_km": 160.0,
        "type": "Primary Command HQ",
    },
    {
        "gateway_id": "GW_AMR_02",
        "name": "AP State Disaster Management Authority (Amaravati/Vijayawada)",
        "lat": 16.5131,
        "lon": 80.5165,
        "range_km": 140.0,
        "type": "Regional Command HQ",
    },
    {
        "gateway_id": "GW_RAJ_03",
        "name": "Godavari Delta Emergency Ops Unit (Rajahmundry)",
        "lat": 17.0005,
        "lon": 81.8040,
        "range_km": 130.0,
        "type": "Delta Tactical Node",
    },
    {
        "gateway_id": "GW_KUR_04",
        "name": "Rayalaseema Hydrological Node (Kurnool)",
        "lat": 15.8281,
        "lon": 78.0373,
        "range_km": 120.0,
        "type": "Basin Tactical Node",
    },
    {
        "gateway_id": "GW_WGL_05",
        "name": "North Telangana Flood Coordination Hub (Warangal)",
        "lat": 17.9689,
        "lon": 79.5941,
        "range_km": 130.0,
        "type": "Regional Relay HQ",
    },
]

# Flood Risk Categories
RISK_LEVEL_MAP = {
    0: "LOW",
    1: "MEDIUM",
    2: "HIGH",
    3: "CRITICAL",
}

RISK_COLOR_MAP = {
    "LOW": "#10B981",       # Emerald Green
    "MEDIUM": "#F59E0B",    # Amber
    "HIGH": "#EF4444",      # Crimson Red
    "CRITICAL": "#7F1D1D",  # Dark Maroon Red
}

ALERT_LEVEL_MAP = {
    "GREEN": "Normal Observation (No immediate threat)",
    "YELLOW": "Be Prepared (Heavy rainfall / River rising)",
    "ORANGE": "Alert Warning (High flood risk, prepare evacuation)",
    "RED": "Severe Disaster Emergency (Take action immediately)",
}

# Critical Infrastructure Types
INFRASTRUCTURE_TYPES = [
    "Hospital / Trauma Center",
    "Power Substation",
    "Drinking Water Treatment Plant",
    "National / State Highway Bridge",
    "Emergency Relief Shelter",
    "Telecom Tower",
    "Primary School / Evacuation Center",
    "Agricultural Grain Storage / Silo",
]
