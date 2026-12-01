
import time
import keyboard

from core.speech_to_text import SpeechToText
from core.brain import AURABrain
from core.streaming_tts import StreamingTTS

from agents.voice_agent import VoiceAgent
from memory.memory_manager import MemoryManager


def main():

    print("=" * 60)
    print("AURA AI - Intelligent Voice Assistant")
    print("Version: 0.6.0")
    print("GPU-Accelerated Agentic Voice Platform")
    print("=" * 60)

    # Initialize components

    stt = SpeechToText()

    brain = AURABrain()

    streaming_tts = StreamingTTS()

    memory = MemoryManager()

    # Restore previous conversations

    brain.history = memory.load_recent(limit=5)

    agent = VoiceAgent(brain)

    print("\n[SYSTEM] All components initialized.")
    print("[SYSTEM] Agentic intelligence enabled.")
    print("[SYSTEM] MCP integration enabled.")
    print("[SYSTEM] RAG knowledge retrieval enabled.")
    print("[SYSTEM] Persistent memory enabled.")
    print("[SYSTEM] Press SPACE to interrupt.")
    print("[SYSTEM] Say 'exit' to close AURA.")
    print("[SYSTEM] Say 'clear memory' to delete conversations.")
    print("[SYSTEM] Say 'memory status' for statistics.")

    stats = memory.get_statistics()

    print(
        f"[MEMORY] Total stored exchanges: "
        f"{stats['total_exchanges']}"
    )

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

            # Shutdown command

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

            # Clear persistent and session memory

            if command in [
                "clear memory",
                "clear my memory",
                "delete conversation history"
            ]:

                try:

                    memory.clear_memory()

                    brain.clear_memory()

                    streaming_tts.tts.speak(
                        "Your stored conversation "
                        "memory has been cleared."
                    )

                except Exception as error:

                    print(f"[MEMORY ERROR] {error}")

                    streaming_tts.tts.speak(
                        "I could not clear "
                        "your stored memory."
                    )

                continue

            # Memory statistics

            if command in [
                "memory status",
                "memory statistics",
                "show memory status"
            ]:

                stats = memory.get_statistics()

                total = stats["total_exchanges"]

                print("[MEMORY STATISTICS]", stats)

                streaming_tts.tts.speak(
                    f"I have {total} conversation "
                    "exchanges stored in my "
                    "persistent memory."
                )

                continue

            # Backup current session memory

            previous_history = brain.history.copy()

            response_start = time.perf_counter()

            streaming_tts.start()

            hotkey = None

            answer = ""

            pipeline_completed = False

            try:

                hotkey = keyboard.add_hotkey(
                    "space",
                    streaming_tts.interrupt
                )

                print("\n[SYSTEM] Processing request...")
                print("[SYSTEM] Press SPACE to interrupt.")

                answer = agent.process(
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

                pipeline_completed = True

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

                if (
                    streaming_tts.interrupt_event.is_set()
                    or not pipeline_completed
                    or not answer
                ):

                    brain.history = previous_history

                    print(
                        "[MEMORY] Incomplete exchange discarded."
                    )

            # Save completed conversation only

            if (
                pipeline_completed
                and answer
                and not streaming_tts.interrupt_event.is_set()
            ):

                try:

                    memory.save_exchange(
                        user_message=user_input,
                        assistant_message=answer
                    )

                    brain.history = (
                        previous_history + [
                            {
                                "role": "user",
                                "content": user_input
                            },
                            {
                                "role": "assistant",
                                "content": answer
                            }
                        ]
                    )[-10:]

                except Exception as error:

                    print(f"[MEMORY ERROR] {error}")

            # Pipeline performance metrics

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
                f"[SESSION MEMORY EXCHANGES] "
                f"{len(brain.history) // 2}"
            )

            try:

                stats = memory.get_statistics()

                print(
                    f"[PERSISTENT MEMORY EXCHANGES] "
                    f"{stats['total_exchanges']}"
                )

            except Exception as error:

                print(f"[MEMORY ERROR] {error}")

            if streaming_tts.interrupt_event.is_set():

                print("[STATUS] Response interrupted.")

            elif answer and pipeline_completed:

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
