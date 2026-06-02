---
name: weather
track: bonus
kind: live_api
provider: Open-Meteo
requires_env: []
inputs: [location, days]
outputs: [location, latitude, longitude, current_temperature_c, current_windspeed_kmh, current_weather_description, daily_forecast]
side_effect: false
requires_confirmation: false
---

Fetch current weather and a short daily forecast for a location using Open-Meteo.
