## Current Features

- iMessage listener (Mac Mini)
- AI suggestion generation
- Manual + custom reply selection
- Training data capture (pipeline built, not yet populated)
- SQLite analytics pipeline
- DBeaver integration

## Architecture

Mac Mini (ingestion)
→ SQLite DB
→ rsync
→ MacBook (analysis via DBeaver)

## Status

Training data collection initialized.
Model improvement next phase.

# OpenClaw Social Copilot

A personal AI-assisted messaging system designed to reduce overwhelm, suggest replies, and help maintain consistent communication — without automating conversations.

---

## Purpose

- Reduce cognitive load from messaging
- Suggest replies instead of auto-sending
- Remind me to respond when I forget
- Keep communication natural and consistent

---

## System Overview

- Mac mini → runs OpenClaw + iMessage relay
- MacBook → extracts tone/style from past messages
- PC → manages config and development
- Synology NAS (melia) → central storage and project repo

---

## Project Structure

openclaw-social-copilot/
- README.md
- runbooks/
- config/
- scripts/
- exports/
- logs/
- backups/

---

## End-to-End Setup

### 1. NAS Setup

- Create shared volume: melia
- Enable SMB in Synology DSM
- Connect from Mac using Finder (Cmd + K) with:
  smb://192.168.254.93/melia
- Once mounted, it will appear at:
  /Volumes/melia

---

### 2. Initialize Project

On the mounted volume:

- cd /Volumes/melia
- mkdir openclaw-social-copilot
- cd openclaw-social-copilot
- git init

---

### 3. Tone Extraction (MacBook)

Goal:
- Export ~200–500 of your own messages
- Remove sensitive data
- Build a tone profile

Create:
config/tone_profile.md

Example tone profile:

- casual, direct, short
- light humor
- does not over-explain
- does not over-apologize
- matches the other person’s tone
- uses simple, natural phrasing

---

### 4. Mac mini Setup

- Wipe/reset the Mac mini
- Create a dedicated user (e.g., openclaw)
- Sign into Apple ID
- Open Messages app
- Confirm iMessage is working and syncing

---

### 5. Install Dependencies

- Install Homebrew
- Install:
  brew install git node jq

---

### 6. iMessage Integration

Preferred:
- Use BlueBubbles (recommended for newer setups)

Fallback (legacy method):
- brew install steipete/tap/imsg
- imsg rpc --help

---

### 7. macOS Permissions (Critical)

In System Settings → Privacy & Security, grant:

- Full Disk Access
- Automation (allow control of Messages)
- Accessibility (if prompted)

---

### 8. Install OpenClaw

- npm install -g openclaw

---

### 9. Configure OpenClaw

Create config file:
~/.openclaw/config.json

Basic configuration:

{
  "channels": {
    "imessage": {
      "enabled": true,
      "dmPolicy": "pairing",
      "groupPolicy": "disabled"
    }
  },
  "socialCopilot": {
    "mode": "suggest_only",
    "requireApproval": true,
    "autoSend": false,
    "dailyDigest": true,
    "unansweredReminderMinutes": 120
  }
}

---

### 10. Start OpenClaw

- openclaw gateway

---

### 11. Pairing

- openclaw pairing list imessage
- openclaw pairing approve imessage <CODE>

---

## How It Works

1. Message is received on iMessage (Mac mini)
2. OpenClaw detects the message
3. AI generates 2–3 suggested replies
4. You review/edit
5. You send manually

No automatic sending.

---

## Reminder System

- Detects unanswered messages
- Sends reminders after a delay
- Can provide a daily summary of pending conversations

---

## Contact Memory (Optional)

Create:
config/contact_memory.json

Example:

{
  "contacts": {
    "John": {
      "tone": "short, casual",
      "notes": ["keep replies simple", "does not expect fast responses"],
      "last_context": "talking about gym"
    }
  }
}

---

## Safety Rules

- No automatic message sending by default
- Always require approval for replies
- Keep responses natural and human
- Do not escalate emotional tone
- Protect personal data

---

## Testing Checklist

- NAS mounted successfully
- README created
- Git initialized
- Mac mini reset and configured
- iMessage working on Mac mini
- OpenClaw installed
- Permissions granted
- Gateway runs without error
- Pairing works
- Suggestions are generated
- No messages are sent automatically

---

## Backup

- Copy config to NAS:
  cp ~/.openclaw/config.json /Volumes/melia/backups/

---

## Future Improvements

- Store contact memory in PostgreSQL on NAS
- Run local LLM for privacy
- Build dashboard for interaction tracking
- Add voice-to-text + suggestion pipeline

---

## Final State

System is working when:

- Messages are read from iMessage
- Suggestions are generated
- You approve replies before sending
- Reminders function properly
- No messages are sent automatically

---

## Note

This system is designed to reduce overwhelm.

It does not replace you.
