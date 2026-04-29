import ast
import json
import os
import sqlite3
import subprocess
import time

DB_PATH = "/Users/openclaw/Library/Messages/chat.db"
TRAINING_DB = "/Users/openclaw/openclaw-data/messages.db"
GENERATOR = "/Volumes/melia/openclaw-social-copilot/generate_reply.py"
MY_PHONE = "+16197768771"
STATE_FILE = "/Volumes/melia/openclaw-social-copilot/config/pending_reply.json"

POLL_SECONDS = 3


def init_training_db():
    os.makedirs(os.path.dirname(TRAINING_DB), exist_ok=True)

    conn = sqlite3.connect(TRAINING_DB, timeout=10)
    cursor = conn.cursor()

    cursor.execute("PRAGMA journal_mode=WAL;")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS training_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            incoming_text TEXT,
            option_1 TEXT,
            option_2 TEXT,
            option_3 TEXT,
            response_text TEXT,
            label TEXT,
            option_chosen TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def send_imessage(to, text):
    subprocess.run([
        "imsg",
        "send",
        "--to",
        to,
        "--text",
        text
    ])


def load_state():
    if not os.path.exists(STATE_FILE):
        return None
    with open(STATE_FILE, "r") as f:
        return json.load(f)


def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def clear_state():
    if os.path.exists(STATE_FILE):
        os.remove(STATE_FILE)


def generate_suggestions(text):
    result = subprocess.run(
        ["python3", GENERATOR, text],
        capture_output=True,
        text=True
    )

    raw = result.stdout.strip()

    try:
        parsed = ast.literal_eval(raw)
        return {
            "1": parsed.get("casual", ""),
            "2": parsed.get("warm", ""),
            "3": parsed.get("honest", "")
        }
    except Exception:
        return {
            "1": raw,
            "2": "",
            "3": ""
        }


def log_selection(option, label, sender, incoming_text, sent_text="", suggestions=None):
    suggestions = suggestions or {}

    conn = sqlite3.connect(TRAINING_DB, timeout=10)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO training_data (
            sender,
            incoming_text,
            option_1,
            option_2,
            option_3,
            response_text,
            label,
            option_chosen
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        sender,
        incoming_text,
        suggestions.get("1", ""),
        suggestions.get("2", ""),
        suggestions.get("3", ""),
        sent_text,
        label,
        option
    ))

    conn.commit()
    conn.close()

    print(f"[TRAINING SAVED] sender={sender} option={option} label={label}")


init_training_db()

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("SELECT COALESCE(MAX(ROWID), 0) FROM message")
last_seen = cursor.fetchone()[0]
conn.close()

print("Listening... Reply with 1/2/3, 0, or send: your custom reply.")

while True:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            message.ROWID,
            message.text,
            handle.id,
            message.is_from_me
        FROM message
        LEFT JOIN handle ON message.handle_id = handle.ROWID
        WHERE message.text IS NOT NULL
          AND message.ROWID > ?
        ORDER BY message.ROWID ASC
    """, (last_seen,))

    rows = cursor.fetchall()
    conn.close()

    messages_by_sender = {}
    max_rowid = last_seen

    for rowid, text, sender, is_from_me in rows:
        max_rowid = max(max_rowid, rowid)

        if sender not in messages_by_sender:
            messages_by_sender[sender] = []

        messages_by_sender[sender].append(text)

    for sender, texts in messages_by_sender.items():
        combined_text = "\n".join(texts)
        clean_text = combined_text.strip()

        if is_from_me == 1:
            state = load_state()

            if clean_text in ["1", "2", "3"]:
                if not state:
                    send_imessage(MY_PHONE, "No pending reply found.")
                    continue

                reply = state["suggestions"].get(clean_text)
                target = state["sender"]

                if reply:
                    send_imessage(target, reply)
                    send_imessage(MY_PHONE, f"✅ Sent option {clean_text} to {target}:\n\n{reply}")
                    print(f"✅ Sent option {clean_text} to {target}: {reply}")

                    log_selection(
                        clean_text,
                        "SELECTED",
                        target,
                        state["text"],
                        reply,
                        state.get("suggestions", {})
                    )

                clear_state()
                continue

            if clean_text == "0":
                if state:
                    log_selection(
                        "0",
                        "BAD_SUGGESTIONS",
                        state["sender"],
                        state["text"],
                        "",
                        state.get("suggestions", {})
                    )
                    send_imessage(MY_PHONE, "❌ Marked suggestions as bad. No reply sent.")
                    clear_state()
                else:
                    send_imessage(MY_PHONE, "No pending reply found.")
                continue

            if clean_text.lower().startswith("send:"):
                if not state:
                    send_imessage(MY_PHONE, "No pending reply found.")
                    continue

                custom_reply = clean_text[5:].strip()
                target = state["sender"]

                if not custom_reply:
                    send_imessage(MY_PHONE, "Custom reply was empty. Use: send: your message here")
                    continue

                send_imessage(target, custom_reply)
                send_imessage(MY_PHONE, f"✅ Sent custom reply to {target}:\n\n{custom_reply}")

                print(f"✅ Sent custom reply to {target}: {custom_reply}")

                log_selection(
                    "custom",
                    "CUSTOM_REPLY",
                    target,
                    state["text"],
                    custom_reply,
                    state.get("suggestions", {})
                )

                clear_state()
                continue

            continue

        print("\n📩 Incoming message batch")
        print(f"From: {sender}")
        print(f"Text:\n{combined_text}")

        suggestions = generate_suggestions(combined_text)

        notify_text = f"""New message from {sender}:

{combined_text}

Reply with:
1) {suggestions['1']}
2) {suggestions['2']}
3) {suggestions['3']}

Commands:
1, 2, 3 = send AI option
0 = bad suggestions / skip
send: your reply here = send custom reply
"""

        send_imessage(MY_PHONE, notify_text)

        save_state({
            "sender": sender,
            "text": combined_text,
            "suggestions": suggestions
        })

        print("\n🤖 Suggestions sent to phone")
        print("--------------------------------")

    last_seen = max_rowid
    time.sleep(POLL_SECONDS)
