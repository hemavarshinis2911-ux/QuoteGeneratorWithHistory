from datetime import datetime, timezone
import os
import sqlite3
from flask import Flask, jsonify, render_template, request
import requests

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "quotes_history.db")
QUOTES_API_URL = "https://dummyjson.com/quotes/random"
API_TIMEOUT_SECONDS = 5


def get_db_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL UNIQUE,
                author TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def fetch_recent_history(conn, limit=10):
    rows = conn.execute(
        "SELECT id, text, author, fetched_at FROM history ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [
        {
            "id": row["id"],
            "text": row["text"],
            "author": row["author"],
            "fetched_at": row["fetched_at"],
        }
        for row in rows
    ]


def fetch_external_quote():
    api_url = os.environ.get("QUOTES_API_URL", QUOTES_API_URL)
    resp = requests.get(api_url, timeout=API_TIMEOUT_SECONDS)
    resp.raise_for_status()
    payload = resp.json()

    if not isinstance(payload, dict):
        raise ValueError("Unexpected response format from quotes API.")

    quote_text = payload.get("quote")
    author = payload.get("author")

    if not isinstance(quote_text, str) or not quote_text.strip():
        raise ValueError("Missing quote text in API response.")
    if not isinstance(author, str) or not author.strip():
        author = "Unknown"

    return quote_text.strip(), author.strip()


@app.route("/")
def index():
    with get_db_connection() as conn:
        history = fetch_recent_history(conn, limit=10)
    return render_template("index.html", history=history)


@app.route("/api/history", methods=["GET"])
def get_history():
    with get_db_connection() as conn:
        history = fetch_recent_history(conn, limit=10)
    return jsonify({"history": history}), 200


@app.route("/api/quote/new", methods=["POST"])
def generate_new_quote():
    try:
        quote_text, author = fetch_external_quote()
    except (requests.RequestException, ValueError, TypeError) as exc:
        with get_db_connection() as conn:
            history = fetch_recent_history(conn, limit=10)
        return (
            jsonify(
                {
                    "error": f"Could not fetch a new quote right now ({exc}). Your saved history is still available.",
                    "history": history,
                }
            ),
            502,
        )

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    duplicate = False

    with get_db_connection() as conn:
        existing = conn.execute(
            "SELECT id, text, author, fetched_at FROM history WHERE text = ?",
            (quote_text,),
        ).fetchone()

        if existing:
            duplicate = True
            saved_quote = {
                "id": existing["id"],
                "text": existing["text"],
                "author": existing["author"],
                "fetched_at": existing["fetched_at"],
            }
        else:
            cursor = conn.execute(
                "INSERT INTO history (text, author, fetched_at) VALUES (?, ?, ?)",
                (quote_text, author, fetched_at),
            )
            conn.commit()
            saved_quote = {
                "id": cursor.lastrowid,
                "text": quote_text,
                "author": author,
                "fetched_at": fetched_at,
            }

        history = fetch_recent_history(conn, limit=10)

    return (
        jsonify(
            {
                "quote": saved_quote,
                "duplicate": duplicate,
                "message": (
                    "This quote is already in your history, so it was not saved again."
                    if duplicate
                    else "New quote fetched and saved to history."
                ),
                "history": history,
            }
        ),
        200,
    )


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
