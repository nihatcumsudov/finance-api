import os
from typing import Any

import aiosqlite

from schemas import RecordCreate


def get_db_path() -> str:
    return os.getenv("DB_PATH", "finance.db")


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS records (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title    TEXT    NOT NULL,
    amount   REAL    NOT NULL,
    type     TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    date     TEXT    NOT NULL,
    category TEXT    NOT NULL
)
"""


async def init_db() -> None:
    """Create the table on startup if it does not exist."""
    async with aiosqlite.connect(get_db_path()) as db:
        await db.execute(CREATE_TABLE_SQL)
        await db.commit()


def _row_to_dict(row: aiosqlite.Row) -> dict[str, Any]:
    return dict(row)


async def insert_record(data: RecordCreate) -> dict[str, Any]:
    async with aiosqlite.connect(get_db_path()) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "INSERT INTO records (title, amount, type, date, category) "
            "VALUES (?, ?, ?, ?, ?)",
            (data.title, data.amount, data.type, data.date.isoformat(), data.category),
        )
        await db.commit()
        new_id = cursor.lastrowid
        cursor = await db.execute("SELECT * FROM records WHERE id = ?", (new_id,))
        row = await cursor.fetchone()
        return _row_to_dict(row)


async def get_all_records() -> list[dict[str, Any]]:
    async with aiosqlite.connect(get_db_path()) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM records ORDER BY id")
        rows = await cursor.fetchall()
        return [_row_to_dict(r) for r in rows]


async def get_record(record_id: int) -> dict[str, Any] | None:
    async with aiosqlite.connect(get_db_path()) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM records WHERE id = ?", (record_id,))
        row = await cursor.fetchone()
        return _row_to_dict(row) if row else None


async def delete_record(record_id: int) -> bool:
    """Return True if a row was deleted, False if the id did not exist."""
    async with aiosqlite.connect(get_db_path()) as db:
        cursor = await db.execute("DELETE FROM records WHERE id = ?", (record_id,))
        await db.commit()
        return cursor.rowcount > 0
