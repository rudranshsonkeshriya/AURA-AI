
import time
import threading
import ollama

from core.sentence_buffer import SentenceBuffer


class AURABrain:

    def __init__(self):

        self.model = "gemma3:4b"
        self.keep_alive = "30m"

        self.system_prompt = """
You are AURA, an intelligent conversational AI assistant.

IDENTITY:
- Your name is AURA.
- You are a local AI assistant.
- Help users with learning, programming, reasoning
  and everyday tasks.

LANGUAGE:
- Respond only in English, Hindi or Hinglish.
- Match the language of the latest user message.
- English questions receive English answers.
- Hindi questions receive natural Hindi answers.
- Hinglish questions receive natural Hinglish answers.
- If input is unclear, ask the user to repeat it.
- Do not translate answers into multiple languages.

EXAMPLES:
User: What is Python?
Assistant: Python is a high-level programming language.

User: Aaj tum kaise ho?
Assistant: Main bilkul theek hoon. Aap kaise hain?

User: Python aur Java mein kya difference hai?
Assistant: Python ka syntax simple hota hai, jabki Java
statically typed language hai.

RESPONSE RULES:
- Be accurate, concise and conversational.
- Prefer two or three short sentences.
- Avoid unnecessary markdown, emojis and URLs.
- Remember conversation context.
- Never invent information.
- Admit uncertainty when necessary.
- Ask for clarification when required.
- Never claim capabilities you do not have.
"""

        self.history = []

        self.client = ollama.Client(
            host="http://localhost:11434",
            timeout=120
        )

        self.options = {
            "temperature": 0.2,
            "num_predict": 100,
            "num_ctx": 4096,
            "top_p": 0.9,
            "repeat_penalty": 1.1
        }

        print("[BRAIN] AURA AI brain initialized.")
        print(f"[BRAIN] Model: {self.model}")
        print(f"[BRAIN] Keep alive: {self.keep_alive}")
        print("[BRAIN] Streaming generation enabled.")

        # Automatically preload the LLM
        self.warmup()

    def warmup(self):

        print("\n[BRAIN] Preloading language model...")

        start = time.perf_counter()

        try:

            self.client.generate(
                model=self.model,
                prompt="",
                keep_alive=self.keep_alive,
                options={
                    "num_ctx": 4096
                }
            )

            latency = time.perf_counter() - start

            print(f"[WARMUP TIME] {latency:.3f}s")
            print("[BRAIN] Model ready.")

            return True

        except Exception as error:

            print(f"[WARMUP ERROR] {error}")
            print("[BRAIN] Model will load on demand.")

            return False

    def _build_messages(self, user_input):

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ]

        messages.extend(self.history)

        messages.append({
            "role": "user",
            "content": user_input
        })

        return messages

    def _save_memory(self, user_input, answer):

        self.history.extend([
            {
                "role": "user",
                "content": user_input
            },
            {
                "role": "assistant",
                "content": answer
            }
        ])

        # Retain the last five conversation exchanges
        self.history = self.history[-10:]

        print(
            f"[MEMORY] "
            f"{len(self.history) // 2} exchanges"
        )

    def think(self, user_input):

        if not user_input.strip():
            return "I could not understand your question."

        messages = self._build_messages(user_input)

        print("[BRAIN] Thinking...")

        start = time.perf_counter()

        try:

            response = self.client.chat(
                model=self.model,
                messages=messages,
                keep_alive=self.keep_alive,
                options=self.options
            )

            answer = (
                response.message.content or ""
            ).strip()

            if not answer:
                return "I could not generate a response."

            latency = time.perf_counter() - start

            token_count = response.eval_count or 0
            duration = response.eval_duration or 0

            tokens_per_second = (
                token_count / (duration / 1e9)
                if duration > 0 else 0
            )

            print(f"[LLM LATENCY] {latency:.3f}s")
            print(f"[TOKENS] {token_count}")

            print(
                f"[GENERATION SPEED] "
                f"{tokens_per_second:.2f} tokens/s"
            )

            self._save_memory(user_input, answer)

            return answer

        except Exception as error:

            print(f"[BRAIN ERROR] {error}")

            return (
                "I am having trouble processing "
                "your request."
            )

    def think_stream(
        self,
        user_input,
        on_sentence,
        interrupt_event=None
    ):

        if interrupt_event is None:
            interrupt_event = threading.Event()

        if not user_input.strip():
            return ""

        if interrupt_event.is_set():
            return ""

        messages = self._build_messages(user_input)

        buffer = SentenceBuffer()

        full_response = []

        first_token_time = None
        first_sentence_time = None

        sentence_count = 0
        token_count = 0
        eval_duration = 0
        load_duration = 0
        prompt_eval_duration = 0

        stream = None
        completed = False

        start = time.perf_counter()

        print("\n[BRAIN] Streaming response...")

        try:

            stream = self.client.chat(
                model=self.model,
                messages=messages,
                stream=True,
                keep_alive=self.keep_alive,
                options=self.options
            )

            for chunk in stream:

                if interrupt_event.is_set():

                    print(
                        "\n[BRAIN] Generation cancelled."
                    )

                    break

                token = chunk.message.content or ""

                if token:

                    if first_token_time is None:

                        first_token_time = (
                            time.perf_counter() - start
                        )

                        print(
                            f"[FIRST TOKEN TIME] "
                            f"{first_token_time:.3f}s"
                        )

                    full_response.append(token)

                    sentences = buffer.add(token)

                    for sentence in sentences:

                        if interrupt_event.is_set():
                            break

                        sentence_count += 1

                        elapsed = (
                            time.perf_counter() - start
                        )

                        if first_sentence_time is None:
                            first_sentence_time = elapsed

                        print(
                            f"\n[LLM SENTENCE "
                            f"{sentence_count}] "
                            f"{elapsed:.3f}s"
                        )

                        print(sentence)

                        on_sentence(sentence)

                if chunk.done:

                    token_count = chunk.eval_count or 0
                    eval_duration = chunk.eval_duration or 0

                    load_duration = (
                        chunk.load_duration or 0
                    )

                    prompt_eval_duration = (
                        chunk.prompt_eval_duration or 0
                    )

                    completed = True

            # Deliver remaining buffered text
            if completed and not interrupt_event.is_set():

                for sentence in buffer.flush():

                    if interrupt_event.is_set():
                        break

                    sentence_count += 1

                    elapsed = time.perf_counter() - start

                    if first_sentence_time is None:
                        first_sentence_time = elapsed

                    print(
                        f"\n[LLM SENTENCE "
                        f"{sentence_count}] "
                        f"{elapsed:.3f}s"
                    )

                    print(sentence)

                    on_sentence(sentence)

            answer = "".join(full_response).strip()

            latency = time.perf_counter() - start

            # Performance metrics
            print("\n" + "-" * 50)

            print(f"[MODEL] {self.model}")
            print(f"[LLM TIME] {latency:.3f}s")

            if first_token_time is not None:

                print(
                    f"[FIRST TOKEN TIME] "
                    f"{first_token_time:.3f}s"
                )

            if first_sentence_time is not None:

                print(
                    f"[FIRST SENTENCE TIME] "
                    f"{first_sentence_time:.3f}s"
                )

            if completed:

                print(
                    f"[MODEL LOAD TIME] "
                    f"{load_duration / 1e9:.3f}s"
                )

                print(
                    f"[PROMPT PROCESSING TIME] "
                    f"{prompt_eval_duration / 1e9:.3f}s"
                )

            print(f"[TOTAL SENTENCES] {sentence_count}")

            if eval_duration > 0:

                tokens_per_second = (
                    token_count / (eval_duration / 1e9)
                )

                print(f"[TOKENS] {token_count}")

                print(
                    f"[GENERATION SPEED] "
                    f"{tokens_per_second:.2f} tokens/s"
                )

            # Never retain cancelled responses
            if interrupt_event.is_set():

                print("[BRAIN] Response interrupted.")
                print("[MEMORY] Cancelled response not saved.")

                return ""

            if not completed:

                print("[BRAIN] Incomplete response.")

                return ""

            if answer:
                self._save_memory(user_input, answer)

            print("[BRAIN] Generation completed.")
            print("-" * 50)

            return answer

        except Exception as error:

            print(f"[BRAIN ERROR] {error}")

            if not interrupt_event.is_set():

                on_sentence(
                    "I am having trouble processing "
                    "your request."
                )

            return ""

        finally:

            if stream is not None:

                close_stream = getattr(
                    stream,
                    "close",
                    None
                )

                if callable(close_stream):

                    try:
                        close_stream()

                    except Exception as error:

                        print(
                            f"[STREAM CLEANUP WARNING] "
                            f"{error}"
                        )

    def clear_memory(self):

        self.history.clear()

        print("[MEMORY] Conversation cleared.")
