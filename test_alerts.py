# test_alerts.py
from weather import get_weather_emoji

def test_if_elif_alerts():
    # Simulated weather conditions to test your if/elif checks
    test_cases = [
        {"city": "Miami", "main": "Thunderstorm", "description": "heavy thunderstorm with rain"},
        {"city": "New Orleans", "main": "Tornado", "description": "tornado warning active"},
        {"city": "Tampa", "main": "Squall", "description": "squall line approaching"},
        {"city": "San Juan", "main": "Rain", "description": "tropical storm conditions"},
        {"city": "London", "main": "Rain", "description": "light rain"},
        {"city": "Tokyo", "main": "Clear", "description": "clear sky"}
    ]

    print("==================================================")
    print("      RUNNING IF/ELIF WEATHER ALERT TEST          ")
    print("==================================================\n")

    for item in test_cases:
        city = item["city"]
        main_condition = item["main"].lower()
        desc_lower = item["description"].lower()
        emoji = get_weather_emoji(desc_lower)

        alerts = []

        # --- YOUR EXACT IF / ELIF LOGIC ---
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

        # Print results
        print(f"📍 City: {city}")
        print(f"🌤️ Condition: {emoji} {item['description'].title()}")
        print(f"🚨 Active Alerts ({len(alerts)}):")
        if alerts:
            for alert in alerts:
                print(f"   -> {alert}")
        else:
            print("   -> None (Normal weather)")
        print("-" * 50)

if __name__ == "__main__":
    test_if_elif_alerts()