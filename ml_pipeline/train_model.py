import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib
import os
import warnings

# Hide the scikit-learn background worker warnings completely
warnings.filterwarnings("ignore", category=UserWarning)

def train_predictive_model():
    print("Initiating time-series data preparation...")
    
    # Safely get the folder paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "historical_weather_data.csv")
    model_output_path = os.path.join(base_dir, "ml_pipeline", "weather_model.pkl")
    
    if not os.path.exists(data_path):
        print(f"Error: Base training data file missing at {data_path}")
        return

    # Load historical weather data curves
    df = pd.read_csv(data_path)
    
    # Sort data by time
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp').reset_index(drop=True)
    
    print("Calculating past trend differences (3-hour lookback updates)...")
    # Calculate how much things changed compared to 3 hours ago
    df['temp_change_3h'] = df['temperature'].diff(periods=3)
    df['wind_change_3h'] = df['wind_speed'].diff(periods=3)
    
    # Drop empty rows created by the lookback formula
    df = df.dropna().reset_index(drop=True)
    
    # Select our smart inputs and target outputs
    feature_cols = [
        'temperature', 'wind_speed', 'wind_direction', 'is_day',
        'temp_change_3h', 'wind_change_3h'
    ]
    target_col = 'rain'
    
    X = df[feature_cols]
    y = df[target_col]
    
    # Split into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training upgraded Random Forest model...")
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    
    # Evaluate accuracy numbers
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    print(f"Model Optimization Complete. Mean Squared Error: {mse:.4f}")
    
    # Save newly compiled binary brain to disk
    joblib.dump(model, model_output_path)
    print(f"Upgraded model saved successfully to: {model_output_path}")

if __name__ == "__main__":
    train_predictive_model()