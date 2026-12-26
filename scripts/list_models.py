"""List Gemini models that can generate content. Usage: python scripts/list_models.py (reads GEMINI_API_KEY from env or .env)."""
import os
from pathlib import Path

if not os.getenv("GEMINI_API_KEY") and Path(".env").exists():
    for line in Path(".env").read_text().splitlines():
        if line.startswith("GEMINI_API_KEY="):
            os.environ["GEMINI_API_KEY"] = line.split("=", 1)[1].strip()

from google import genai  # noqa: E402

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
for m in client.models.list():
    actions = getattr(m, "supported_actions", None) or []
    if "generateContent" in actions and "flash" in m.name:
        print(m.name)
print("Pick the newest stable flash model above (vision capable) and set GEMINI_MODEL without the 'models/' prefix.")
