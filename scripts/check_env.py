"""
Environment Variables Checker

Quick script to verify all required environment variables are set.
"""

import os
from dotenv import load_dotenv

load_dotenv()

required_keys = {
    'OPENAI_API_KEY': 'OpenAI API (for script generation and TTS)',
    'PEXELS_API_KEY': 'Pexels API (for B-roll videos)',
    'PIXABAY_API_KEY': 'Pixabay API (fallback for B-roll)',
    'YOUTUBE_CLIENT_ID': 'YouTube OAuth Client ID',
    'YOUTUBE_CLIENT_SECRET': 'YouTube OAuth Client Secret'
}

optional_keys = {
    'YOUTUBE_SCHEDULE_TIME': 'Scheduled publish time (default: 21:00)',
    'YOUTUBE_PRIVACY_STATUS': 'Privacy status (default: unlisted)'
}

print("=" * 60)
print("ENVIRONMENT VARIABLES CHECK")
print("=" * 60)

missing = []
present = []

for key, description in required_keys.items():
    value = os.getenv(key)
    if value and value.strip() and 'your_' not in value.lower():
        present.append(key)
        print(f"[OK] {key}: Set")
    else:
        missing.append(key)
        print(f"[MISSING] {key}: MISSING - {description}")

print("\nOptional variables:")
for key, description in optional_keys.items():
    value = os.getenv(key)
    if value:
        print(f"  {key}: {value}")
    else:
        print(f"  {key}: Using default")

print("\n" + "=" * 60)
if missing:
    print(f"[ERROR] {len(missing)} required key(s) missing!")
    print("Please set the missing keys in your .env file.")
    exit(1)
else:
    print("[SUCCESS] All required keys are set!")
    print("=" * 60)
    print("\nYou can now run:")
    print("  python scripts/test_pipeline.py  (5-minute test video)")
    print("  python scripts/test_thumbnail.py  (test thumbnail generation)")
    print("  python scripts/generate_video.py  (full 30-minute video + upload)")

