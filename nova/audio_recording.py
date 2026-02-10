import pyaudio
import webrtcvad
import soundfile as sf
import numpy as np
from logger import log

from config import RECORD_SAMPLE_RATE, SILENCE_TIMEOUT_SECONDS, AUDIO_FILE


def record_with_vad(filename=AUDIO_FILE, timeout_seconds=SILENCE_TIMEOUT_SECONDS):
    log("VAD", "Recording started")

    vad = webrtcvad.Vad(2)
    pa = pyaudio.PyAudio()

    frame_duration = 30
    frame_size = int(RECORD_SAMPLE_RATE * frame_duration / 1000)

    stream = pa.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=RECORD_SAMPLE_RATE,
        input=True,
        frames_per_buffer=frame_size
    )

    frames = []
    silence_counter = 0
    max_silence_frames = int(timeout_seconds * 1000 / frame_duration)

    try:
        while True:
            pcm = stream.read(frame_size, exception_on_overflow=False)
            frames.append(pcm)

            if vad.is_speech(pcm, RECORD_SAMPLE_RATE):
                log("VAD", "Speech")
                silence_counter = 0
            else:
                log("VAD", f"Silence {silence_counter}/{max_silence_frames}")
                silence_counter += 1

            if silence_counter > max_silence_frames:
                log("VAD", "Recording finished")
                break
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()

    with sf.SoundFile(
        filename, mode="w",
        samplerate=RECORD_SAMPLE_RATE,
        channels=1,
        subtype="PCM_16"
    ) as f:
        for frame in frames:
            f.write(np.frombuffer(frame, dtype=np.int16))
