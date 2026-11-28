
from core.text_to_speech import TextToSpeech
from core.speech_to_text import SpeechToText
from core.brain import AURABrain
import time


def main():

    print("=" * 55)
    print("AURA AI - Intelligent Voice Assistant")
    print("Version: 0.3.0")
    print("=" * 55)

    tts = TextToSpeech()
    stt = SpeechToText()
    brain = AURABrain()

    tts.speak(
        "Hello, I am AURA. All systems are operational. "
        "How can I assist you today?"
    )

    try:

        while True:

            user_input = stt.listen()

            if not user_input:
                print("[SYSTEM] No speech detected.")
                continue

            command = user_input.lower().strip(" .!?")

            if command in [
                "exit",
                "quit",
                "goodbye",
                "stop aura",
                "shutdown"
            ]:
                tts.speak("Goodbye. Have a wonderful day.")
                break

            if command == "clear memory":
                brain.clear_memory()
                tts.speak("Conversation memory cleared.")
                continue

            start_time = time.perf_counter()

            answer = brain.think(user_input)

            response_time = time.perf_counter() - start_time

            print(f"[RESPONSE GENERATION TIME] {response_time:.2f}s")

            tts.speak(answer)

    except KeyboardInterrupt:

        print("\n[SYSTEM] Shutdown requested.")
        tts.speak("Shutting down. Goodbye.")

    finally:

        print("[SYSTEM] AURA stopped successfully.")


if __name__ == "__main__":
    main()



