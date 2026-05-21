import requests
import pandas as pd
from datetime import datetime, timedelta

# Coordinates for the Thalassery/Kanhangad region
LATITUDE = 11.75
LONGITUDE = 75.49

# Calculate the date range: 5 years ago up to yesterday
end_date = datetime.now() - timedelta(days=1)
start_date = end_date - timedelta(days=5*365)

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": start_date.strftime("%Y-%m-%d"),
    "end_date": end_date.strftime("%Y-%m-%d"),
    "hourly": "temperature_2m,wind_speed_10m,wind_direction_10m,is_day,rain",
    "timezone": "auto"
}

print(f"Requesting 5 years of historical data from {params['start_date']} to {params['end_date']}...")

response = requests.get(url, params=params)

if response.status_code == 200:
    data = response.json()
    hourly_data = data["hourly"]
    
    # Load the JSON directly into a Pandas DataFrame (like a virtual Excel sheet)
    df = pd.DataFrame(hourly_data)
    
    # Rename the columns so they are clean and readable
    df.rename(columns={
        "time": "timestamp",
        "temperature_2m": "temperature",
        "wind_speed_10m": "wind_speed",
        "wind_direction_10m": "wind_direction"
    }, inplace=True)
    
    # Machine learning models crash if there are empty cells. Drop any missing data.
    df.dropna(inplace=True)
    
    # Save the cleaned DataFrame directly to a CSV file
    csv_filename = "historical_weather_data.csv"
    df.to_csv(csv_filename, index=False)
    print(f"Extraction Complete! {len(df)} rows securely saved to {csv_filename}")
else:
    print(f"CRITICAL ERROR: Failed to fetch data. Status Code: {response.status_code}")
    print(response.text)