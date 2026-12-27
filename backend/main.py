from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from services.weather_service import CITIES, fetch_weather, compare_all_cities
from services.ai_service import ai_forecast
from services.analysis_service import analyze_weather, make_alerts, make_suggestions, clean_data_package

app = FastAPI(title="Max AI Weather Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "running", "message": "Backend is working"}

@app.get("/cities")
def get_cities():
    return {"cities": list(CITIES.keys())}

@app.get("/weather/{city}")
def get_weather(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    return fetch_weather(city)

@app.get("/forecast/{city}")
def get_forecast(city: str, days: int = Query(7, ge=1, le=14)):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return ai_forecast(data["current"], data["daily"], days)

@app.get("/charts/{city}")
def get_charts(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return {"hourly": data["hourly"], "daily": data["daily"]}

@app.get("/analysis/{city}")
def get_analysis(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return analyze_weather(data["current"], data["daily"], data["hourly"])

@app.get("/clean-data/{city}")
def get_clean_data(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return clean_data_package(data["current"], data["hourly"], data["daily"])

@app.get("/compare")
def get_compare():
    return compare_all_cities()

@app.get("/alerts/{city}")
def get_alerts(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return {"alerts": make_alerts(data["current"], data["daily"])}

@app.get("/suggestions/{city}")
def get_suggestions(city: str):
    if city not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    data = fetch_weather(city)
    return {"suggestions": make_suggestions(data["current"], data["daily"])}