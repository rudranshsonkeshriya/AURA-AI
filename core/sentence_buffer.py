
import re


class SentenceBuffer:

    def __init__(self):

        self.buffer = ""

        self.pattern = re.compile(
            r"[.!?।]+(?:\s+|$)"
        )

    def add(self, token):

        self.buffer += token

        sentences = []

        while True:

            match = self.pattern.search(self.buffer)

            if not match:
                break

            end = match.end()

            # Wait for more text when punctuation
            # is at the current stream boundary.
            if end == len(self.buffer) and not self.buffer[-1].isspace():
                break

            sentence = self.buffer[:end].strip()

            self.buffer = self.buffer[end:]

            if sentence:
                sentences.append(sentence)

        return sentences

    def flush(self):

        remaining = self.buffer.strip()

        self.buffer = ""

        if remaining:
            return [remaining]

        return []

    def clear(self):

        self.buffer = ""
