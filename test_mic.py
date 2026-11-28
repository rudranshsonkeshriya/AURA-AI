
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write

sample_rate = 16000
duration = 25

print("Available audio devices:")
print(sd.query_devices())

print("\nDefault microphone:")
print(sd.query_devices(kind="input"))

print("\nRecording started. Speak naturally...")

audio = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=1,
    dtype="float32"
)

sd.wait()

print("\nRecording completed.")

peak = np.max(np.abs(audio))
rms = np.sqrt(np.mean(audio ** 2))

print(f"Peak volume: {peak:.4f}")
print(f"RMS volume: {rms:.4f}")

write(
    "mic_test.wav",
    sample_rate,
    (np.clip(audio, -1, 1) * 32767).astype(np.int16)
)

print("Recording saved as mic_test.wav")
