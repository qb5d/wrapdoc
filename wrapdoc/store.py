"""Small sqlite history of wrap runs."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    width INTEGER NOT NULL,
    paragraphs INTEGER NOT NULL,
    code_blocks INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
)
"""


def connect(db_path):
    path = Path(db_path)
    parent = path.parent
    if str(parent) and str(parent) != '.':
        parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn


def record_run(conn, source, width, stats):
    conn.execute(
        'INSERT INTO runs (source, width, paragraphs, code_blocks) VALUES (?, ?, ?, ?)',
        (source, width, stats['paragraphs'], stats['code_blocks']),
    )
    conn.commit()


def recent_runs(conn, limit=5):
    rows = conn.execute(
        'SELECT source, width, paragraphs, code_blocks, created_at FROM runs ORDER BY id DESC LIMIT ?',
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]
