from __future__ import annotations

import requests
import urllib.parse
from typing import Any

WEATHER_CODE_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _describe_weather_code(code: int) -> str:
    return WEATHER_CODE_MAP.get(code, f"Weather code {code}")


def get_weather(location: str, days: int = 1) -> dict[str, Any]:
    """Fetch current weather and daily forecast for a location."""
    if not location.strip():
        return {"error": "Location is required."}

    try:
        encoded = urllib.parse.quote(location)
        geo_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
            f"?name={encoded}&count=1&language=en&format=json"
        )
        geocode_response = requests.get(geo_url, timeout=10)
        geocode_response.raise_for_status()
        geo_data = geocode_response.json()

        if not geo_data.get("results"):
            return {"error": f"Không tìm thấy địa điểm với tên '{location}'."}

        place = geo_data["results"][0]
        latitude = place.get("latitude")
        longitude = place.get("longitude")
        name = place.get("name")
        country = place.get("country")
        timezone = place.get("timezone") or "auto"

        forecast_url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}&longitude={longitude}"
            f"&current_weather=true&daily=temperature_2m_max,temperature_2m_min,weathercode"
            f"&timezone={urllib.parse.quote(timezone)}"
        )
        forecast_response = requests.get(forecast_url, timeout=10)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()

        current = forecast_data.get("current_weather", {})
        daily = forecast_data.get("daily", {})

        daily_forecast = []
        dates = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        min_temps = daily.get("temperature_2m_min", [])
        weathercodes = daily.get("weathercode", [])

        for date, tmax, tmin, code in zip(dates, max_temps, min_temps, weathercodes):
            daily_forecast.append({
                "date": date,
                "temperature_max_c": tmax,
                "temperature_min_c": tmin,
                "description": _describe_weather_code(code),
            })

        return {
            "location": f"{name}, {country}",
            "latitude": latitude,
            "longitude": longitude,
            "current_temperature_c": current.get("temperature"),
            "current_windspeed_kmh": current.get("windspeed"),
            "current_weather_description": _describe_weather_code(current.get("weathercode", -1)),
            "current_time": current.get("time"),
            "daily_forecast": daily_forecast[: days],
            "source": "open-meteo.com",
        }
    except requests.RequestException as exc:
        return {"error": f"Network error while fetching weather: {exc}"}
    except Exception as exc:
        return {"error": str(exc)}
