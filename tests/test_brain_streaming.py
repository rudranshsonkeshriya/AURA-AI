
import time
import keyboard
import threading

from core.brain import AURABrain


brain = AURABrain()

interrupt_event = threading.Event()


def interrupt():

    if interrupt_event.is_set():
        return

    interrupt_event.set()

    print("\n[INTERRUPT] Cancellation requested.")


def receive_sentence(sentence):

    print(f"[RECEIVED SENTENCE] {sentence}")


hotkey = keyboard.add_hotkey(
    "space",
    interrupt
)

print("=" * 55)
print("AURA - Brain Streaming Test")
print("=" * 55)

print("Press SPACE during generation to cancel.")

try:

    start_time = time.perf_counter()

    answer = brain.think_stream(
        user_input=(
            "Explain artificial intelligence, "
            "machine learning and deep learning "
            "in four sentences."
        ),
        on_sentence=receive_sentence,
        interrupt_event=interrupt_event
    )

    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 55)

    if interrupt_event.is_set():

        print("[SYSTEM] Generation cancelled.")

    else:

        print("[FINAL RESPONSE]")
        print(answer)

    print(f"[TOTAL TIME] {elapsed:.3f}s")

    print(
        f"[MEMORY EXCHANGES] "
        f"{len(brain.history) // 2}"
    )

    print("=" * 55)

finally:

    keyboard.remove_hotkey(hotkey)

    print("[SYSTEM] Test finished.")
