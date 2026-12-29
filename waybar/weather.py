#!/usr/bin/env python3
"""Hava durumu (Open-Meteo, anahtar istemez). panel.py bu dosyayı modül olarak kullanır.
  weather.py bar   waybar için JSON yazar
Seçilen şehirler: ~/.local/state/waybar/weather.json
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

STATE = os.path.join(os.environ.get("XDG_STATE_HOME", os.path.expanduser("~/.local/state")), "waybar/weather.json")
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "waybar")
MAX_AGE = 900
DEFAULT = {"places": [{"name": "Istanbul", "region": "Türkiye", "lat": 41.0138, "lon": 28.9497}], "current": 0, "show": ["temp"]}
FIELDS = {"temp": "Temperature", "feels": "Feels like", "rain": "Rain", "wind": "Wind"}

# WMO kodu → (gündüz simgesi, gece simgesi, metin)
CODES = {0: ("☀️", "🌙", "Clear"), 1: ("🌤️", "🌙", "Mostly clear"), 2: ("⛅", "☁️", "Partly cloudy"), 3: ("☁️", "☁️", "Cloudy"),
         45: ("🌫️", "🌫️", "Fog"), 48: ("🌫️", "🌫️", "Freezing fog"),
         51: ("🌦️", "🌧️", "Light drizzle"), 53: ("🌦️", "🌧️", "Drizzle"), 55: ("🌧️", "🌧️", "Heavy drizzle"),
         56: ("🌧️", "🌧️", "Freezing drizzle"), 57: ("🌧️", "🌧️", "Freezing drizzle"),
         61: ("🌦️", "🌧️", "Light rain"), 63: ("🌧️", "🌧️", "Rain"), 65: ("🌧️", "🌧️", "Heavy rain"),
         66: ("🌧️", "🌧️", "Freezing rain"), 67: ("🌧️", "🌧️", "Freezing rain"),
         71: ("🌨️", "🌨️", "Light snow"), 73: ("🌨️", "🌨️", "Snow"), 75: ("❄️", "❄️", "Heavy snow"), 77: ("🌨️", "🌨️", "Snow grains"),
         80: ("🌦️", "🌧️", "Light showers"), 81: ("🌧️", "🌧️", "Showers"), 82: ("🌧️", "🌧️", "Heavy showers"),
         85: ("🌨️", "🌨️", "Snow showers"), 86: ("❄️", "❄️", "Heavy snow showers"),
         95: ("⛈️", "⛈️", "Thunderstorm"), 96: ("⛈️", "⛈️", "Thunderstorm, hail"), 99: ("⛈️", "⛈️", "Thunderstorm, hail")}


def describe(code, day=True):
    d, n, text = CODES.get(code, ("🌡️", "🌡️", "Unknown"))
    return (d if day else n), text


def load():
    try:
        with open(STATE) as f:
            s = {**DEFAULT, **json.load(f)}
        s["current"] = min(max(int(s["current"]), 0), len(s["places"]) - 1)
        return s if s["places"] else json.loads(json.dumps(DEFAULT))
    except (OSError, ValueError, TypeError):
        return json.loads(json.dumps(DEFAULT))


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(path + ".new", path)


def save(state):
    write_json(STATE, state)


def get_json(url, **query):
    with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(query), timeout=8) as r:
        return json.load(r)


def search(text):
    found = get_json("https://geocoding-api.open-meteo.com/v1/search", name=text, count=5, language="en").get("results", [])
    return [{"name": p["name"], "region": ", ".join(x for x in (p.get("admin1"), p.get("country")) if x and x != p["name"]),
             "lat": p["latitude"], "lon": p["longitude"]} for p in found]


def forecast(place):
    """15 dakikalık önbellek; bağlantı yoksa eski veri, o da yoksa None."""
    path = os.path.join(CACHE, "weather-%.2f-%.2f.json" % (place["lat"], place["lon"]))
    old = None
    try:
        with open(path) as f:
            old = json.load(f)
        if time.time() - os.path.getmtime(path) < MAX_AGE:
            return old
    except (OSError, ValueError):
        pass
    try:
        new = get_json("https://api.open-meteo.com/v1/forecast", latitude=place["lat"], longitude=place["lon"],
                       current="temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
                       hourly="temperature_2m,precipitation_probability,weather_code,is_day",
                       daily="weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                       timezone="auto", forecast_days=6)
        write_json(path, new)
        return new
    except (OSError, ValueError):
        return old


def next_hours(data, count):
    """İçinde bulunulan saatten başlayan satır numaraları."""
    now = data["current"]["time"][:13]
    start = next((i for i, t in enumerate(data["hourly"]["time"]) if t[:13] >= now), 0)
    return range(start, min(start + count, len(data["hourly"]["time"])))


def bar_text(state, data):
    c = data["current"]
    rain = data["hourly"]["precipitation_probability"][next_hours(data, 1)[0]]
    values = {"temp": "%d°" % round(c["temperature_2m"]), "feels": "~%d°" % round(c["apparent_temperature"]),
              "rain": "󰖗 %d%%" % (rain or 0), "wind": "󰖝 %d km/h" % round(c["wind_speed_10m"])}
    shown = [values[k] for k in FIELDS if k in state["show"]]
    return "  ".join([describe(c["weather_code"], c["is_day"])[0]] + shown)


def bar():
    state = load()
    data = None
    for wait in (0, 5, 10, 20, 40):       # açılışta ağ geç gelebilir
        time.sleep(wait)
        data = forecast(state["places"][state["current"]])
        if data:
            break
    print(json.dumps({"text": bar_text(state, data) if data else "󰖪 weather"}, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["bar"]:
        bar()
    else:
        print(__doc__); sys.exit(2)
