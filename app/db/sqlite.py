from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

import aiosqlite


class ChatRepository:
    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

    async def init_schema(self) -> None:
        self._ensure_parent_directory()
        async with self._connect() as db:
            await db.executescript(
                """
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS chats (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_messages_chat_id_id
                    ON messages(chat_id, id);
                """
            )
            await db.commit()

    async def create_chat(self) -> str:
        chat_id = str(uuid4())
        async with self._connect() as db:
            await db.execute("INSERT INTO chats (id) VALUES (?)", (chat_id,))
            await db.commit()
        return chat_id

    async def chat_exists(self, chat_id: str) -> bool:
        async with self._connect() as db:
            cursor = await db.execute("SELECT 1 FROM chats WHERE id = ?", (chat_id,))
            row = await cursor.fetchone()
        return row is not None

    async def list_messages(self, chat_id: str) -> list[dict[str, str]]:
        async with self._connect() as db:
            cursor = await db.execute(
                """
                SELECT role, content
                FROM messages
                WHERE chat_id = ?
                ORDER BY id ASC
                """,
                (chat_id,),
            )
            rows = await cursor.fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in rows]

    async def append_exchange(
        self,
        *,
        chat_id: str,
        user_content: str,
        assistant_content: str,
    ) -> None:
        async with self._connect() as db:
            await db.execute("BEGIN")
            await db.execute(
                "INSERT INTO messages (chat_id, role, content) VALUES (?, 'user', ?)",
                (chat_id, user_content),
            )
            await db.execute(
                "INSERT INTO messages (chat_id, role, content) VALUES (?, 'assistant', ?)",
                (chat_id, assistant_content),
            )
            await db.commit()

    @asynccontextmanager
    async def _connect(self) -> AsyncIterator[aiosqlite.Connection]:
        async with aiosqlite.connect(self.database_path) as connection:
            connection.row_factory = aiosqlite.Row
            await connection.execute("PRAGMA foreign_keys = ON")
            yield connection

    def _ensure_parent_directory(self) -> None:
        parent = Path(self.database_path).expanduser().resolve().parent
        parent.mkdir(parents=True, exist_ok=True)
