import sounddevice as sd
import soundfile as sf


def _play(filename):
    data, sr = sf.read(filename, dtype="float32")
    if data.ndim == 1:
        data = data.reshape(-1, 1)
    sd.play(data, sr)


def play_wake_sound():
    _play("sounds/wake_sound.wav")


def play_vad_end_sound():
    _play("sounds/vad_end_sound.wav")

#timer
def play_timer_end_sound():
    _play("sounds/timer_end_sound.wav")