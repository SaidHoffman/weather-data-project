import os

import requests

# La API key se lee de una variable de entorno (ver .env.example); nunca se sube al repo.
api_key = os.getenv("WEATHERSTACK_API_KEY")
api_url = "http://api.weatherstack.com/current"
params = {"access_key": api_key, "query": "New York"}


def fetch_weather_data():
    print("Fetching weather data from API...")
    if not api_key:
        raise RuntimeError("Falta la variable de entorno WEATHERSTACK_API_KEY (ver .env.example)")
    try:
        response = requests.get(api_url, params=params)
        response.raise_for_status()
        print("API Response successful!")
        return response.json() 
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
        raise

def mock_fetch_data():
    return {'request': {'type': 'City', 'query': 'New York, United States of America', 'language': 'en', 'unit': 'm'}, 'location': {'name': 'New York', 'country': 'United States of America', 'region': 'New York', 'lat': '40.714', 'lon': '-74.006', 'timezone_id': 'America/New_York', 'localtime': '2026-04-26 18:24', 'localtime_epoch': 1777227840, 'utc_offset': '-4.0'}, 'current': {'observation_time': '10:24 PM', 'temperature': 13, 'weather_code': 113, 'weather_icons': ['https://cdn.worldweatheronline.com/images/wsymbols01_png_64/wsymbol_0001_sunny.png'], 'weather_descriptions': ['Sunny'], 'astro': {'sunrise': '06:01 AM', 'sunset': '07:47 PM', 'moonrise': '02:55 PM', 'moonset': '03:37 AM', 'moon_phase': 'Waxing Gibbous', 'moon_illumination': 70}, 'air_quality': {'co': '600.85', 'no2': '79.75', 'o3': '9', 'so2': '9.05', 'pm2_5': '19.45', 'pm10': '20.05', 'us-epa-index': '2', 'gb-defra-index': '2'}, 'wind_speed': 11, 'wind_degree': 138, 'wind_dir': 'SE', 'pressure': 1021, 'precip': 0, 'humidity': 51, 'cloudcover': 0, 'feelslike': 12, 'uv_index': 1, 'visibility': 16, 'is_day': 'yes'}}

    