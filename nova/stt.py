from openai import OpenAI
from config import OPENAI_API_KEY, AUDIO_FILE
from logger import log

client = OpenAI(api_key=OPENAI_API_KEY)


def speech_to_text(filename=AUDIO_FILE):
    log("STT", "Transcribing audio...")
    with open(filename, "rb") as f:
        transcript = client.audio.transcriptions.create(
            file=f,
            model="gpt-4o-mini-transcribe-2025-12-15",
            language="de"
        )
    log("STT", f"Result: {transcript.text}")
    return transcript.text.strip().lower()
