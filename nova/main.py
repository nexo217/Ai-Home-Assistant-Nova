import time

from command_executor import execute_commands
from command_parser import extract_commands
from wakeword import wait_for_wake_word
from audio_recording import record_with_vad
from stt import speech_to_text
from gpt import stream_gpt_with_async_tts
from session import Session
from tts import speak, start_tts_system, shutdown_tts_system, speak_async
from sounds import play_wake_sound, play_vad_end_sound
from logger import log

def main():
    log("SYSTEM", "Nova started")

    session = Session(max_history=7)

    start_tts_system()

    while True:
        try:
            if session.expecting_user_response:
                session.expecting_user_response = False
                play_wake_sound()
                record_with_vad()
                play_vad_end_sound()
            else:
                wait_for_wake_word()
                play_wake_sound()
                time.sleep(0.2)

                record_with_vad()
                play_vad_end_sound()
            

            user_text = speech_to_text()
            if not user_text:
                #speak_async("Das habe ich nicht verstanden.")
                continue

            session.add_user_message(user_text)
            
            #handle_intent(user_text, session)
            assistant_response = stream_gpt_with_async_tts(user_text, session)

            # Prüfen, ob GPT signalisiert, dass es auf eine Antwort wartet
            if "[self.expecting_user_response = True]" in assistant_response:
                session.expecting_user_response = True


            # 🔍 Commands extrahieren
            commands = extract_commands(assistant_response)

            # ⚙️ Commands ausführen (erst jetzt!)
            if commands:
                execute_commands(commands, session)

        except KeyboardInterrupt:
            shutdown_tts_system()
            break


if __name__ == "__main__":
    main()
