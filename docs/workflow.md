# OpenClaw Messaging System Workflow

## 🔄 Daily Workflow

### 1. Sync latest data from Mac Mini
```bash
rsync -av --delete openclaw@192.168.254.161:/Users/openclaw/openclaw-data/ ~/local-openclaw/

### 2. Open DBeaver
Connect to:
/Users/elijah/local-openclaw/messages.db

### 3. Run analysis
Open:
sql/01_exploration.sql
Run:
Cmd + Option + X (Run all)
