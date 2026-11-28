"""Voice review: Gemini listens to a narration take alone and says whether it sounds like ONE narrator throughout
(same voice, loudness, tone and pace), listing every moment where it changes. Much faster than a full draft review.
    python tools/voice_review.py <audio.m4a> [more takes...]
EP04 (28-29 Nov): the draft review twice heard "a different voice actor" at the chunk joins of a Gemini take."""
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from oaf.tts import _gemini_key  # noqa: E402
from tools.gemini_review import API, MODEL  # noqa: E402

PROMPT = """Listen to this whole documentary narration. Does it sound like ONE narrator recorded in ONE session from
start to finish? Report every moment (m:ss) where the voice seems to change: a different person, a jump in loudness,
a change in tone, brightness, microphone sound, accent or speed. Ignore natural emphasis inside a sentence.
Answer as JSON only: {"verdict": "ONE VOICE" or "CHANGES", "changes": [{"time": "m:ss", "what": "..."}]}"""


def upload(path: Path, key: str) -> dict:
    mime = "audio/mp4" if path.suffix == ".m4a" else "audio/wav"
    size = path.stat().st_size
    r = requests.post(f"{API}/upload/v1beta/files", timeout=60, headers={
        "x-goog-api-key": key, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": mime,
        "Content-Type": "application/json"}, json={"file": {"display_name": path.name}})
    r.raise_for_status()
    with open(path, "rb") as f:
        r = requests.post(r.headers["X-Goog-Upload-URL"], data=f, timeout=600, headers={
            "Content-Length": str(size), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
    r.raise_for_status()
    info = r.json()["file"]
    for _ in range(60):
        if info.get("state") == "ACTIVE":
            return info
        time.sleep(5)
        info = requests.get(f"{API}/v1beta/{info['name']}", headers={"x-goog-api-key": key}, timeout=30).json()
    raise SystemExit("audio still processing")


def review(path: Path, key: str) -> dict:
    f = upload(path, key)
    body = {"contents": [{"parts": [{"file_data": {"mime_type": f["mimeType"], "file_uri": f["uri"]}}, {"text": PROMPT}]}],
            "generationConfig": {"response_mime_type": "application/json", "temperature": 0.1}}
    try:
        for attempt in range(3):
            r = requests.post(f"{API}/v1beta/models/{MODEL}:generateContent", headers={"x-goog-api-key": key},
                              json=body, timeout=300)
            if r.status_code in (429, 500, 503):
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        raise SystemExit("Gemini did not answer")
    finally:
        requests.delete(f"{API}/v1beta/{f['name']}", headers={"x-goog-api-key": key}, timeout=30)


if __name__ == "__main__":
    key = _gemini_key()
    for p in sys.argv[1:]:
        res = review(Path(p), key)
        print(f"{Path(p).name}: {res.get('verdict')}")
        for c in res.get("changes", []):
            print(f"  {c.get('time')}  {c.get('what')}")
