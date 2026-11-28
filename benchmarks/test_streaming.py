
import ollama
import time

client = ollama.Client(
    host="http://localhost:11434",
    timeout=120
)

print("=" * 50)
print("AURA - LLM Streaming Test")
print("=" * 50)

start_time = time.perf_counter()
first_token_time = None
full_response = ""

stream = client.chat(
    model="gemma3:4b",
    messages=[
        {
            "role": "system",
            "content": (
                "You are AURA. Give concise, "
                "accurate and natural responses."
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

print("\nAURA: ", end="", flush=True)

for chunk in stream:

    token = chunk.message.content or ""

    if token:

        if first_token_time is None:
            first_token_time = (
                time.perf_counter() - start_time
            )

        print(token, end="", flush=True)

        full_response += token

total_time = time.perf_counter() - start_time

print("\n\n" + "=" * 50)

if first_token_time is not None:
    print(
        f"[TIME TO FIRST TOKEN] "
        f"{first_token_time:.3f}s"
    )

print(f"[TOTAL GENERATION TIME] {total_time:.3f}s")
print(f"[RESPONSE CHARACTERS] {len(full_response)}")
print("=" * 50)
