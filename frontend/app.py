from pathlib import Path
import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Max AI Weather Pro", page_icon="🌦️", layout="wide", initial_sidebar_state="expanded")

API_BASE = "http://127.0.0.1:8000"
BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "assets" / "style.css"

def load_css():
    if CSS_PATH.exists():
        st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    else:
        st.warning("CSS file not found, app will run with default style.")

load_css()

def api_get(path):
    try:
        r = requests.get(f"{API_BASE}{path}", timeout=35)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error("Backend is not running or API connection failed.")
        st.code("cd backend\npython -m uvicorn main:app --reload")
        st.stop()

def temp_convert(c, unit):
    return c * 9 / 5 + 32 if unit == "Fahrenheit" else c

def icon(condition):  
    c = str(condition).lower()
    if "thunder" in c:
        return "⛈️"
    if "rain" in c or "drizzle" in c or "shower" in c:
        return "🌧️"
    if "cloud" in c:
        return "☁️"
    if "fog" in c:
        return "🌫️"
    if "snow" in c:
        return "❄️"
    if "clear" in c:
        return "☀️"
    return "🌤️"

def card(title, value, note="", emoji=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-title">{emoji} {title}</div>
        <div class="card-value">{value}</div>
        <div class="card-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

if "refresh_counter" not in st.session_state:
    st.session_state.refresh_counter = 0

cities = api_get("/cities")["cities"]

with st.sidebar:
    st.markdown("## 🌦️ Max AI Weather")
    st.caption("Streamlit Frontend + FastAPI Backend")
    selected_city = st.selectbox("🌍 Select City", cities, index=cities.index("Delhi") if "Delhi" in cities else 0)
    unit = st.selectbox("🌡️ Temperature Unit", ["Celsius", "Fahrenheit"])
    unit_symbol = "°F" if unit == "Fahrenheit" else "°C"

    if st.button("🔄 Refresh Live Weather"):
        st.session_state.refresh_counter += 1
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    page = st.radio("📌 Pages", [
        "🏠 Dashboard", "🤖 AI Based Forecasting", "📈 Charts", "📊 Analysis",
        "🧹 Clean Data Show", "🌍 City Comparison", "🚨 Alerts System",
        "💡 Smart Suggestion System", "⚙️ Settings"
    ])

weather = api_get(f"/weather/{selected_city}?refresh={st.session_state.refresh_counter}")
current = weather["current"]
hourly = pd.DataFrame(weather["hourly"])
daily = pd.DataFrame(weather["daily"])

st.markdown(f"""
<div class="top-hero">
    <div>
        <span class="badge">📍 {current['city']}, {current['country']}</span>
        <h1>Max Level AI Weather Intelligence</h1>
        <p>Live keyless weather API, FastAPI backend, AI forecasting, charts, analysis, alerts, suggestions and clean data.</p>
    </div>
    <div class="hero-icon">{icon(current['condition'])}</div>
</div>
""", unsafe_allow_html=True)

if page == "🏠 Dashboard":
    t = temp_convert(current["temperature_c"], unit)
    feels = temp_convert(current["feels_like_c"], unit)
    st.markdown(f"""
    <div class="weather-banner">
        <div>
            <div class="weather-temp">{t:.1f}{unit_symbol}</div>
            <div class="weather-sub">Feels like {feels:.1f}{unit_symbol}</div>
            <div class="weather-sub">Condition: {current['condition']} | Source: {current.get('source','API')} | Updated: {current['updated_time']}</div>
        </div>
        <div class="weather-big-icon">{icon(current['condition'])}</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1: card("Humidity", f"{current['humidity_pct']:.0f}%", "Live current humidity", "💧")
    with c2: card("Wind Speed", f"{current['wind_speed_kmh']:.1f}", "km/h", "💨")
    with c3: card("Rain", f"{current['rain_mm']:.1f}", "mm current rain", "🌧️")
    with c4: card("Cloud Cover", f"{current['cloud_pct']:.0f}%", "Live cloud cover", "☁️")

    col1, col2 = st.columns([2, 1])
    with col1:
        fig = px.line(hourly.head(48), x="time", y="temperature_c", title="Next 48 Hours Temperature")
        fig.update_layout(template="plotly_dark", height=430)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = go.Figure(go.Indicator(mode="gauge+number", value=float(current["uv_index"]), title={"text": "UV Index"}, gauge={"axis": {"range": [0, 11]}}))
        fig.update_layout(template="plotly_dark", height=430)
        st.plotly_chart(fig, use_container_width=True)

elif page == "🤖 AI Based Forecasting":
    st.markdown("<div class='section-title'>🤖 AI Based Forecasting</div>", unsafe_allow_html=True)
    days = st.slider("Forecast Days", 1, 14, 7)
    forecast = api_get(f"/forecast/{selected_city}?days={days}")
    fdf = pd.DataFrame(forecast["forecast"])

    c1, c2, c3 = st.columns(3)
    with c1: card("AI Model", forecast["model_name"], "Backend forecasting engine", "🧠")
    with c2: card("Avg AI Temp", f"{forecast['average_ai_temperature_c']:.1f}°C", "Predicted average", "🌡️")
    with c3: card("Days", str(days), "Selected forecast range", "📅")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fdf["date"], y=fdf["ai_predicted_avg_temp_c"], mode="lines+markers", name="AI Avg Temp"))
    fig.add_trace(go.Bar(x=fdf["date"], y=fdf["rain_probability_pct"], name="Rain Probability %"))
    fig.update_layout(title="AI Forecast + Rain Probability", template="plotly_dark", height=520)
    st.plotly_chart(fig, use_container_width=True)
    st.info(forecast["model_note"])
    st.dataframe(fdf, use_container_width=True)

elif page == "📈 Charts":
    st.markdown("<div class='section-title'>📈 Live Weather Charts</div>", unsafe_allow_html=True)
    chart = st.selectbox("Choose Chart", ["Hourly Temperature", "Rain Probability", "Humidity", "Wind Speed", "Daily Max/Min Temperature", "UV Index"])
    if chart == "Hourly Temperature":
        fig = px.line(hourly.head(72), x="time", y="temperature_c", title="Hourly Temperature")
    elif chart == "Rain Probability":
        fig = px.bar(hourly.head(72), x="time", y="rain_probability_pct", title="Rain Probability")
    elif chart == "Humidity":
        fig = px.line(hourly.head(72), x="time", y="humidity_pct", title="Humidity")
    elif chart == "Wind Speed":
        fig = px.line(hourly.head(72), x="time", y="wind_speed_kmh", title="Wind Speed")
    elif chart == "UV Index":
        fig = px.line(hourly.head(72), x="time", y="uv_index", title="UV Index")
    else:
        fig = px.line(daily, x="date", y=["max_temp_c", "min_temp_c"], title="Daily Max/Min Temperature")
    fig.update_layout(template="plotly_dark", height=560)
    st.plotly_chart(fig, use_container_width=True)

elif page == "📊 Analysis":
    st.markdown("<div class='section-title'>📊 Weather Analysis</div>", unsafe_allow_html=True)
    analysis = api_get(f"/analysis/{selected_city}")
    c1, c2, c3, c4 = st.columns(4)
    with c1: card("Avg Max Temp", f"{analysis['avg_max_temp_c']:.1f}°C", "Next 14 days", "🌡️")
    with c2: card("Avg Min Temp", f"{analysis['avg_min_temp_c']:.1f}°C", "Next 14 days", "❄️")
    with c3: card("Total Rain", f"{analysis['total_rain_mm']:.1f} mm", "Next 14 days", "🌧️")
    with c4: card("Max Wind", f"{analysis['max_wind_kmh']:.1f}", "km/h", "💨")
    st.success(analysis["summary"])
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🔥 Hottest Day")
        st.json(analysis["hottest_day"])
    with col2:
        st.markdown("### 🌧️ Rainiest Day")
        st.json(analysis["rainiest_day"])

elif page == "🧹 Clean Data Show":
    st.markdown("<div class='section-title'>🧹 Clean Data Show</div>", unsafe_allow_html=True)
    clean_pack = api_get(f"/clean-data/{selected_city}")
    tab1, tab2, tab3 = st.tabs(["Current Clean Data", "Hourly Clean Data", "Daily Clean Data"])
    with tab1:
        st.json(clean_pack["current_clean_data"])
    with tab2:
        hdf = pd.DataFrame(clean_pack["hourly_clean_data"])
        st.dataframe(hdf, use_container_width=True)
        st.download_button("⬇️ Download Hourly CSV", hdf.to_csv(index=False), f"{selected_city}_hourly.csv", "text/csv")
    with tab3:
        ddf = pd.DataFrame(clean_pack["daily_clean_data"])
        st.dataframe(ddf, use_container_width=True)
        st.download_button("⬇️ Download Daily CSV", ddf.to_csv(index=False), f"{selected_city}_daily.csv", "text/csv")
    st.markdown("### Data Quality")
    st.json(clean_pack["data_quality"])

elif page == "🌍 City Comparison":
    st.markdown("<div class='section-title'>🌍 City Comparison</div>", unsafe_allow_html=True)
    compare = api_get("/compare")
    cdf = pd.DataFrame(compare["cities"])
    fig1 = px.bar(cdf, x="city", y="temperature_c", color="condition", title="Live Temperature Comparison")
    fig1.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(fig1, use_container_width=True)
    fig2 = px.scatter(cdf, x="humidity_pct", y="temperature_c", size="wind_speed_kmh", color="city", title="Humidity vs Temperature")
    fig2.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(cdf, use_container_width=True)
    st.download_button("⬇️ Download Comparison CSV", cdf.to_csv(index=False), "city_comparison.csv", "text/csv")

elif page == "🚨 Alerts System":
    st.markdown("<div class='section-title'>🚨 Alerts System</div>", unsafe_allow_html=True)
    for a in api_get(f"/alerts/{selected_city}")["alerts"]:
        text = f"**{a['title']}** — {a['message']}"
        if a["level"] == "danger": st.error(text)
        elif a["level"] == "warning": st.warning(text)
        elif a["level"] == "safe": st.success(text)
        else: st.info(text)

elif page == "💡 Smart Suggestion System":
    st.markdown("<div class='section-title'>💡 Smart Suggestion System</div>", unsafe_allow_html=True)
    for s in api_get(f"/suggestions/{selected_city}")["suggestions"]:
        st.success(s)
    st.markdown("### Personal Weather Plan")
    if current["rain_mm"] > 0:
        st.info("Prefer indoor work or carry umbrella if travel is necessary.")
    elif current["temperature_c"] >= 35:
        st.warning("Avoid afternoon outdoor work. Morning/evening is better.")
    else:
        st.success("Normal outdoor activity is okay.")

elif page == "⚙️ Settings":
    st.markdown("<div class='section-title'>⚙️ Settings</div>", unsafe_allow_html=True)
    st.markdown("""
### Included Pages

✅ Dashboard  
✅ AI Based Forecasting  
✅ Charts  
✅ Analysis  
✅ Clean Data Show  
✅ City Comparison  
✅ Alerts System  
✅ Smart Suggestion System  
✅ Live Weather API without API key  
✅ Refresh button  
✅ City-change update  
✅ CSV download  

### Easiest Run

Double click:

```text
START_PROJECT.bat
```

### Manual Run

Terminal 1:

```bash
cd backend
python -m uvicorn main:app --reload
```

Terminal 2:

```bash
cd frontend
python -m streamlit run app.py
```
""")

st.markdown("<div class='footer'>Max AI Weather Pro | Streamlit Frontend + FastAPI Backend + Open‑Meteo Live API</div>", unsafe_allow_html=True)