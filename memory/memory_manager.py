
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


class MemoryManager:

    def __init__(self):

        self.root = Path(
            __file__
        ).resolve().parent.parent

        self.data_dir = self.root / "data"

        self.data_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.db_path = (
            self.data_dir / "memory.db"
        )

        self.initialize()

    def initialize(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_message TEXT NOT NULL,
                    assistant_message TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)

            connection.commit()

        print("[MEMORY] Persistent database initialized.")

    def save_exchange(
        self,
        user_message,
        assistant_message
    ):

        if not user_message.strip():
            return False

        if not assistant_message.strip():
            return False

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.execute(
                """
                INSERT INTO conversations (
                    user_message,
                    assistant_message,
                    timestamp
                )
                VALUES (?, ?, ?)
                """,
                (
                    user_message,
                    assistant_message,
                    timestamp
                )
            )

            connection.commit()

        print("[MEMORY] Exchange saved permanently.")

        return True

    def load_recent(self, limit=5):

        limit = max(1, min(int(limit), 100))

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            rows = connection.execute(
                """
                SELECT
                    user_message,
                    assistant_message
                FROM conversations
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            ).fetchall()

        history = []

        for user_message, assistant_message in reversed(rows):

            history.extend([
                {
                    "role": "user",
                    "content": user_message
                },
                {
                    "role": "assistant",
                    "content": assistant_message
                }
            ])

        print(
            f"[MEMORY] Restored "
            f"{len(history) // 2} exchanges."
        )

        return history

    def get_statistics(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            row = connection.execute("""
                SELECT
                    COUNT(*),
                    MIN(timestamp),
                    MAX(timestamp)
                FROM conversations
            """).fetchone()

        return {
            "total_exchanges": row[0],
            "first_conversation": row[1],
            "latest_conversation": row[2],
            "database_size_bytes": (
                self.db_path.stat().st_size
            )
        }

    def clear_memory(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.execute(
                "PRAGMA secure_delete = ON"
            )

            connection.execute(
                "DELETE FROM conversations"
            )

            connection.commit()

            connection.execute("VACUUM")

        print("[MEMORY] Stored conversations cleared.")

        return True
