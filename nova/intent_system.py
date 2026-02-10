from gpt import stream_gpt_with_async_tts, client
from config import INTENT_DETECT_SYSTEM_PROMPT, QUICK_INTENT_PROMPT, USER_GENERAL_INFORMATION
from tts import speak_async
from logger import log
from skills import lights, weather, timer
import re
import json
from session import Session

# Mapping von erkannten Intents zu Skill-Funktionen
INTENTS = {
    "turn_on_light": lights.handle_turn_on_light,
    "turn_off_light": lights.handle_turn_off_light,
    "get_weather": weather.handle_get_weather,
    "set_timer": timer.handle_set_timer,
}

def parse_json_from_gpt(content: str) -> dict:
    """
    Extrahiert das erste JSON-Objekt aus GPT-Response.
    Gibt Default {"intent": "chat"} zurück, falls Fehler.
    """
    try:
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            data = json.loads(match.group())
            if "intent" not in data:
                return {"intent": "chat"}
            return data
        else:
            return {"intent": "chat"}
    except Exception as e:
        log("INTENT", f"Fehler beim Parsen von GPT-Intent: {e}")
        return {"intent": "chat"}

def quick_intent_check(user_text: str) -> dict | None:
    messages = [
        {"role": "system", "content": QUICK_INTENT_PROMPT},
        {"role": "user", "content": user_text}
    ]

    response = client.responses.create(
        model="gpt-4.1-nano-2025-04-14",
        input=messages,
        temperature=0,
        max_output_tokens=100
    )

    data = parse_json_from_gpt(response.output_text)

    intent = data.get("intent")

    if intent and intent != "chat":
        log("INTENT", f"Quick intent detected: {data}")
        return data
    
    return None

def detect_intent_with_gpt(user_text: str, session: Session) -> dict:
    system_prompt = f"""
Du bist ein Intent-Resolver für einen Home Assistant.

Regeln:
- Gib AUSSCHLIESSLICH JSON zurück
- Nutze den Dialog-Kontext
- Nutze bekannte Zustände
- Wenn dir ein Parameter unklar ist, setze den Intent auf "chat"

mögliche Intents:
- chat (keine Parameter)
- turn_on_light (Parameter: room)
- turn_off_light (Parameter: room)
- get_weather (Parameter: city)
- set_timer (Parameter: duration)

Beispiel:
"intent": "turn_on_light", "room": "Wohnzimmer"

Bekannte Infos:
{USER_GENERAL_INFORMATION}

Letzter bekannter Raum: {session.state.get("last_room")}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        *session.get_history()[-4:],  # NUR letzter Kontext
        # user message ist bereits in history
    ]

    response = client.responses.create(
        model="gpt-4.1-nano-2025-04-14",
        input=messages,
        temperature=0,
    )

    content = response.output_text
    intent_data = parse_json_from_gpt(content)

    log("INTENT", f"Contextual intent: {intent_data}")
    return intent_data


def execute_intent(intent_data: dict, session: Session):
    intent = intent_data["intent"]

    if intent in INTENTS:
        response = INTENTS[intent](intent_data, session)
        speak_async(response)

        # Kontext merken
        if "room" in intent_data:
            session.state["last_room"] = intent_data["room"]

        session.add_assistant_message(response)
    else:
        speak_async("Das kann ich leider noch nicht.")



def handle_intent(user_text: str, session: Session):

    # # ① Quick GPT
    # quick = quick_intent_check(user_text)
    # if quick:
    #     execute_intent(quick, session)
    #     return

    # 🔹 STUFE 2: Contextual GPT Intent
    intent_data = detect_intent_with_gpt(user_text, session)
    intent = intent_data.get("intent", "chat")

    if intent != "chat":
        execute_intent(intent_data, session)
        return

    # 🔹 STUFE 3: Chat
    stream_gpt_with_async_tts(user_text, session)


