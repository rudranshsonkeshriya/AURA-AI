
import sqlite3
import re

from pathlib import Path
from contextlib import closing


class KnowledgeBase:

    def __init__(self):

        self.root = Path(
            __file__
        ).resolve().parent.parent

        self.workspace = (
            self.root / "workspace"
        ).resolve()

        self.data_dir = self.root / "data"

        self.data_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.db_path = (
            self.data_dir / "knowledge.db"
        )

        self.allowed_extensions = {
            ".txt",
            ".md"
        }

        self.chunk_size = 800
        self.overlap = 100
        self.max_file_size = 100_000

        self.initialize()

    def initialize(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS
                documents USING fts5(
                    filename UNINDEXED,
                    chunk_id UNINDEXED,
                    content
                )
            """)

            connection.commit()

        print("[RAG] Knowledge base initialized.")

    def chunk_text(self, text):

        text = " ".join(text.split())

        chunks = []

        start = 0

        while start < len(text):

            end = start + self.chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= len(text):
                break

            start = end - self.overlap

        return chunks

    def index_documents(self):

        indexed_files = 0
        indexed_chunks = 0

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.execute(
                "DELETE FROM documents"
            )

            for path in sorted(
                self.workspace.iterdir()
            ):

                if path.is_symlink():
                    continue

                if not path.is_file():
                    continue

                if not path.resolve().is_relative_to(
                    self.workspace
                ):
                    continue

                if (
                    path.suffix.lower()
                    not in self.allowed_extensions
                ):
                    continue

                try:

                    with path.open("rb") as file:

                        data = file.read(
                            self.max_file_size + 1
                        )

                    if len(data) > self.max_file_size:
                        continue

                    text = data.decode("utf-8-sig")

                    chunks = self.chunk_text(text)

                    for index, chunk in enumerate(
                        chunks
                    ):

                        connection.execute(
                            """
                            INSERT INTO documents
                            (filename, chunk_id, content)
                            VALUES (?, ?, ?)
                            """,
                            (path.name, index, chunk)
                        )

                        indexed_chunks += 1

                    indexed_files += 1

                except Exception as error:

                    print(
                        f"[RAG] Skipped {path.name}: "
                        f"{error}"
                    )

            connection.commit()

        return {
            "success": True,
            "indexed_files": indexed_files,
            "indexed_chunks": indexed_chunks
        }

    def search(self, query, top_k=3):

        words = re.findall(
            r"\w+",
            query.lower()
        )

        stopwords = {
            "what", "is", "the", "a", "an",
            "of", "in", "my", "me", "tell",
            "about", "please", "according",
            "to", "documents", "document",
            "from", "and", "are", "how"
        }

        words = [
            word for word in words
            if word not in stopwords
        ]

        words = list(dict.fromkeys(words))[:20]

        if not words:

            return {
                "success": True,
                "query": query,
                "results": []
            }

        search_query = " OR ".join(
            f'"{word}"'
            for word in words
        )

        top_k = max(1, min(int(top_k), 3))

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            rows = connection.execute(
                """
                SELECT
                    filename,
                    chunk_id,
                    content,
                    bm25(documents) AS score
                FROM documents
                WHERE documents MATCH ?
                ORDER BY score
                LIMIT ?
                """,
                (search_query, top_k)
            ).fetchall()

        results = []

        for row in rows:

            results.append({
                "filename": row[0],
                "chunk_id": row[1],
                "content": row[2],
                "score": round(row[3], 6)
            })

        return {
            "success": True,
            "query": query,
            "total_results": len(results),
            "results": results
        }
