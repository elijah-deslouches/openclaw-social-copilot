import sqlite3
import subprocess
import time

DB_PATH = "/Users/openclaw/Library/Messages/chat.db"
GENERATOR = "/Volumes/melia/openclaw-social-copilot/generate_reply.py"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("SELECT COALESCE(MAX(ROWID), 0) FROM message")
last_seen = cursor.fetchone()[0]
conn.close()

print("Listening for incoming iMessages. Suggestion-only mode. No auto-send.")

while True:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            message.ROWID,
            message.text,
            handle.id
        FROM message
        LEFT JOIN handle ON message.handle_id = handle.ROWID
        WHERE message.text IS NOT NULL
          AND message.is_from_me = 0
          AND message.ROWID > ?
        ORDER BY message.ROWID ASC
    """, (last_seen,))

    rows = cursor.fetchall()
    conn.close()

    for rowid, text, sender in rows:
        last_seen = rowid

        print("\n📩 Incoming message")
        print(f"From: {sender}")
        print(f"Text: {text}")

        print("\n🤖 Suggestions:")
        subprocess.run(["python3", GENERATOR, text])

        print("--------------------------------")

    time.sleep(3)
