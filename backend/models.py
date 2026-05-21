from sqlalchemy import Column, Integer, Float, DateTime
from backend.database import Base
from datetime import datetime

class WeatherHistory(Base):
    __tablename__ = "weather_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, unique=True)
    temperature = Column(Float, nullable=False)
    wind_speed = Column(Float, nullable=False)
    wind_direction = Column(Float, nullable=False)
    is_day = Column(Integer, nullable=False)