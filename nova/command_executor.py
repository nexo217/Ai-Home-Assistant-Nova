# command_executor.py

from logger import log
from skills import lights, weather, timer, websearch

INTENT_MAP = {
    "turn_on_light": lights.handle_turn_on_light,
    "turn_off_light": lights.handle_turn_off_light,
    "get_weather": weather.handle_get_weather,
    "set_timer": timer.handle_set_timer,
    "web_search": websearch.handle_web_search,
}



def execute_commands(commands: list[dict], session):
    spoken_responses = []

    for cmd in commands:
        intent = cmd.get("intent")

        if intent not in INTENT_MAP:
            log("CMD", f"Unbekannter Intent: {intent}")
            continue

        handler = INTENT_MAP[intent]

        try:
            log("CMD", f"Execute intent={intent}, params={cmd}")

            result = handler(cmd, session)

            if not result:
                continue

            # --- State Updates ---
            for key, value in result.get("state_updates", {}).items():
                session.set_state(key, value)
                log("CMD", f"State update: {key}={value}")

            # --- Speech ---
            speech = result.get("speech")
            if speech:
                spoken_responses.append(speech)

        except Exception as e:
            log("CMD", f"Fehler bei {intent}: {e}")

    return spoken_responses
