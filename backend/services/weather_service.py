import requests
from datetime import datetime

CITIES = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "country": "India"},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "country": "India"},
    "Chandigarh": {"lat": 30.7333, "lon": 76.7794, "country": "India"},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946, "country": "India"},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639, "country": "India"},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873, "country": "India"},
    "London": {"lat": 51.5072, "lon": -0.1276, "country": "UK"},
    "Dubai": {"lat": 25.2048, "lon": 55.2708, "country": "UAE"},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503, "country": "Japan"},
    "New York": {"lat": 40.7128, "lon": -74.0060, "country": "USA"},
    "Sydney": {"lat": -33.8688, "lon": 151.2093, "country": "Australia"},
    "Paris": {"lat": 48.8566, "lon": 2.3522, "country": "France"},
    "Singapore": {"lat": 1.3521, "lon": 103.8198, "country": "Singapore"},
}

def code_to_condition(code):
    mapping = {
        0: "Clear", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Cloudy",
        45: "Fog", 48: "Fog", 51: "Light Drizzle", 53: "Drizzle",
        55: "Heavy Drizzle", 61: "Light Rain", 63: "Rain", 65: "Heavy Rain",
        71: "Snow", 73: "Snow", 75: "Heavy Snow", 80: "Rain Shower",
        81: "Rain Shower", 82: "Heavy Shower", 95: "Thunderstorm",
        96: "Thunderstorm", 99: "Thunderstorm"
    }
    return mapping.get(int(code), "Unknown")

def fetch_weather(city):
    info = CITIES[city]
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": info["lat"],
        "longitude": info["lon"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,weather_code,cloud_cover,pressure_msl,wind_speed_10m,uv_index",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,rain,cloud_cover,pressure_msl,wind_speed_10m,uv_index",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max,uv_index_max",
        "timezone": "auto",
        "forecast_days": 14,
    }

    try:
        res = requests.get(url, params=params, timeout=20)
        res.raise_for_status()
        data = res.json()
    except Exception:
        return fallback_weather(city)

    cur = data["current"]
    current = {
        "city": city,
        "country": info["country"],
        "latitude": info["lat"],
        "longitude": info["lon"],
        "temperature_c": cur.get("temperature_2m", 0),
        "feels_like_c": cur.get("apparent_temperature", 0),
        "humidity_pct": cur.get("relative_humidity_2m", 0),
        "pressure_hpa": cur.get("pressure_msl", 0),
        "wind_speed_kmh": cur.get("wind_speed_10m", 0),
        "rain_mm": cur.get("rain", 0),
        "precipitation_mm": cur.get("precipitation", 0),
        "cloud_pct": cur.get("cloud_cover", 0),
        "uv_index": cur.get("uv_index", 0),
        "weather_code": cur.get("weather_code", 0),
        "condition": code_to_condition(cur.get("weather_code", 0)),
        "updated_time": cur.get("time", datetime.now().isoformat()),
        "source": "Open-Meteo Live API"
    }

    hourly = []
    for i, t in enumerate(data["hourly"]["time"]):
        hourly.append({
            "time": t,
            "temperature_c": data["hourly"]["temperature_2m"][i],
            "humidity_pct": data["hourly"]["relative_humidity_2m"][i],
            "rain_probability_pct": data["hourly"]["precipitation_probability"][i],
            "precipitation_mm": data["hourly"]["precipitation"][i],
            "rain_mm": data["hourly"]["rain"][i],
            "cloud_pct": data["hourly"]["cloud_cover"][i],
            "pressure_hpa": data["hourly"]["pressure_msl"][i],
            "wind_speed_kmh": data["hourly"]["wind_speed_10m"][i],
            "uv_index": data["hourly"]["uv_index"][i],
        })

    daily = []
    for i, t in enumerate(data["daily"]["time"]):
        code = data["daily"]["weather_code"][i]
        daily.append({
            "date": t,
            "condition": code_to_condition(code),
            "weather_code": code,
            "max_temp_c": data["daily"]["temperature_2m_max"][i],
            "min_temp_c": data["daily"]["temperature_2m_min"][i],
            "rain_sum_mm": data["daily"]["precipitation_sum"][i],
            "rain_probability_pct": data["daily"]["precipitation_probability_max"][i],
            "max_wind_kmh": data["daily"]["wind_speed_10m_max"][i],
            "max_uv_index": data["daily"]["uv_index_max"][i],
        })

    return {"current": current, "hourly": hourly, "daily": daily}

def fallback_weather(city):
    info = CITIES[city]
    base = 28 if info["country"] == "India" else 18
    if city == "Dubai":
        base = 34
    if city in ["London", "Paris", "Toronto"]:
        base = 12

    current = {
        "city": city, "country": info["country"], "latitude": info["lat"], "longitude": info["lon"],
        "temperature_c": base, "feels_like_c": base + 1, "humidity_pct": 60, "pressure_hpa": 1012,
        "wind_speed_kmh": 12, "rain_mm": 0, "precipitation_mm": 0, "cloud_pct": 40, "uv_index": 5,
        "weather_code": 2, "condition": "Partly Cloudy", "updated_time": datetime.now().isoformat(),
        "source": "Offline Fallback Data"
    }
    hourly = []
    daily = []
    for i in range(72):
        hourly.append({
            "time": f"Hour {i+1}", "temperature_c": base + ((i % 24) - 12) * 0.2,
            "humidity_pct": 60, "rain_probability_pct": 10, "precipitation_mm": 0,
            "rain_mm": 0, "cloud_pct": 40, "pressure_hpa": 1012, "wind_speed_kmh": 12, "uv_index": 5
        })
    for i in range(14):
        daily.append({
            "date": f"Day {i+1}", "condition": "Partly Cloudy", "weather_code": 2,
            "max_temp_c": base + 3, "min_temp_c": base - 4, "rain_sum_mm": 0,
            "rain_probability_pct": 10, "max_wind_kmh": 18, "max_uv_index": 6
        })
    return {"current": current, "hourly": hourly, "daily": daily}

def compare_all_cities():
    rows = []
    for city in CITIES:
        rows.append(fetch_weather(city)["current"])
    return {"cities": rows}