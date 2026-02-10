
from tts import speak


def handle_get_weather(params, session):
    city = params.get("city")

    # TODO: echte Wetter-API
    weather_text = f"In {city} ist es heute sonnig bei 22 Grad."
    speak(weather_text)
    
    return {
        "speech": weather_text,
        "state_updates": {
            "last_weather_city": city
        }
    }
