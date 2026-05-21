import pandas as pd
import numpy as np
import joblib
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import WeatherHistory
from ml_pipeline.train_model import train_predictive_model
import os
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

def evaluate_model_drift():
    print("Executing automated model verification scan...")
    db: Session = SessionLocal()
    try:
        # Pull recent historical records to cross-verify model accuracy
        records = db.query(WeatherHistory).order_by(WeatherHistory.timestamp.desc()).limit(100).all()
        if len(records) < 50:
            print("Insufficient database history data to establish drift baselines. Aborting scan.")
            return

        # Prepare evaluation dataframes
        actual_rain = [r.actual_precipitation for r in records if r.actual_precipitation is not None]
        predicted_rain = [r.predicted_precipitation for r in records if r.predicted_precipitation is not None]

        if len(actual_rain) < 20:
            print("Insufficient labeled target entries for error vector assessment.")
            return

        # Calculate Mean Squared Error (MSE) baseline
        mse = np.mean((np.array(actual_rain) - np.array(predicted_rain)) ** 2)
        print(f"Current Pipeline Error Vector Metrics [MSE]: {round(mse, 4)}")

        # Drift Threshold Check: If MSE exceeds 0.75, force model retraining
        DRIFT_THRESHOLD = 0.75
        if mse > DRIFT_THRESHOLD:
            print(f"Warning: Drift threshold broken ({mse} > {DRIFT_THRESHOLD}). Triggering pipeline retraining run...")
            train_predictive_model()
            print("Model successfully updated with recent database variants.")
        else:
            print("Model accuracy profile remains within nominal operating tolerances.")

    except Exception as e:
        print(f"Drift monitoring runtime failure: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    evaluate_model_drift()