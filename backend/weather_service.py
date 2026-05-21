import httpx

async def fetch_live_weather(lat: float, lon: float):
    # Dynamic URL injecting coordinates straight from the user's browser location
    api_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m,wind_speed_10m,wind_direction_10m,is_day&timezone=auto"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(api_url)
        if response.status_code != 200:
            raise Exception("Failed to fetch weather data from Open-Meteo")
        return response.json()