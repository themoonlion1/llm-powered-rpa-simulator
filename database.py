import sqlite3
from datetime import datetime
from config import DB_FILE


def _connect():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL')
    return conn


def init_db():
    with _connect() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            action TEXT NOT NULL,
            status TEXT NOT NULL,
            details TEXT DEFAULT ''
        )''')
        conn.commit()


def log_action(action, status='success', details=''):
    with _connect() as conn:
        conn.execute(
            'INSERT INTO logs(timestamp, action, status, details) VALUES (?, ?, ?, ?)',
            (datetime.now().isoformat(timespec='seconds'), action, status, details),
        )
        conn.commit()


def get_logs(limit=50):
    with _connect() as conn:
        return conn.execute(
            'SELECT * FROM logs ORDER BY id DESC LIMIT ?', (limit,)
        ).fetchall()
