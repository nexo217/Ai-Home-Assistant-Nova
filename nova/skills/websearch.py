# skills/websearch.py

from tts import speak


def handle_web_search(params, session):
    query = params.get("query")

    if not query:
        return {
            "speech": "Wonach soll ich im Internet suchen?",
            "expecting_user_response": True
        }

    speak("Okay, ich schaue kurz im Internet nach...")

    # ---- HIER: echte Suche ----
    # z.B. DuckDuckGo, SerpAPI, Bing, eigene Scraper
    # Platzhalter:
    search_result = (
        "Laut aktuellen Quellen ist der Eiffelturm 1889 fertiggestellt worden "
        "und damit 135 Jahre alt."
    )

    speak(search_result)

    return {
        "speech": search_result,
        "state_updates": {
            "last_web_query": query
        }
    }
