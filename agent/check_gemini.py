"""Run from the agent folder:  uv run python check_gemini.py
Prints package versions, which Live models your key can see, and tries a real
Live connection with each candidate model. Prints no secrets."""
import asyncio
import os
from importlib.metadata import version

from dotenv import load_dotenv
from google import genai

load_dotenv(".env.local")
key = os.environ.get("GOOGLE_API_KEY")
print("GOOGLE_API_KEY set:", bool(key), "| length:", len(key or ""))
print("GOOGLE_GENAI_USE_VERTEXAI:", os.environ.get("GOOGLE_GENAI_USE_VERTEXAI"))
for pkg in ("livekit-agents", "livekit-plugins-google", "google-genai"):
    print(pkg, version(pkg))

client = genai.Client(api_key=key)

print("key prefix (first 3 chars):", (key or "")[:3])

print("\nAll models visible to this key:")
names = []
try:
    for m in client.models.list():
        names.append(m.name or "")
    print("  total models:", len(names))
    for n in names:
        if "live" in n or "audio" in n:
            print("  live/audio:", n)
    for n in names[:8]:
        print("  sample:", n)
except Exception as e:
    print("  list failed:", repr(e)[:600])

print("\nPlain text call (does the key work at all?):")
try:
    text_models = [n for n in names if "flash" in n and "live" not in n and "audio" not in n]
    tm = text_models[0] if text_models else "gemini-2.5-flash"
    r = client.models.generate_content(model=tm, contents="Say hi in two words.")
    print("  OK", tm, "->", (r.text or "").strip()[:40])
except Exception as e:
    print("  FAILED:", repr(e)[:600])

CANDIDATES = [
    os.environ.get("GEMINI_LIVE_MODEL", "gemini-3.8-live"),
    "gemini-3.8-live-extended-thinking",
    "gemini-2.5-flash-native-audio-preview-12-2025",
]


async def try_model(model: str) -> None:
    try:
        async with client.aio.live.connect(
            model=model, config={"response_modalities": ["AUDIO"]}
        ):
            print(f"  OK      {model}")
    except Exception as e:
        print(f"  FAILED  {model}: {repr(e)[:200]}")


async def main() -> None:
    print("\nLive connection test:")
    for m in dict.fromkeys(CANDIDATES):
        await try_model(m)


asyncio.run(main())
