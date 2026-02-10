import threading
import time

from tts import speak
from sounds import play_timer_end_sound

def handle_set_timer(params, session):
    duration = params.get("duration", 1)

    def timer_thread(duration):
        time.sleep(duration * 60)
        play_timer_end_sound()

    threading.Thread(target=timer_thread, args=(duration,), daemon=True).start()

    speech_text = f"Timer auf {duration} Minuten gestellt."
    speak(speech_text)

    return {
        "speech": speech_text,
        "state_updates": {
            "active_timer": f"{duration} minutes"
        }
    }
