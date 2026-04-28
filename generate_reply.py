import random
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
tone_path = os.path.join(BASE_DIR, "config", "tone_profile.md")

# Load tone profile
with open(tone_path, "r") as f:
    tone_profile = f.read()

def generate_reply(message):
    # basic simulation until we plug in a model
    casual_responses = [
        "yeah bro I got you",
        "bet I’ll let you know",
        "I’m kinda busy rn but I’ll hit you later",
        "all good, what time?",
        "word, I’m down"
    ]

    warm_responses = [
        "yeah that sounds good man",
        "I got you, just let me know",
        "I’m around, what’s up?",
        "I can help with that for sure"
    ]

    honest_responses = [
        "I’ve been kinda overwhelmed but I got you",
        "my bad I’ve been off my phone",
        "I’ll get back to you later today",
        "I’m a little busy right now but I’ll respond soon"
    ]

    return {
        "casual": random.choice(casual_responses),
        "warm": random.choice(warm_responses),
        "honest": random.choice(honest_responses)
    }

if __name__ == "__main__":
    if len(sys.argv) > 1:
      msg = sys.argv[1]
    else:
      msg = input("Incoming message: ")

    replies = generate_reply(msg)

    print(replies)
