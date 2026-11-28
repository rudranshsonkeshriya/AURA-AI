
import time
import ollama

MODEL = "gemma3:4b"

client = ollama.Client(
    host="http://localhost:11434",
    timeout=120
)

print("=" * 55)
print("AURA - LLM WARMUP BENCHMARK")
print("=" * 55)

# Phase 1: Preload the model
print("\n[SYSTEM] Preloading Gemma 3 4B...")

start = time.perf_counter()

client.generate(
    model=MODEL,
    prompt="",
    keep_alive="30m",
    options={
        "num_ctx": 4096
    }
)

warmup_time = time.perf_counter() - start

print(f"[WARMUP TIME] {warmup_time:.3f}s")
print("[SYSTEM] Model loaded successfully.")

# Phase 2: Benchmark warm model
questions = [
    "What is artificial intelligence?",
    "What is Python?",
    "What is machine learning?"
]

results = []

for i, question in enumerate(questions, 1):

    print(f"\n[TEST {i}] {question}")

    start = time.perf_counter()
    first_token = None
    answer = ""

    stream = client.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer in two short sentences."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        stream=True,
        keep_alive="30m",
        options={
            "temperature": 0.2,
            "num_predict": 80,
            "num_ctx": 4096
        }
    )

    for chunk in stream:

        token = chunk.message.content or ""

        if token:

            if first_token is None:
                first_token = (
                    time.perf_counter() - start
                )

            answer += token

            print(token, end="", flush=True)

    total_time = time.perf_counter() - start

    print()

    if first_token is not None:

        results.append(first_token)

        print(
            f"[FIRST TOKEN] {first_token:.3f}s"
        )

    print(f"[TOTAL TIME] {total_time:.3f}s")

print("\n" + "=" * 55)
print("BENCHMARK RESULTS")
print("=" * 55)

print(f"Model: {MODEL}")
print(f"Warmup time: {warmup_time:.3f}s")

if results:

    print(
        f"Average first token latency: "
        f"{sum(results) / len(results):.3f}s"
    )

    print(f"Minimum latency: {min(results):.3f}s")
    print(f"Maximum latency: {max(results):.3f}s")

print("[SYSTEM] Benchmark completed.")
