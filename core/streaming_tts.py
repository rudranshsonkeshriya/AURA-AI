
import os
import asyncio
import queue
import threading
import tempfile
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from core.text_to_speech import TextToSpeech


class StreamingTTS:

    def __init__(self):

        self.tts = TextToSpeech()

        self.sentence_queue = queue.Queue()
        self.audio_queue = queue.Queue()

        self.running = False
        self.interrupt_event = threading.Event()

        self.synthesis_worker = None
        self.playback_worker = None

        self.start_time = None
        self.first_audio_time = None
        self.response_voice = None

        self.successful_sentences = 0
        self.failed_sentences = 0

        print("[STREAMING TTS] Dual-worker engine initialized.")
        print("[STREAMING TTS] Voice locking enabled.")
        print("[STREAMING TTS] Interruption enabled.")
        print("[STREAMING TTS] Text-only fallback enabled.")

    def start(self):

        if self.running:
            return

        self.running = True
        self.interrupt_event.clear()

        self.response_voice = None
        self.successful_sentences = 0
        self.failed_sentences = 0

        self.start_time = time.perf_counter()
        self.first_audio_time = None

        self.synthesis_worker = threading.Thread(
            target=self._synthesis_loop,
            daemon=True
        )

        self.playback_worker = threading.Thread(
            target=self._playback_loop,
            daemon=True
        )

        self.synthesis_worker.start()
        self.playback_worker.start()

        print("[STREAMING TTS] Synthesis worker started.")
        print("[STREAMING TTS] Playback worker started.")

    def _delete_audio(self, audio_path):

        if audio_path and os.path.exists(audio_path):

            try:
                os.remove(audio_path)

            except OSError as error:
                print(f"[CLEANUP WARNING] {error}")

    def _synthesis_loop(self):

        while True:

            sentence = self.sentence_queue.get()
            audio_path = None

            try:

                if sentence is None:
                    break

                if self.interrupt_event.is_set():
                    continue

                sentence = self.tts.clean_text(sentence)

                if not sentence:
                    continue

                # Lock one voice for the entire response.

                if self.response_voice is None:

                    self.response_voice = (
                        self.tts.select_voice(sentence)
                    )

                    print(
                        f"[LOCKED VOICE] "
                        f"{self.response_voice}"
                    )

                voice = self.response_voice

                print(f"\n[SYNTHESIS] {sentence}")
                print(f"[VOICE] {voice}")

                with tempfile.NamedTemporaryFile(
                    suffix=".mp3",
                    delete=False
                ) as audio_file:

                    audio_path = audio_file.name

                start = time.perf_counter()

                asyncio.run(
                    self.tts.generate_audio(
                        sentence,
                        voice,
                        audio_path,
                        interrupt_event=self.interrupt_event
                    )
                )

                latency = time.perf_counter() - start

                print(
                    f"[SYNTHESIS TIME] "
                    f"{latency:.3f}s"
                )

                if self.interrupt_event.is_set():
                    continue

                self.audio_queue.put(
                    (audio_path, sentence)
                )

                self.successful_sentences += 1

                audio_path = None

            except asyncio.CancelledError:

                print("[SYNTHESIS] Cancelled.")

            except Exception as error:

                print(f"[SYNTHESIS ERROR] {error}")

                if not self.interrupt_event.is_set():

                    self.failed_sentences += 1

                    self.audio_queue.put(
                        (None, sentence)
                    )

            finally:

                self._delete_audio(audio_path)
                self.sentence_queue.task_done()

    def _playback_loop(self):

        while True:

            item = self.audio_queue.get()

            audio_path = None
            sentence = ""

            try:

                if item is None:
                    break

                audio_path, sentence = item

                if self.interrupt_event.is_set():
                    continue

                if audio_path is None:

                    print("[TTS] Neural audio unavailable.")
                    print(f"[TEXT ONLY] {sentence}")

                    continue

                print(f"\n[PLAYBACK] {sentence}")

                pygame.mixer.music.load(audio_path)

                if self.interrupt_event.is_set():
                    continue

                pygame.mixer.music.play()

                if self.first_audio_time is None:

                    self.first_audio_time = (
                        time.perf_counter()
                        - self.start_time
                    )

                    print(
                        f"[FIRST AUDIO TIME] "
                        f"{self.first_audio_time:.3f}s"
                    )

                clock = pygame.time.Clock()

                while pygame.mixer.music.get_busy():

                    if self.interrupt_event.is_set():

                        pygame.mixer.music.stop()

                        print("[PLAYBACK] Interrupted.")

                        break

                    clock.tick(60)

            except Exception as error:

                print(f"[PLAYBACK ERROR] {error}")

                if not self.interrupt_event.is_set():
                    print(f"[TEXT ONLY] {sentence}")

            finally:

                try:

                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()

                except pygame.error as error:

                    print(f"[CLEANUP WARNING] {error}")

                finally:

                    self._delete_audio(audio_path)
                    self.audio_queue.task_done()

    def add_sentence(self, sentence):

        if not self.running:

            raise RuntimeError(
                "Streaming TTS is not running."
            )

        if self.interrupt_event.is_set():
            return

        if sentence.strip():

            self.sentence_queue.put(sentence)

            print(
                f"[SENTENCE QUEUE] "
                f"{self.sentence_queue.qsize()}"
            )

    def wait_until_done(self):

        self.sentence_queue.join()
        self.audio_queue.join()

    def interrupt(self):

        if self.interrupt_event.is_set():
            return

        self.interrupt_event.set()

        print("\n[INTERRUPT] Cancellation requested.")

    def shutdown(self):

        if not self.running:
            return

        self.sentence_queue.put(None)
        self.synthesis_worker.join()

        self.audio_queue.put(None)
        self.playback_worker.join()

        self.running = False

        print("\n" + "-" * 50)
        print("[TTS METRICS]")

        print(
            f"[SUCCESSFUL SYNTHESES] "
            f"{self.successful_sentences}"
        )

        print(
            f"[FAILED SYNTHESES] "
            f"{self.failed_sentences}"
        )

        if self.response_voice:

            print(
                f"[RESPONSE VOICE] "
                f"{self.response_voice}"
            )

        if self.first_audio_time is not None:

            print(
                f"[FIRST AUDIO LATENCY] "
                f"{self.first_audio_time:.3f}s"
            )

        print("-" * 50)
        print("[STREAMING TTS] Workers stopped.")
