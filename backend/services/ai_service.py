import math
from statistics import mean

def ai_forecast(current, daily, days=7):
    results = []
    base_temp = current["temperature_c"]

    for i, row in enumerate(daily[:days]):
        official_avg = (row["max_temp_c"] + row["min_temp_c"]) / 2
        humidity_effect = (current["humidity_pct"] - 60) * -0.015
        cloud_effect = (current["cloud_pct"] - 50) * -0.012
        wind_effect = (current["wind_speed_kmh"] - 15) * -0.01
        uv_effect = (current["uv_index"] - 5) * 0.08
        trend_effect = math.sin((i + 1) / 3) * 0.6

        ai_temp = official_avg * 0.72 + base_temp * 0.18 + humidity_effect + cloud_effect + wind_effect + uv_effect + trend_effect

        risk_score = 0
        risk_score += 25 if row["rain_probability_pct"] >= 70 else 10 if row["rain_probability_pct"] >= 40 else 0
        risk_score += 25 if row["max_temp_c"] >= 40 else 12 if row["max_temp_c"] >= 35 else 0
        risk_score += 20 if row["max_wind_kmh"] >= 40 else 8 if row["max_wind_kmh"] >= 28 else 0
        risk_score += 20 if row["max_uv_index"] >= 8 else 8 if row["max_uv_index"] >= 6 else 0
        confidence = max(72, min(97, 94 - risk_score * 0.18))

        results.append({
            "date": row["date"],
            "official_min_temp_c": round(row["min_temp_c"], 2),
            "official_max_temp_c": round(row["max_temp_c"], 2),
            "ai_predicted_avg_temp_c": round(ai_temp, 2),
            "rain_probability_pct": row["rain_probability_pct"],
            "rain_sum_mm": row["rain_sum_mm"],
            "max_wind_kmh": row["max_wind_kmh"],
            "max_uv_index": row["max_uv_index"],
            "condition": row["condition"],
            "risk_score": round(risk_score, 1),
            "confidence_pct": round(confidence, 1),
        })

    avg = mean([r["ai_predicted_avg_temp_c"] for r in results]) if results else 0
    return {
        "city": current["city"],
        "model_name": "Live Forecast Weighted AI Engine",
        "model_note": "Uses Open-Meteo live forecast + AI-style weighted weather risk logic.",
        "average_ai_temperature_c": round(avg, 2),
        "forecast": results,
    }