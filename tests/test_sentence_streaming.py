
import ollama
import time

from core.sentence_buffer import SentenceBuffer


client = ollama.Client(
    host="http://localhost:11434",
    timeout=120
)

buffer = SentenceBuffer()

start_time = time.perf_counter()

sentence_count = 0

print("=" * 55)
print("AURA - Sentence Streaming Test")
print("=" * 55)

stream = client.chat(
    model="gemma3:4b",
    messages=[
        {
            "role": "system",
            "content": (
                "You are AURA. Give natural, "
                "accurate and concise responses."
            )
        },
        {
            "role": "user",
            "content": (
                "Explain artificial intelligence "
                "in four sentences."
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

        elapsed = time.perf_counter() - start_time

        print(
            f"\n[SENTENCE {sentence_count}] "
            f"[{elapsed:.3f}s]"
        )

        print(sentence, flush=True)

for sentence in buffer.flush():

    sentence_count += 1

    elapsed = time.perf_counter() - start_time

    print(
        f"\n[SENTENCE {sentence_count}] "
        f"[{elapsed:.3f}s]"
    )

    print(sentence, flush=True)

total_time = time.perf_counter() - start_time

print("\n" + "=" * 55)

print(f"[TOTAL SENTENCES] {sentence_count}")

print(f"[TOTAL TIME] {total_time:.3f}s")

print("=" * 55)
