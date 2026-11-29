"""SQLite persistence for generated article summaries."""
from pathlib import Path
import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "summaries.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
            title TEXT NOT NULL, article TEXT NOT NULL, summary TEXT NOT NULL,
            model TEXT NOT NULL, original_words INTEGER NOT NULL,
            summary_words INTEGER NOT NULL, duration_seconds REAL NOT NULL)""")


def save_summary(title, article, summary, model, original_words, summary_words, duration_seconds):
    init_db()
    with _connect() as con:
        cur = con.execute("INSERT INTO summaries VALUES (NULL,?,?,?,?,?,?,?,?)",
            (datetime.now().astimezone().isoformat(timespec="seconds"), title, article,
             summary, model, original_words, summary_words, duration_seconds))
        return cur.lastrowid


def get_summaries(search="", model="All models", limit=None):
    init_db()
    query = "SELECT * FROM summaries WHERE (title LIKE ? OR article LIKE ? OR summary LIKE ?)"
    term = f"%{search}%"
    params = [term, term, term]
    if model != "All models":
        query += " AND model LIKE ?"
        params.append(f"%{model}%")
    query += " ORDER BY created_at DESC"
    if limit:
        query += " LIMIT ?"
        params.append(limit)
    with _connect() as con:
        return pd.read_sql_query(query, con, params=params)


def delete_summary(record_id: int):
    with _connect() as con:
        con.execute("DELETE FROM summaries WHERE id=?", (record_id,))


def clear_history():
    with _connect() as con:
        con.execute("DELETE FROM summaries")
