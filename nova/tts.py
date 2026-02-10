import time
import io
import queue
import threading
from threading import Thread

import sounddevice as sd
import soundfile as sf
import numpy as np

from elevenlabs.client import ElevenLabs
from config import ELEVENLABS_API_KEY, TTS_SAMPLE_RATE

eleven = ElevenLabs(api_key=ELEVENLABS_API_KEY)

from logger import log


tts_text_queue = queue.Queue()
tts_audio_queue = queue.Queue()
playback_stop = threading.Event()

playback_done = threading.Event()


def resample_audio(data, orig_sr, target_sr):
    if orig_sr == target_sr:
        return data
    n = data.shape[0]
    duration = n / orig_sr
    new_n = int(round(duration * target_sr))
    old_idx = np.linspace(0, n - 1, num=n)
    new_idx = np.linspace(0, n - 1, num=new_n)
    if data.ndim == 1:
        return np.interp(new_idx, old_idx, data).astype(np.float32)
    return np.stack(
        [np.interp(new_idx, old_idx, data[:, ch]) for ch in range(data.shape[1])],
        axis=1
    ).astype(np.float32)

def tts_synth_worker():
    log("TTS", "ElevenLabs TTS thread started")

    while True:
        item = tts_text_queue.get()
        if item is None:
            break
        
        text, done_event = item  # Event mit dabei

        try:
            audio_generate_start = time.perf_counter()
            audio_gen = eleven.text_to_speech.convert(
                text=text,
                voice_id="hpp4J3VqNfWAUOO0d1Us",
                model_id="eleven_turbo_v2_5",
                output_format="pcm_24000"
            )

            audio_bytes = b"".join(audio_gen)

            # PCM16 -> Float32
            data = np.frombuffer(audio_bytes, dtype=np.int16)
            data = data.astype(np.float32) / 32768.0
            data = data.reshape(-1, 1)
            samplerate = 24000

            tts_audio_queue.put((data, samplerate, done_event))  # Event weitergeben
            log("TTS", f"Added audio to queue, for text: {text!r}")

        except Exception as e:
            log("TTS", f"Error: {e}")
            done_event.set()  # nicht hängen bleiben



def playback_worker():
    log("PLAYBACK", "Audio output stream initialized")
    stream = sd.OutputStream(
        samplerate=TTS_SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    stream.start()

    while not playback_stop.is_set():
        try:
            data, _, done_event = tts_audio_queue.get(timeout=0.1)
        except queue.Empty:
            continue

        frames = data.shape[0]
        duration = frames / TTS_SAMPLE_RATE
        log("PLAYBACK", f"Playing {duration:.2f}s audio")   

        stream.write(data[:, 0])  # 1D für mono
        done_event.set()  # Signal: TTS fertig abgespielt

    stream.stop()
    stream.close()



def speak(text):
    """Synchrones Sprechen, wartet bis Audio fertig ist."""
    done_event = threading.Event()
    tts_text_queue.put((text, done_event))  # Event mitgeben
    # warten bis TTS fertig generiert und abgespielt ist
    done_event.wait()



def start_tts_system():
    Thread(target=tts_synth_worker, daemon=True).start()
    Thread(target=playback_worker, daemon=True).start()

def speak_async(text):
    log("TTS", f"Queueing: {text}")
    done_event = threading.Event()
    tts_text_queue.put((text, done_event))



def shutdown_tts_system():
    playback_stop.set()
    tts_text_queue.put(None)
    time.sleep(0.5)
