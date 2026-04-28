#!/bin/bash
MESSAGE="$1"

cd /Volumes/melia/openclaw-social-copilot
python3 generate_reply.py "$MESSAGE"
