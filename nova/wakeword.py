import struct
import pyaudio
import pvporcupine
from config import PICOVOICE_KEY
from logger import log

def wait_for_wake_word():
    log("WAKE", "Listening for wake word...")

    porcupine = pvporcupine.create(
        access_key=PICOVOICE_KEY,
        keyword_paths=["wakewords/nova_de_linux.ppn"],
        model_path="models/porcupine/porcupine_params_de.pv"
    )

    pa = pyaudio.PyAudio()
    stream = pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length
    )

    try:
        while True:
            pcm = stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
            if porcupine.process(pcm) >= 0:
                log("WAKE", "Wake word detected!")
                return
    finally:
        stream.close()
        pa.terminate()
        porcupine.delete()
