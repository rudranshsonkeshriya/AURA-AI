
import time
import keyboard

from core.speech_to_text import SpeechToText
from core.brain import AURABrain
from core.streaming_tts import StreamingTTS


def main():

    print("=" * 60)
    print("AURA AI - Intelligent Voice Assistant")
    print("Version: 0.4.0")
    print("GPU-Accelerated Streaming Voice Pipeline")
    print("=" * 60)

    stt = SpeechToText()
    brain = AURABrain()
    streaming_tts = StreamingTTS()

    print("\n[SYSTEM] All components initialized.")
    print("[SYSTEM] Press SPACE to interrupt responses.")
    print("[SYSTEM] Say 'exit' to close AURA.")

    streaming_tts.tts.speak(
        "Hello, I am AURA. "
        "All systems are operational. "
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

                streaming_tts.tts.speak(
                    "Goodbye. Have a wonderful day."
                )

                break

            if command == "clear memory":

                brain.clear_memory()

                streaming_tts.tts.speak(
                    "Conversation memory cleared."
                )

                continue

            # Preserve memory before starting a response.

            previous_history = brain.history.copy()

            response_start = time.perf_counter()

            streaming_tts.start()

            hotkey = None

            answer = ""

            try:

                hotkey = keyboard.add_hotkey(
                    "space",
                    streaming_tts.interrupt
                )

                print("\n[SYSTEM] Generating response...")
                print("[SYSTEM] Press SPACE to interrupt.")

                answer = brain.think_stream(

                    user_input=user_input,

                    on_sentence=streaming_tts.add_sentence,

                    interrupt_event=(
                        streaming_tts.interrupt_event
                    )

                )

                print(
                    "\n[SYSTEM] Waiting for audio playback..."
                )

                streaming_tts.wait_until_done()

            except KeyboardInterrupt:

                streaming_tts.interrupt()

                raise

            except Exception as error:

                print(f"[PIPELINE ERROR] {error}")

                streaming_tts.interrupt()

            finally:

                if hotkey is not None:

                    keyboard.remove_hotkey(hotkey)

                streaming_tts.shutdown()

                # Restore memory if generation or playback
                # was interrupted.

                if streaming_tts.interrupt_event.is_set():

                    brain.history = previous_history

                    print(
                        "[MEMORY] Interrupted exchange removed."
                    )

            total_time = (
                time.perf_counter() - response_start
            )

            print("\n" + "=" * 60)

            print("[PIPELINE METRICS]")

            if streaming_tts.first_audio_time is not None:

                print(
                    f"[FIRST AUDIO LATENCY] "
                    f"{streaming_tts.first_audio_time:.3f}s"
                )

            print(
                f"[TOTAL RESPONSE TIME] "
                f"{total_time:.3f}s"
            )

            print(
                f"[MEMORY EXCHANGES] "
                f"{len(brain.history) // 2}"
            )

            if streaming_tts.interrupt_event.is_set():

                print("[STATUS] Response interrupted.")

            elif answer:

                print("[STATUS] Response completed.")

                print(f"\nAURA: {answer}")

            else:

                print("[STATUS] No complete response.")

            print("=" * 60)

    except KeyboardInterrupt:

        print("\n[SYSTEM] Shutdown requested.")

    finally:

        if streaming_tts.running:

            streaming_tts.interrupt()
            streaming_tts.shutdown()

        print("[SYSTEM] AURA stopped successfully.")


if __name__ == "__main__":

    main()
