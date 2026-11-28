import asyncio
import edge_tts
import time
import tempfile
import os

VOICE = "en-IN-PrabhatNeural"

sentences = [
    "Hello, I am AURA.",
    "Artificial intelligence enables machines to learn.",
    "Python is a popular programming language.",
    "Machine learning is a branch of artificial intelligence.",
    "How can I assist you today?"
]


async def benchmark():
    results = []

    print("=" * 50)
    print("AURA - TTS LATENCY BENCHMARK")
    print("=" * 50)

    for i, text in enumerate(sentences, 1):

        print(f"\n[TEST {i}] {text}")

        path = None
        start = time.perf_counter()

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".mp3",
                delete=False
            ) as file:
                path = file.name

            communicate = edge_tts.Communicate(
                text=text,
                voice=VOICE
            )

            await asyncio.wait_for(
                communicate.save(path),
                timeout=15
            )

            latency = time.perf_counter() - start
            results.append(latency)

            print(f"[LATENCY] {latency:.3f}s")
            print("[STATUS] SUCCESS")

        except asyncio.TimeoutError:
            print("[STATUS] TIMEOUT - exceeded 15s")

        except Exception as error:
            print(f"[ERROR] {error}")

        finally:
            if path and os.path.exists(path):
                os.remove(path)

    print("\n" + "=" * 50)
    print("BENCHMARK RESULTS")
    print("=" * 50)

    print(f"Successful tests: {len(results)}/5")

    if results:
        print(f"Average latency: {sum(results)/len(results):.3f}s")
        print(f"Minimum latency: {min(results):.3f}s")
        print(f"Maximum latency: {max(results):.3f}s")


if __name__ == "__main__":
    asyncio.run(benchmark())