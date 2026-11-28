
import time
import torch
import numpy as np
import sounddevice as sd
import soundfile as sf

from kokoro import KPipeline


SAMPLE_RATE = 24000

torch.set_num_threads(4)

print("=" * 60)
print("AURA - KOKORO NEURAL TTS BENCHMARK")
print("=" * 60)

print(f"[PYTORCH] {torch.__version__}")
print("[DEVICE] CPU")
print("[SYSTEM] Loading English pipeline...")

start = time.perf_counter()

english_pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

print(
    f"[ENGLISH LOAD TIME] "
    f"{time.perf_counter() - start:.3f}s"
)

print("\n[SYSTEM] Loading Hindi pipeline...")

start = time.perf_counter()

hindi_pipeline = KPipeline(
    lang_code="h",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

print(
    f"[HINDI LOAD TIME] "
    f"{time.perf_counter() - start:.3f}s"
)

tests = [
    {
        "name": "English Greeting",
        "text": "Hello, I am AURA. How can I assist you today?",
        "pipeline": english_pipeline,
        "voice": "am_michael"
    },
    {
        "name": "English Technical",
        "text": "Python is a popular programming language used in artificial intelligence and machine learning.",
        "pipeline": english_pipeline,
        "voice": "am_michael"
    },
    {
        "name": "Hindi Greeting",
        "text": "नमस्ते, मैं ऑरा हूँ। आज मैं आपकी कैसे मदद कर सकता हूँ?",
        "pipeline": hindi_pipeline,
        "voice": "hm_omega"
    },
    {
        "name": "Hindi Technical",
        "text": "पाइथन सीखना आसान है, जबकि जावा एक स्टैटिकली टाइप्ड प्रोग्रामिंग भाषा है।",
        "pipeline": hindi_pipeline,
        "voice": "hm_omega"
    },
    {
        "name": "Hinglish",
        "text": "Python का syntax simple होता है, जबकि Java एक statically typed language है।",
        "pipeline": hindi_pipeline,
        "voice": "hm_omega"
    }
]

results = []

for i, test in enumerate(tests, 1):

    print("\n" + "-" * 60)
    print(f"[TEST {i}] {test['name']}")
    print(f"[TEXT] {test['text']}")
    print(f"[VOICE] {test['voice']}")

    try:

        start = time.perf_counter()

        generator = test["pipeline"](
            test["text"],
            voice=test["voice"],
            speed=1.0
        )

        audio_chunks = []
        first_chunk_time = None

        for _, _, audio in generator:

            if audio is None:
                continue

            if first_chunk_time is None:

                first_chunk_time = (
                    time.perf_counter() - start
                )

            if isinstance(audio, torch.Tensor):

                audio = (
                    audio.detach().cpu().numpy()
                )

            audio_chunks.append(audio)

        if not audio_chunks:

            raise RuntimeError(
                "No audio was generated."
            )

        audio = np.concatenate(audio_chunks)

        synthesis_time = (
            time.perf_counter() - start
        )

        audio_duration = len(audio) / SAMPLE_RATE

        rtf = synthesis_time / audio_duration

        results.append(synthesis_time)

        print(
            f"[FIRST CHUNK] "
            f"{first_chunk_time:.3f}s"
        )

        print(
            f"[SYNTHESIS TIME] "
            f"{synthesis_time:.3f}s"
        )

        print(
            f"[AUDIO DURATION] "
            f"{audio_duration:.3f}s"
        )

        print(f"[REAL-TIME FACTOR] {rtf:.3f}")

        filename = f"kokoro_test_{i}.wav"

        sf.write(
            filename,
            audio,
            SAMPLE_RATE
        )

        print(f"[SAVED] {filename}")

        print("[PLAYBACK] Playing generated voice...")

        sd.play(audio, SAMPLE_RATE)
        sd.wait()

        print("[STATUS] SUCCESS")

    except Exception as error:

        print(f"[ERROR] {error}")
        print("[STATUS] FAILED")


print("\n" + "=" * 60)
print("BENCHMARK RESULTS")
print("=" * 60)

print(
    f"Successful synthesis tests: "
    f"{len(results)}/{len(tests)}"
)

if results:

    print(
        f"Average synthesis latency: "
        f"{sum(results) / len(results):.3f}s"
    )

    print(
        f"Minimum latency: "
        f"{min(results):.3f}s"
    )

    print(
        f"Maximum latency: "
        f"{max(results):.3f}s"
    )

print("[SYSTEM] Benchmark completed.")
