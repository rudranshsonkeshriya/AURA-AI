
import ollama
import time

from core.sentence_buffer import SentenceBuffer
from core.streaming_tts import StreamingTTS


client = ollama.Client(
    host="http://localhost:11434",
    timeout=120
)

buffer = SentenceBuffer()

tts = StreamingTTS()
tts.start()

print("=" * 55)
print("AURA - Streaming Voice Test")
print("=" * 55)

start_time = time.perf_counter()

first_sentence_time = None
sentence_count = 0

try:

    stream = client.chat(
        model="gemma3:4b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are AURA, an intelligent "
                    "voice assistant. Give natural "
                    "and concise answers in English."
                )
            },
            {
                "role": "user",
                "content": (
                    "Explain artificial intelligence "
                    "in four short sentences."
                )
            }
        ],
        stream=True,
        keep_alive="5m",
        options={
            "temperature": 0.2,
            "num_predict": 120,
            "num_ctx": 4096
        }
    )

    for chunk in stream:

        token = chunk.message.content or ""

        if not token:
            continue

        sentences = buffer.add(token)

        for sentence in sentences:

            sentence_count += 1

            elapsed = (
                time.perf_counter() - start_time
            )

            if first_sentence_time is None:
                first_sentence_time = elapsed

            print(
                f"\n[LLM SENTENCE {sentence_count}] "
                f"{elapsed:.3f}s"
            )

            print(sentence)

            tts.add_sentence(sentence)

    for sentence in buffer.flush():

        sentence_count += 1

        if first_sentence_time is None:
            first_sentence_time = (
                time.perf_counter() - start_time
            )

        tts.add_sentence(sentence)

    llm_time = time.perf_counter() - start_time

    print("\n[LLM] Generation completed.")

    print(f"[LLM TIME] {llm_time:.3f}s")

    print("[SYSTEM] Waiting for audio playback...")

    tts.wait_until_done()

    total_time = time.perf_counter() - start_time

    print("\n" + "=" * 55)

    if first_sentence_time is not None:

        print(
            f"[FIRST SENTENCE TIME] "
            f"{first_sentence_time:.3f}s"
        )

    print(f"[TOTAL SENTENCES] {sentence_count}")

    print(f"[TOTAL PIPELINE TIME] {total_time:.3f}s")

    print("=" * 55)

finally:

    tts.shutdown()
