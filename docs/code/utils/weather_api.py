"""Weather API wrapper — fetches real-time weather for a given city."""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY", "")
BASE_URL = "https://api.openweathermap.org/data/2.5"


def get_weather(city: str) -> dict:
    """Return weather dict for a city. Falls back to mock data if no API key."""
    if not API_KEY or API_KEY.startswith("your_"):
        return _mock_weather(city)

    try:
        # Current weather
        resp = requests.get(
            f"{BASE_URL}/weather",
            params={"q": city, "appid": API_KEY, "units": "metric", "lang": "zh_cn"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        # Forecast (5-day / 3-hour)
        forecast_resp = requests.get(
            f"{BASE_URL}/forecast",
            params={"q": city, "appid": API_KEY, "units": "metric", "lang": "zh_cn"},
            timeout=10,
        )
        forecast_resp.raise_for_status()
        forecast_data = forecast_resp.json()

        return {
            "city": city,
            "current": {
                "temp": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "description": data["weather"][0]["description"],
                "wind_speed": data["wind"]["speed"],
                "icon": data["weather"][0]["icon"],
            },
            "forecast": _parse_forecast(forecast_data),
        }
    except requests.HTTPError as e:
        status = e.response.status_code if e.response is not None else 0
        if status in (401, 403, 404):
            return _mock_weather(city)
        return {"error": f"天气服务暂时不可用 ({status})", "city": city}
    except requests.ConnectionError:
        return {"error": "无法连接天气服务，请检查网络", "city": city}
    except requests.Timeout:
        return {"error": "天气服务请求超时", "city": city}
    except Exception as e:
        return {"error": "天气查询异常，已使用演示数据", "city": city}


def _parse_forecast(data: dict) -> list:
    """Extract daily summary from 3-hour forecast chunks."""
    daily = {}
    for item in data.get("list", []):
        date = item["dt_txt"].split(" ")[0]
        if date not in daily:
            daily[date] = {
                "date": date,
                "temp_min": item["main"]["temp_min"],
                "temp_max": item["main"]["temp_max"],
                "descriptions": [],
            }
        daily[date]["temp_min"] = min(daily[date]["temp_min"], item["main"]["temp_min"])
        daily[date]["temp_max"] = max(daily[date]["temp_max"], item["main"]["temp_max"])
        desc = item["weather"][0]["description"]
        if desc not in daily[date]["descriptions"]:
            daily[date]["descriptions"].append(desc)
    return list(daily.values())[:5]


def _mock_weather(city: str) -> dict:
    """Demo weather data so the app runs without an API key."""
    return {
        "city": city,
        "current": {
            "temp": 22,
            "feels_like": 21,
            "humidity": 55,
            "description": "晴",
            "wind_speed": 3.5,
            "icon": "01d",
        },
        "forecast": [
            {"date": "2026-05-04", "temp_min": 18, "temp_max": 26, "descriptions": ["晴", "多云"]},
            {"date": "2026-05-05", "temp_min": 19, "temp_max": 28, "descriptions": ["多云"]},
            {"date": "2026-05-06", "temp_min": 17, "temp_max": 24, "descriptions": ["小雨", "阴"]},
            {"date": "2026-05-07", "temp_min": 16, "temp_max": 23, "descriptions": ["阴", "多云"]},
            {"date": "2026-05-08", "temp_min": 20, "temp_max": 30, "descriptions": ["晴"]},
        ],
        "_mock": True,
    }
