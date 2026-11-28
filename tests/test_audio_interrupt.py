
import keyboard

from core.streaming_tts import StreamingTTS


tts = StreamingTTS()
tts.start()

hotkey = keyboard.add_hotkey(
    "space",
    tts.interrupt
)

print("=" * 55)
print("AURA - Audio Interruption Test")
print("=" * 55)

print("Press SPACE while AURA is speaking.")

try:

    sentences = [

        "Hello, I am AURA, your intelligent AI assistant.",

        "Artificial intelligence is transforming the way "
        "humans interact with modern technology.",

        "Machine learning allows computer systems to "
        "learn patterns from large amounts of data.",

        "This sentence should not play if you have "
        "already interrupted the assistant."

    ]

    for sentence in sentences:

        tts.add_sentence(sentence)

    tts.wait_until_done()

    if tts.interrupt_event.is_set():

        print("[SYSTEM] Response cancelled.")

    else:

        print("[SYSTEM] Response completed.")

finally:

    keyboard.remove_hotkey(hotkey)

    tts.shutdown()

    print("[SYSTEM] Test finished.")
