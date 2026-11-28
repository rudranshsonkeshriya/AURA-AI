
import ollama
import time


class AURABrain:

    def __init__(self):
        self.model = "qwen2.5:3b"

        self.system_prompt = """
        You are AURA, an intelligent personal AI assistant.

        Your responsibilities:
        - Provide accurate and helpful answers.
        - Keep spoken responses concise and natural.
        - Respond in English when the user speaks English.
        - Respond in Roman Hindi when the user speaks Hindi.
        - Respond in Hinglish when the user speaks Hinglish.
        - Remember the context of the conversation.
        - Avoid unnecessary markdown and special symbols.
        - Admit uncertainty instead of inventing information.

        Example Hinglish response:
        AI ek technology hai jo computers ko
        data se seekhne aur decisions lene mein help karti hai.
        """

        self.history = []

        self.client = ollama.Client(
            host="http://localhost:11434",
            timeout=120
        )

        print("[BRAIN] AURA AI brain initialized.")
        print(f"[BRAIN] Model: {self.model}")

    def think(self, user_input):

        if not user_input.strip():
            return "I could not understand your question."

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ] + self.history + [
            {
                "role": "user",
                "content": user_input
            }
        ]

        print("[BRAIN] Thinking...")

        start_time = time.perf_counter()

        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={
                    "temperature": 0.3,
                    "num_predict": 150,
                    "num_ctx": 4096
                }
            )

            answer = response.message.content or ""

            latency = time.perf_counter() - start_time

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

            # Retain the last 10 conversation exchanges
            self.history = self.history[-20:]

            token_count = response.eval_count or 0
            duration = response.eval_duration or 0

            tokens_per_second = (
                token_count / (duration / 1e9)
                if duration > 0 else 0
            )

            print("-" * 45)
            print(f"[LLM LATENCY] {latency:.2f}s")
            print(f"[TOKENS] {token_count}")
            print(f"[GENERATION SPEED] {tokens_per_second:.2f} tokens/s")
            print(f"[MEMORY] {len(self.history) // 2} exchanges")
            print("-" * 45)

            return answer

        except Exception as error:
            print(f"[BRAIN ERROR] {error}")
            return "I am having trouble processing your request."

    def clear_memory(self):
        self.history.clear()
        print("[MEMORY] Conversation cleared.")
