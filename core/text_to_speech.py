
import os
import asyncio
import tempfile
import time
import re

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import edge_tts
import pygame


class TextToSpeech:

    def __init__(self):

        self.english_voice = "en-IN-PrabhatNeural"
        self.hindi_voice = "hi-IN-MadhurNeural"

        self.rate = "+0%"
        self.pitch = "+0Hz"
        self.volume = "+0%"

        self.synthesis_timeout = 6.0
        self.max_attempts = 2
        self.retry_delay = 0.3

        pygame.mixer.init()

        print("[TTS] Edge Neural TTS initialized.")
        print("[TTS] Consistent neural voice mode.")
        print("[TTS] Synthesis cancellation enabled.")
        print("[TTS] Robotic fallback disabled.")

    def select_voice(self, text):

        if re.search(r"[\u0900-\u097F]", text):
            return self.hindi_voice

        hindi_words = {
            "hai", "hain", "hoon", "aap",
            "tum", "mujhe", "aapko", "kaise",
            "kya", "karna", "karni", "hota",
            "hoti", "mein", "aur", "nahi",
            "liye", "seekhna", "kyunki",
            "jabki", "bilkul", "theek",
            "dhanyavaad", "bahut", "samajh",
            "chahiye", "kar", "sakta", "sakti"
        }

        words = set(
            re.findall(r"\b\w+\b", text.lower())
        )

        if len(words.intersection(hindi_words)) >= 2:
            return self.hindi_voice

        return self.english_voice

    def clean_text(self, text):

        text = re.sub(r"https?://\S+", "", text)
        text = re.sub(r"[*#`_]", "", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    async def generate_audio(
        self,
        text,
        voice,
        path,
        interrupt_event=None
    ):

        last_error = None

        for attempt in range(1, self.max_attempts + 1):

            if (
                interrupt_event is not None
                and interrupt_event.is_set()
            ):
                raise asyncio.CancelledError()

            task = None

            try:

                print(
                    f"[TTS] Attempt "
                    f"{attempt}/{self.max_attempts}"
                )

                if os.path.exists(path):
                    os.remove(path)

                communicate = edge_tts.Communicate(
                    text=text,
                    voice=voice,
                    rate=self.rate,
                    pitch=self.pitch,
                    volume=self.volume
                )

                task = asyncio.create_task(
                    communicate.save(path)
                )

                start = time.monotonic()

                while not task.done():

                    if (
                        interrupt_event is not None
                        and interrupt_event.is_set()
                    ):
                        raise asyncio.CancelledError()

                    if (
                        time.monotonic() - start
                        >= self.synthesis_timeout
                    ):
                        raise TimeoutError(
                            "Neural synthesis timed out."
                        )

                    await asyncio.sleep(0.05)

                await task

                if not os.path.exists(path):
                    raise RuntimeError("Audio file missing.")

                if os.path.getsize(path) == 0:
                    raise RuntimeError("Audio file is empty.")

                print("[TTS] Synthesis successful.")

                return

            except asyncio.CancelledError:

                print("[TTS] Synthesis cancelled.")
                raise

            except Exception as error:

                last_error = error

                print(
                    f"[TTS ERROR] "
                    f"{type(error).__name__}: {error}"
                )

            finally:

                if task is not None and not task.done():

                    task.cancel()

                    await asyncio.gather(
                        task,
                        return_exceptions=True
                    )

            if attempt < self.max_attempts:

                print("[TTS] Retrying neural voice...")

                await asyncio.sleep(self.retry_delay)

        raise RuntimeError(
            f"Neural synthesis failed: {last_error}"
        )

    def offline_speak(self, text):

        print("[TTS] Neural audio unavailable.")
        print(f"[TEXT ONLY] {text}")

    def speak(self, text):

        text = self.clean_text(text)

        if not text:
            return

        print(f"\nAURA: {text}")

        voice = self.select_voice(text)

        print(f"[TTS VOICE] {voice}")

        audio_path = None

        try:

            start = time.perf_counter()

            with tempfile.NamedTemporaryFile(
                suffix=".mp3",
                delete=False
            ) as audio_file:

                audio_path = audio_file.name

            asyncio.run(
                self.generate_audio(
                    text,
                    voice,
                    audio_path
                )
            )

            print(
                f"[TTS LATENCY] "
                f"{time.perf_counter() - start:.3f}s"
            )

            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play()

            clock = pygame.time.Clock()

            while pygame.mixer.music.get_busy():
                clock.tick(60)

        except Exception as error:

            print(f"[TTS ERROR] {error}")
            self.offline_speak(text)

        finally:

            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()

            except pygame.error:
                pass

            if audio_path and os.path.exists(audio_path):

                try:
                    os.remove(audio_path)

                except OSError as error:
                    print(f"[CLEANUP WARNING] {error}")

    def stop(self):

        try:
            pygame.mixer.music.stop()
            print("[TTS] Playback stopped.")

        except pygame.error as error:
            print(f"[TTS STOP ERROR] {error}")
