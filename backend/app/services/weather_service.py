from abc import ABC, abstractmethod
from pydantic import BaseModel, ConfigDict, Field


class WeatherData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float
    longitude: float
    condition: str = Field(..., description="Weather condition (e.g., clear, heavy_rain, storm, fog)")
    temperature_c: float
    rainfall_mm: float
    wind_speed_kmh: float
    visibility_km: float


class WeatherService(ABC):
    @abstractmethod
    def get_weather(self, latitude: float, longitude: float) -> WeatherData:
        raise NotImplementedError


class MockWeatherService(WeatherService):
    def get_weather(self, latitude: float, longitude: float) -> WeatherData:
        if latitude > 30.0:
            return WeatherData(
                latitude=latitude,
                longitude=longitude,
                condition="heavy_rain",
                temperature_c=18.5,
                rainfall_mm=45.0,
                wind_speed_kmh=35.0,
                visibility_km=1.5,
            )
        elif latitude < 0.0:
            return WeatherData(
                latitude=latitude,
                longitude=longitude,
                condition="storm",
                temperature_c=22.0,
                rainfall_mm=80.0,
                wind_speed_kmh=65.0,
                visibility_km=0.8,
            )
        else:
            return WeatherData(
                latitude=latitude,
                longitude=longitude,
                condition="clear",
                temperature_c=28.0,
                rainfall_mm=0.0,
                wind_speed_kmh=10.0,
                visibility_km=10.0,
            )