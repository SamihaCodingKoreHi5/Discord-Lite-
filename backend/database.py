import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_NAME = "chat.db"


def get_connection() -> sqlite3.Connection:
    """
    Creates a new connection to the SQLite database and configures high-concurrency PRAGMAs.
    Enabling WAL (Write-Ahead Logging) mode allows concurrent reads and writes.
    """
    conn = sqlite3.connect(DB_NAME)
    # Enable WAL mode for production-grade concurrency
    conn.execute("PRAGMA journal_mode=WAL;")
    # Enforce foreign key constraints
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db():
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # Chat messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                channel TEXT NOT NULL DEFAULT 'general'
            )
        """)

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
                username TEXT PRIMARY KEY,
                online INTEGER DEFAULT 0,
                last_seen TEXT
            )
        """)

        # SQLite migration: Check if 'channel' column exists in 'messages', add if it doesn't
        try:
            cursor.execute("SELECT channel FROM messages LIMIT 1")
        except sqlite3.OperationalError:
            # Column does not exist, migrate table
            try:
                cursor.execute("ALTER TABLE messages ADD COLUMN channel TEXT NOT NULL DEFAULT 'general'")
            except Exception as e:
                print(f"Migration error (adding channel column): {e}")

        conn.commit()
    finally:
        conn.close()


# ----------------------------
# Message Functions
# ----------------------------

def save_message(username: str, message: str, channel: str = "general"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            """
            INSERT INTO messages(username, message, timestamp, channel)
            VALUES (?, ?, ?, ?)
            """,
            (username, message, timestamp, channel),
        )
        conn.commit()
    finally:
        conn.close()


def get_chat_history(channel: str = "general", limit: int = 100) -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT username, message, timestamp
            FROM messages
            WHERE channel = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (channel, limit),
        )

        rows = cursor.fetchall()
        history = []
        for username, message, timestamp in rows:
            history.append(
                {
                    "username": username,
                    "message": message,
                    "timestamp": timestamp,
                }
            )
        return history
    finally:
        conn.close()


# ----------------------------
# User Functions
# ----------------------------

def user_exists(username: str) -> bool:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT username FROM users WHERE username=?",
            (username,),
        )
        exists = cursor.fetchone() is not None
        return exists
    finally:
        conn.close()


def add_user(username: str):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Insert if not exists, then ensure online status is set to 1
        cursor.execute(
            """
            INSERT OR IGNORE INTO users(username, online)
            VALUES (?, 1)
            """,
            (username,),
        )
        cursor.execute(
            """
            UPDATE users
            SET online=1
            WHERE username=?
            """,
            (username,),
        )
        conn.commit()
    finally:
        conn.close()


def set_online(username: str):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE users
            SET online=1
            WHERE username=?
            """,
            (username,),
        )
        conn.commit()
    finally:
        conn.close()


def set_offline(username: str):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        last_seen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            """
            UPDATE users
            SET online=0,
                last_seen=?
            WHERE username=?
            """,
            (last_seen, username),
        )
        conn.commit()
    finally:
        conn.close()


def get_online_users() -> List[str]:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT username
            FROM users
            WHERE online=1
            ORDER BY username
            """
        )
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()


def get_all_users() -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT username, online, last_seen
            FROM users
            ORDER BY online DESC, username ASC
            """
        )
        rows = cursor.fetchall()
        users = []
        for username, online, last_seen in rows:
            users.append({
                "username": username,
                "online": bool(online),
                "last_seen": last_seen
            })
        return users
    finally:
        conn.close()


def get_last_seen(username: str) -> Optional[str]:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT last_seen
            FROM users
            WHERE username=?
            """,
            (username,),
        )
        row = cursor.fetchone()
        if row:
            return row[0]
        return None
    finally:
        conn.close()
