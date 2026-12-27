def analyze_weather(current, daily, hourly):
    avg_max = sum(d["max_temp_c"] for d in daily) / len(daily)
    avg_min = sum(d["min_temp_c"] for d in daily) / len(daily)
    total_rain = sum(d["rain_sum_mm"] for d in daily)
    max_wind = max(d["max_wind_kmh"] for d in daily)
    max_uv = max(d["max_uv_index"] for d in daily)
    hottest = max(daily, key=lambda x: x["max_temp_c"])
    rainiest = max(daily, key=lambda x: x["rain_probability_pct"])
    return {
        "summary": f"In {current['city']}, next 14 days average max temp may be {avg_max:.1f}°C and total rain may be {total_rain:.1f} mm.",
        "avg_max_temp_c": round(avg_max, 2),
        "avg_min_temp_c": round(avg_min, 2),
        "total_rain_mm": round(total_rain, 2),
        "max_wind_kmh": round(max_wind, 2),
        "max_uv_index": round(max_uv, 2),
        "hottest_day": hottest,
        "rainiest_day": rainiest,
        "current_condition": current["condition"],
    }

def make_alerts(current, daily):
    alerts = []
    if current["temperature_c"] >= 40:
        alerts.append({"level": "danger", "title": "Heatwave Alert", "message": "Temperature is very high. Avoid direct sunlight."})
    elif current["temperature_c"] >= 35:
        alerts.append({"level": "warning", "title": "High Temperature", "message": "Drink water and avoid afternoon outdoor work."})
    if current["rain_mm"] > 0 or current["precipitation_mm"] > 0:
        alerts.append({"level": "warning", "title": "Rain Alert", "message": "Rain detected. Carry umbrella."})
    if current["wind_speed_kmh"] >= 40:
        alerts.append({"level": "danger", "title": "Strong Wind", "message": "Avoid open risky areas."})
    elif current["wind_speed_kmh"] >= 28:
        alerts.append({"level": "warning", "title": "Windy Weather", "message": "Drive carefully."})
    if current["uv_index"] >= 8:
        alerts.append({"level": "warning", "title": "High UV", "message": "Use sunglasses and sunscreen."})
    for d in daily[:3]:
        if d["rain_probability_pct"] >= 75:
            alerts.append({"level": "warning", "title": "Upcoming Rain Chance", "message": f"High rain chance on {d['date']}."})
    if not alerts:
        alerts.append({"level": "safe", "title": "Weather Normal", "message": "No serious weather alert right now."})
    return alerts

def make_suggestions(current, daily):
    suggestions = []
    if current["temperature_c"] >= 35:
        suggestions.append("🥤 Drink more water and avoid heavy outdoor work in afternoon.")
    if current["temperature_c"] <= 10:
        suggestions.append("🧥 Wear warm clothes before going outside.")
    if current["rain_mm"] > 0 or current["precipitation_mm"] > 0:
        suggestions.append("☔ Carry umbrella or raincoat.")
    if current["wind_speed_kmh"] >= 30:
        suggestions.append("💨 Avoid fast bike riding in open areas.")
    if current["uv_index"] >= 7:
        suggestions.append("🕶️ Use sunscreen and sunglasses.")
    if current["cloud_pct"] >= 80:
        suggestions.append("☁️ Cloudy weather. Keep rain protection ready.")
    if daily[0]["rain_probability_pct"] >= 60:
        suggestions.append("📌 Plan indoor work because rain chance is high today.")
    if not suggestions:
        suggestions.append("✅ Weather is good for normal work and travel.")
    return suggestions

def clean_data_package(current, hourly, daily):
    return {
        "current_clean_data": current,
        "hourly_clean_data": hourly,
        "daily_clean_data": daily,
        "data_quality": {
            "hourly_rows": len(hourly),
            "daily_rows": len(daily),
            "missing_values": "Clean data generated from API. If internet fails, fallback data is used.",
            "status": "Clean",
        },
    }