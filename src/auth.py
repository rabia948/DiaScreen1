"""User accounts and assessment history, stored in a local SQLite database."""
import hashlib
import json
import re
import secrets
import sqlite3
from datetime import datetime

import pandas as pd

from src import config


def _conn():
    config.DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(config.DB_PATH)


def init_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, full_name TEXT, salt TEXT, pw_hash TEXT, created TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS assessments(
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, ts TEXT, mode TEXT,
            probability REAL, level TEXT, inputs TEXT)""")


def _hash(password, salt):
    # PBKDF2 with a random salt - passwords are never stored in plain text
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()


def register(username, full_name, password):
    username = username.strip().lower()
    if not full_name.strip():
        return False, "Please enter your full name."
    if not re.fullmatch(r"[a-z0-9_.]{3,20}", username):
        return False, "Username must be 3–20 characters: letters, numbers, _ or ."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    salt = secrets.token_hex(16)
    try:
        with _conn() as c:
            c.execute("INSERT INTO users VALUES (?,?,?,?,?)",
                      (username, full_name.strip(), salt, _hash(password, salt),
                       datetime.now().isoformat(timespec="seconds")))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Account created — you can sign in now."


def login(username, password):
    username = username.strip().lower()
    with _conn() as c:
        row = c.execute("SELECT full_name, salt, pw_hash FROM users WHERE username=?", (username,)).fetchone()
    if row and secrets.compare_digest(_hash(password, row[1]), row[2]):
        return {"username": username, "full_name": row[0]}
    return None


def save_assessment(username, mode, probability, level, inputs):
    with _conn() as c:
        c.execute("INSERT INTO assessments(username, ts, mode, probability, level, inputs) VALUES (?,?,?,?,?,?)",
                  (username, datetime.now().isoformat(timespec="seconds"), mode, float(probability),
                   level, json.dumps(inputs)))


def get_history(username):
    with _conn() as c:
        df = pd.read_sql_query("SELECT id, ts, mode, probability, level, inputs FROM assessments "
                               "WHERE username=? ORDER BY id", c, params=(username,))
    if not df.empty:
        df["ts"] = pd.to_datetime(df["ts"])
    return df


def clear_history(username):
    with _conn() as c:
        c.execute("DELETE FROM assessments WHERE username=?", (username,))
