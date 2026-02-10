# Nova — Voice Home Assistant

A German-first, voice-controlled AI assistant for smart-home style workflows.

## About

Nova is a real-time Python voice pipeline: wake-word → record → STT → streaming LLM → TTS, with JSON command extraction and skill execution. Entry point:

```bash
python nova/main.py
```

## How it works (core components)

1. Wake-word detection (`wakeword.py`)
2. Voice activity recording (`audio_recording.py`)
3. Speech-to-text (`stt.py`)
4. Streaming LLM responses (`gpt.py`)
5. Low-latency TTS (`tts.py`)
6. JSON command parsing & execution (`command_parser.py`, `command_executor.py`)

## Key features

* Wake-word flow with audio feedback
* Streaming TTS for faster perceived responses
* Short session memory + assistant state
* LLM → JSON command extraction mapped to skills (lights, timer, weather, web_search)

## Project structure

```text
.
├── nova/
│   ├── main.py                # Main loop and orchestration
│   ├── wakeword.py            # Porcupine wake-word listener
│   ├── audio_recording.py     # VAD-based microphone recording
│   ├── stt.py                 # OpenAI speech-to-text
│   ├── gpt.py                 # Streaming LLM response
│   ├── tts.py                 # ElevenLabs synthesis and playback workers
│   ├── command_parser.py      # JSON command extraction
│   ├── command_executor.py    # Intent dispatch to skill handlers
│   ├── session.py             # Conversation/session state
│   └── skills/                # lights, weather, timer, web search
├── models/                    # Porcupine model files
├── wakewords/                 # Custom wake-word model
└── sounds/                    # Wake/timer/vad feedback sounds
```
## Quick start (essentials)

Requirements: Linux with mic/speaker, Python 3.10+, API keys (PICOVOICE, OPENAI, ELEVENLABS).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# or: pip install openai elevenlabs pvporcupine pyaudio webrtcvad sounddevice soundfile numpy python-dotenv
```

Create `.env`:

```env
PICOVOICE_ACCESS_KEY=...
OPENAI_API_KEY=...
ELEVENLABS_API_KEY=...
```

Run:

```bash
python nova/main.py
```

## Limitations

* Some skills (weather, ...) are placeholders and need real API integration.
* File paths/models assume the current repo layout.
* Optimized for German prompting/UX.

## Why it’s on my profile

Practical playground for voice UX, low-latency AI loops, real-time audio and LLM tool calling — built to experiment and extend.
