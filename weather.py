# Save as: weather.py

import requests
import config

# Mapping full country names & aliases to official 2-letter ISO country codes
COUNTRY_MAP = {
    # North America
    "canada": "CA",
    "united states": "US",
    "united states of america": "US",
    "america": "US",
    "usa": "US",
    "mexico": "MX",

    # Europe
    "united kingdom": "GB",
    "uk": "GB",
    "great britain": "GB",
    "england": "GB",
    "scotland": "GB",
    "wales": "GB",
    "germany": "DE",
    "france": "FR",
    "italy": "IT",
    "spain": "ES",
    "portugal": "PT",
    "netherlands": "NL",
    "holland": "NL",
    "belgium": "BE",
    "switzerland": "CH",
    "austria": "AT",
    "sweden": "SE",
    "norway": "NO",
    "denmark": "DK",
    "finland": "FI",
    "poland": "PL",
    "greece": "GR",
    "ireland": "IE",
    "turkey": "TR",
    "ukraine": "UA",

    # Asia & Middle East
    "japan": "JP",
    "china": "CN",
    "india": "IN",
    "south korea": "KR",
    "korea": "KR",
    "singapore": "SG",
    "thailand": "TH",
    "vietnam": "VN",
    "philippines": "PH",
    "indonesia": "ID",
    "malaysia": "MY",
    "pakistan": "PK",
    "saudi arabia": "SA",
    "united arab emirates": "AE",
    "uae": "AE",
    "israel": "IL",

    # Oceania
    "australia": "AU",
    "new zealand": "NZ",

    # South America
    "brazil": "BR",
    "argentina": "AR",
    "chile": "CL",
    "colombia": "CO",
    "peru": "PE",

    # Africa
    "south africa": "ZA",
    "egypt": "EG",
    "nigeria": "NG",
    "kenya": "KE",
    "morocco": "MA"
}

# Reverse mapping: Converts 2-letter codes from OpenWeather to full names for Discord display
FULL_COUNTRY_NAMES = {
    "CA": "Canada",
    "US": "United States",
    "GB": "United Kingdom",
    "MX": "Mexico",
    "DE": "Germany",
    "FR": "France",
    "IT": "Italy",
    "ES": "Spain",
    "PT": "Portugal",
    "NL": "Netherlands",
    "BE": "Belgium",
    "CH": "Switzerland",
    "AT": "Austria",
    "SE": "Sweden",
    "NO": "Norway",
    "DK": "Denmark",
    "FI": "Finland",
    "PL": "Poland",
    "GR": "Greece",
    "IE": "Ireland",
    "TR": "Turkey",
    "UA": "Ukraine",
    "JP": "Japan",
    "CN": "China",
    "IN": "India",
    "KR": "South Korea",
    "SG": "Singapore",
    "TH": "Thailand",
    "VN": "Vietnam",
    "PH": "Philippines",
    "ID": "Indonesia",
    "MY": "Malaysia",
    "PK": "Pakistan",
    "SA": "Saudi Arabia",
    "AE": "United Arab Emirates",
    "IL": "Israel",
    "AU": "Australia",
    "NZ": "New Zealand",
    "BR": "Brazil",
    "AR": "Argentina",
    "CL": "Chile",
    "CO": "Colombia",
    "PE": "Peru",
    "ZA": "South Africa",
    "EG": "Egypt",
    "NG": "Nigeria",
    "KE": "Kenya",
    "MA": "Morocco"
}


def clean_location_input(city_input: str) -> str:
    """Converts full country names in user input into 2-letter ISO codes for the API call."""
    parts = [p.strip() for p in city_input.split(",")]

    if len(parts) > 1:
        last_part = parts[-1].lower()
        if last_part in COUNTRY_MAP:
            parts[-1] = COUNTRY_MAP[last_part]
            return ", ".join(parts)

    return city_input


def get_weather_emoji(description: str) -> str:
    desc = description.lower()
    if "heavy rain" in desc:
        return "☔"
    elif "thunderstorm" in desc:
        return "⛈️"
    elif "snow" in desc:
        return "❄️"
    elif "clear" in desc:
        return "☀️"
    elif "cloud" in desc:
        return "☁️"
    elif "tornado" in desc:
        return "🌪️"
    elif "light rain" in desc:
        return "🌂"
    else:
        return "🌡️"


def get_forecast_image(description: str) -> str:
    desc = description.lower()
    if "rain" in desc or "drizzle" in desc:
        return "https://images.unsplash.com/photo-1519692933481-e162a57d6721?w=800"
    elif "thunderstorm" in desc:
        return "https://images.unsplash.com/photo-1605727216801-e27ce1d0cc28?w=800"
    elif "snow" in desc:
        return "https://images.unsplash.com/photo-1517299321609-52687d1bc55a?w=800"
    elif "clear" in desc:
        return "https://images.unsplash.com/photo-1601297183305-6df142704ea2?w=800"
    elif "cloud" in desc:
        return "https://images.unsplash.com/photo-1534088568595-a066f410bcda?w=800"
    elif "tornado" in desc or "squall" in desc:
        return "https://images.unsplash.com/photo-1527482797697-8795b05a13fe?w=800"
    else:
        return "https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?w=800"


def fetch_weather_data(city: str, units: str = "metric") -> dict:
    formatted_city = clean_location_input(city)
    url = f"http://api.openweathermap.org/data/2.5/weather?q={formatted_city}&appid={config.WEATHER_API_KEY}&units={units}"
    unit_symbol = "°C" if units == "metric" else "°F"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            description = data['weather'][0]['description'].capitalize()
            emoji = get_weather_emoji(description)

            main_condition = data['weather'][0]['main'].lower()
            desc_lower = description.lower()

            alerts = []
            if "hurricane" in desc_lower or "tropical storm" in desc_lower:
                alerts.append("🌀 **HURRICANE WARNING**: Severe tropical system detected in the region!")
            elif main_condition == "squall":
                alerts.append("🌀 **SQUALL ALERT**: High-speed winds and severe weather active!")
            elif main_condition == "tornado":
                alerts.append("🌪️ **TORNADO WARNING**: Rotary wind activity detected!")
            elif main_condition == "thunderstorm":
                alerts.append("⛈️ **STORM ALERT**: Severe thunderstorm active in the area!")
            elif "heavy" in desc_lower and "rain" in desc_lower:
                alerts.append("☔ **RAIN ALERT**: Heavy rainfall reported.")

            icon_code = data['weather'][0]['icon']
            icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"

            raw_country = data['sys']['country'].upper()
            display_country = FULL_COUNTRY_NAMES.get(raw_country, raw_country)

            return {
                "success": True,
                "city": data['name'],
                "country": display_country,
                "temp": data['main']['temp'],
                "feels_like": data['main']['feels_like'],
                "humidity": data['main']['humidity'],
                "description": f"{emoji} {description}",
                "alerts": alerts,
                "icon_url": icon_url,
                "unit_symbol": unit_symbol,
                "forecast_image": get_forecast_image(description)
            }
        else:
            return {"success": False, "status_code": response.status_code}
    except Exception as e:
        print(f"[Weather Module Error]: {e}")
        return {"success": False, "status_code": 500}


def fetch_forecast_data(city: str, days: int = 1, units: str = "metric") -> dict:
    formatted_city = clean_location_input(city)
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={formatted_city}&appid={config.WEATHER_API_KEY}&units={units}"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            forecast_list = []
            is_single_day = (days <= 1)

            if is_single_day:
                limit = 4
                step = 1
                first_entry_desc = data['list'][0]['weather'][0]['description']
                forecast_image_url = get_forecast_image(first_entry_desc)
            else:
                limit = min(days * 8, len(data['list']))
                step = 8
                forecast_image_url = None

            for entry in data['list'][:limit:step]:
                desc = entry['weather'][0]['description'].capitalize()
                emoji = get_weather_emoji(desc)
                label = entry['dt_txt'].split(" ")[1][:5] if is_single_day else entry['dt_txt'].split(" ")[0]

                forecast_list.append({
                    "label": f"⏰ {label}" if is_single_day else f"🗓️ {label}",
                    "temp": entry['main']['temp'],
                    "feels_like": entry['main']['feels_like'],
                    "humidity": entry['main']['humidity'],
                    "description": f"{emoji} {desc}"
                })

            raw_country = data['city']['country'].upper()
            display_country = FULL_COUNTRY_NAMES.get(raw_country, raw_country)

            return {
                "success": True,
                "city": data['city']['name'],
                "country": display_country,
                "forecasts": forecast_list,
                "unit": "°C" if units == "metric" else "°F",
                "is_single_day": is_single_day,
                "forecast_image": forecast_image_url
            }
        else:
            return {"success": False, "status_code": response.status_code}
    except Exception as e:
        print(f"[Forecast Module Error]: {e}")
        return {"success": False, "status_code": 500}