import re
from openai import OpenAI
from tts import speak
from logger import log

client = OpenAI()


def find_paragraph_break(buf: str) -> int:
    for sep in ("\n\n", "\r\n\r\n"):
        idx = buf.find(sep)
        if idx != -1:
            return idx + len(sep)
    return -1

def clean_text_for_tts(text: str) -> str:
    """
    Bereinigt Text für TTS:
    - Entfernt http(s):// URLs
    - Entfernt typische Tracking-Parameter (utm_*)
    - Entfernt überflüssige Klammern am Satzende
    - Reduziert mehrfaches Leerzeichen
    """
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\butm_[a-zA-Z0-9_]+=[^)\s]+", "", text)
    text = re.sub(r"\(\(", "", text)
    text = re.sub(r"\)\)", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def stream_gpt_with_async_tts(user_text: str, session):
    log("GPT", f"User input: {user_text!r}")
    log("GPT", "Opening streaming connection...")

    messages = session.build_prompt_messages()

    buffer = ""
    assistant_response = ""
    in_command_block = False

    with client.responses.stream(
        model="gpt-4.1",
        input=messages,
        temperature=0.7,
        tools=[{
            "type": "web_search",
            "user_location": {
                "type": "approximate",
                "country": "DE",
                "city": "Hennigsdorf",
                "region": "Brandenburg",
            },
        }],
        tool_choice="auto",
    ) as stream:

        for event in stream:
            if event.type == "response.output_text.delta":
                delta = event.delta
                if not delta:
                    continue

                # Gesamte Antwort sammeln
                assistant_response += delta

                # Nur Nicht-Command-Text ins Speech-Buffer
                for char in delta:
                    if char == "[":
                        in_command_block = True
                        continue
                    if char == "]":
                        in_command_block = False
                        continue
                    if not in_command_block:
                        buffer += char

                # Absatz-Grenze prüfen
                p_break = find_paragraph_break(buffer)
                if p_break != -1:
                    paragraph = buffer[:p_break].strip()
                    buffer = buffer[p_break:].lstrip()

                    paragraph_clean = clean_text_for_tts(paragraph)
                    if paragraph_clean and len(paragraph_clean) >= 2:
                        log("GPT", f"→ flush paragraph (cleaned): {paragraph_clean!r}")
                        speak(paragraph_clean)
                    continue  # Absatz behandelt, Satzlogik überspringen

                # Satzgrenze im bereinigten Buffer
                last_p = max(
                    buffer.rfind(". "),
                    buffer.rfind("? "),
                    buffer.rfind("! ")
                )

                if last_p != -1:
                    sentence = buffer[: last_p + 1].strip()
                    buffer = buffer[last_p + 1 :].lstrip()

                    sentence_clean = clean_text_for_tts(sentence)
                    if sentence_clean and len(sentence_clean) >= 2:
                        log("GPT", f"→ flush sentence (cleaned): {sentence_clean!r}")
                        speak(sentence_clean)

    # Restlicher Puffer
    tail = buffer.strip()
    tail_clean = clean_text_for_tts(tail)
    if tail_clean and len(tail_clean) >= 2:
        log("GPT", f"→ flush tail (cleaned): {tail_clean!r}")
        speak(tail_clean)
        assistant_response += tail

    session.add_assistant_message(assistant_response)
    log("GPT", "Streaming finished")

    return assistant_response
