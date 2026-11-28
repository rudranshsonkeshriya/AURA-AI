
import sounddevice as sd
import numpy as np
import ctranslate2
from faster_whisper import WhisperModel
from collections import deque
import time


class SpeechToText:

    def __init__(self):

        self.sample_rate = 16000
        self.model_size = "medium"
        self.language = None

        # Dynamic listening configuration
        self.block_duration = 0.1
        self.block_size = int(
            self.sample_rate * self.block_duration
        )

        self.silence_threshold = 0.025
        self.silence_duration = 4.0
        self.max_recording_duration = 60
        self.start_timeout = 30

        # GPU configuration
        if ctranslate2.get_cuda_device_count() > 0:
            self.device = "cuda"
            self.compute_type = "int8_float16"
        else:
            self.device = "cpu"
            self.compute_type = "int8"

        print(f"[SYSTEM] Device: {self.device.upper()}")
        print(f"[SYSTEM] Model: {self.model_size}")
        print("[SYSTEM] Loading Whisper model...")

        self.model = WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type
        )

        print("[SYSTEM] Whisper loaded successfully.")
        print("[SYSTEM] Dynamic listening enabled.")

    def listen(self):

        print("\n[AURA] Waiting for your voice...")

        frames = []
        pre_buffer = deque(maxlen=8)

        speech_started = False
        silence_time = 0.0
        recording_start = None
        wait_start = time.monotonic()

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            blocksize=self.block_size
        ) as stream:

            while True:

                data, overflowed = stream.read(
                    self.block_size
                )

                if overflowed:
                    print("[WARNING] Audio overflow.")

                chunk = data.flatten()

                volume = float(
                    np.sqrt(np.mean(chunk ** 2))
                )
                print(
                    f"\r[MIC LEVEL] {volume:.4f} "
                    f"| Threshold: {self.silence_threshold:.4f}",
                    end="",
                    flush=True
                )
                if not speech_started:

                    pre_buffer.append(chunk.copy())

                    if volume > self.silence_threshold:

                        speech_started = True
                        recording_start = time.monotonic()

                        frames.extend(pre_buffer)
                        pre_buffer.clear()

                        print("[AURA] Speech detected...")

                    elif (
                        time.monotonic() - wait_start
                        >= self.start_timeout
                    ):
                        return ""

                    continue

                frames.append(chunk.copy())

                if volume < self.silence_threshold:
                    silence_time += self.block_duration
                else:
                    silence_time = 0.0

                if silence_time >= self.silence_duration:

                    print("[AURA] Speech completed.")
                    break

                if (
                    time.monotonic() - recording_start
                    >= self.max_recording_duration
                ):
                    print("[SYSTEM] Recording limit reached.")
                    break

        if not frames:
            return ""

        audio = np.concatenate(frames)

        duration = len(audio) / self.sample_rate

        print(f"[RECORDING] {duration:.2f}s")
        print("[SYSTEM] Processing speech...")

        start_time = time.perf_counter()

        segments, info = self.model.transcribe(
            audio,
            language=self.language,
            task="transcribe",
            hotwords="AURA, GATE, GATE exam, preparation, Python, Java, C++, programming, artificial intelligence, machine learning, computer science, NVIDIA, CUDA, API, MCP",
            beam_size=5,
            temperature=0.0,
            condition_on_previous_text=False,
            repetition_penalty=1.2,
            no_repeat_ngram_size=3,
            vad_filter=True,
            vad_parameters={
                "min_silence_duration_ms": 2500,
                "speech_pad_ms": 800
            }
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        latency = time.perf_counter() - start_time

        print("-" * 50)
        print(f"[DEVICE] {self.device.upper()}")
        print(f"[LANGUAGE] {info.language}")
        print(
            f"[LANGUAGE CONFIDENCE] "
            f"{info.language_probability * 100:.2f}%"
        )
        print(f"[RECORDING DURATION] {duration:.2f}s")
        print(f"[LATENCY] {latency:.3f}s")
        print(f"[REAL-TIME FACTOR] {latency / duration:.3f}")
        print(f"[YOU] {text}")
        print("-" * 50)

        return text
