import os
import warnings
import joblib
import httpx
import pandas as pd
from bs4 import BeautifulSoup
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend import models, database
from backend.database import engine, get_db
from backend.weather_service import fetch_live_weather
from pydantic import BaseModel, Field

warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Farm-Weather AI Predictive Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FALLBACK_PRICES = {
    "paddy": {"price": "₹2,180 / Quintal", "market": "Kanhangad Hub (Nominal)"},
    "pepper": {"price": "₹64,500 / Quintal", "market": "Kasaragod Mandi (Nominal)"},
    "carrot": {"price": "₹3,900 / Quintal", "market": "Kozhikode APMC (Nominal)"},
    "ginger": {"price": "₹12,400 / Quintal", "market": "Nileshwar Market (Nominal)"}
}

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(base_dir, "ml_pipeline", "weather_model.pkl")

if os.path.exists(model_path):
    try:
        ml_model = joblib.load(model_path)
        print("[SUCCESS] Machine Learning predictive matrix initialized.")
    except Exception as e:
        print(f"[ERROR] Failed to load model binary: {str(e)}")
        ml_model = None
else:
    print(f"[WARNING] weather_model.pkl missing at {model_path}. Running on analytical fallback triggers.")
    ml_model = None

class WeatherPredictionResponse(BaseModel):
    status: str = Field(..., description="Calculated weather status description string")
    predicted_rain_mm: float = Field(..., description="Peak predicted precipitation amount in millimeters")
    temperature: float = Field(..., description="Maximum expected daily temperature value")
    min_temp: float = Field(..., description="Minimum expected daily temperature value")
    windspeed: float = Field(..., description="Maximum expected daily wind velocity")
    error_logged: bool = Field(False, description="Flags whether pipeline fell back onto safety mock metrics")

@app.get("/api/weather/predict", response_model=WeatherPredictionResponse)
async def predict_rain(
    day_offset: int = 0, 
    lat: float = 12.3311, 
    lon: float = 75.0915, 
    db: Session = Depends(get_db)
):
    try:
        raw_data = await fetch_live_weather(lat, lon)
        hourly = raw_data.get("hourly", {})
        
        if not hourly or "time" not in hourly or "temperature_2m" not in hourly:
            raise ValueError("External Open-Meteo payload missing vital structural parameters.")
            
        start_idx = day_offset * 24
        end_idx = start_idx + 24
        
        day_times = hourly.get("time", [])[start_idx:end_idx]
        day_temps = hourly.get("temperature_2m", [])[start_idx:end_idx]
        day_winds = hourly.get("wind_speed_10m", [])[start_idx:end_idx]
        day_dirs = hourly.get("wind_direction_10m", [])[start_idx:end_idx]
        day_lights = hourly.get("is_day", [])[start_idx:end_idx]
        
        if not day_temps or len(day_temps) < 24:
            raise IndexError("Requested day offset bounds exceed live timeline telemetry boundaries.")

        past_records = db.query(models.WeatherHistory).order_by(models.WeatherHistory.timestamp.desc()).limit(4).all()
        if len(past_records) >= 4:
            temp_change_3h = past_records[0].temperature - past_records[3].temperature
            wind_change_3h = past_records[0].wind_speed - past_records[3].wind_speed
        else:
            temp_change_3h, wind_change_3h = 0.0, 0.0

        if ml_model is None:
            max_predicted_rain = 1.85 if max(day_temps) > 29.5 else 0.0
        else:
            feature_columns = [
                "temperature", "wind_speed", "wind_direction", 
                "is_day", "temp_change_3h", "wind_change_3h"
            ]
            
            max_predicted_rain = 0.0
            for i in range(len(day_temps)):
                features_df = pd.DataFrame([[
                    day_temps[i], day_winds[i], day_dirs[i], day_lights[i],
                    temp_change_3h, wind_change_3h
                ]], columns=feature_columns)
                
                hour_rain = ml_model.predict(features_df)[0]
                if hour_rain > max_predicted_rain:
                    max_predicted_rain = hour_rain

        return {
            "status": "Rain expected" if max_predicted_rain > 0.5 else "Clear skies expected",
            "predicted_rain_mm": round(max_predicted_rain, 2),
            "temperature": max(day_temps),
            "min_temp": min(day_temps),
            "windspeed": max(day_winds),
            "error_logged": False
        }

    except Exception as e:
        print(f"[CRITICAL PIPELINE EXCEPTION HANDLED] System log trace: {str(e)}")
        return {
            "status": "System running on localized historical parameters",
            "predicted_rain_mm": 0.0,
            "temperature": 28.0,
            "min_temp": 24.0,
            "windspeed": 12.5,
            "error_logged": True
        }

@app.get("/api/market/live-prices")
async def get_live_mandi_prices():
    try:
        url = "https://www.agmarknet.gov.in/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, headers=headers)
            
        if response.status_code != 200:
            return FALLBACK_PRICES

        soup = BeautifulSoup(response.text, "html.parser")
        table_rows = soup.find_all("tr")
        
        scraped_prices = {}
        
        for row in table_rows:
            cells = row.find_all("td")
            if len(cells) >= 6:
                market = cells[0].text.strip()
                commodity = cells[2].text.strip().lower()
                modal_price = cells[5].text.strip()
                
                if "paddy" in commodity or "rice" in commodity:
                    scraped_prices["paddy"] = {"price": f"₹{modal_price} / Quintal", "market": f"{market} Mandi"}
                elif "pepper" in commodity:
                    scraped_prices["pepper"] = {"price": f"₹{modal_price} / Quintal", "market": f"{market} Mandi"}
                elif "carrot" in commodity:
                    scraped_prices["carrot"] = {"price": f"₹{modal_price} / Quintal", "market": f"{market} Mandi"}
                elif "ginger" in commodity:
                    scraped_prices["ginger"] = {"price": f"₹{modal_price} / Quintal", "market": f"{market} Mandi"}

        for crop_key, fallback_value in FALLBACK_PRICES.items():
            if crop_key not in scraped_prices:
                scraped_prices[crop_key] = fallback_value
                
        return scraped_prices

    except Exception as e:
        print(f"[MARKET ENGINE DROPOUT] Returning local matrix profiles: {str(e)}")
        return FALLBACK_PRICES