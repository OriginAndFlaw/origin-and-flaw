"""Final AI review of a finished video before it is scheduled (owner, 5 Dec 2026).

Gemini watches and listens to the whole file and checks it against the script: picture matches the words, no broken
AI pictures, no picture held too long, no audio glitches, the Short's closing line. It uses ONLY the key from the
"OAF Gemini Free" project (billing switched off), so a review can never cost money: when the free daily limit is
used up the call simply fails and the review says so.

    python -m oaf.review --episode ep08-sucralose --file out/ep08-sucralose/rel/short_en.mp4 --kind short
Writes <file>.review.md next to the video and prints the verdict (PASS / FIX). Exit code 1 on FIX.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import requests

API = "https://generativelanguage.googleapis.com"
MODEL = "gemini-flash-latest"  # 2.5-flash answered 404 on the free tier (5 Dec 2026)
ROOT = Path(__file__).resolve().parent.parent


def free_key() -> str:
    # Only the billing-free project's key. Never the shared key: its project may be billed.
    f = Path.home() / ".flow-mcp" / "gemini-key-oaf"
    k = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    if not k:
        sys.exit("no free Gemini key at ~/.flow-mcp/gemini-key-oaf (the owner makes it in the OAF Gemini Free project)")
    return k


def upload(path: Path, key: str) -> dict:
    size = path.stat().st_size
    start = requests.post(f"{API}/upload/v1beta/files", headers={
        "x-goog-api-key": key, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": "video/mp4",
        "Content-Type": "application/json"}, json={"file": {"display_name": path.name}}, timeout=60)
    start.raise_for_status()
    url = start.headers["X-Goog-Upload-URL"]
    with path.open("rb") as fh:
        done = requests.post(url, headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize",
                                           "Content-Length": str(size)}, data=fh, timeout=1800)
    done.raise_for_status()
    f = done.json()["file"]
    for _ in range(120):  # Gemini processes video before it can be read
        if f.get("state") == "ACTIVE":
            return f
        if f.get("state") == "FAILED":
            sys.exit(f"Gemini could not process {path.name}")
        time.sleep(5)
        f = requests.get(f"{API}/v1beta/{f['name']}", headers={"x-goog-api-key": key}, timeout=60).json()
    sys.exit("Gemini took too long to process the video")


PROMPT = """You are the final quality checker of a faceless YouTube documentary channel, "Origin & Flaw".
Watch and listen to the WHOLE video. It is a {kind}. The narration script is below.

Report only REAL problems a viewer would notice. For each give the timestamp (m:ss), what is wrong, and how to fix it.
Check:
1. Picture vs words: does each picture show what the narration is saying at that moment? Flag clear mismatches
   (e.g. a river while the voice talks about a researcher), not loose illustrations.
2. Broken AI pictures: extra or melted fingers, distorted faces, garbled or fake-looking text, logos or brand names,
   watermarks, anything disturbing or unrelated (personal photos, ID cards, documents).
3. A picture held so long it gets boring (over ~12 seconds with no change).
4. Audio: cut-off or repeated words, clicks, long silences, music louder than the voice, wrong pronunciation of a
   name or term from the script.
5. Burned-in captions (Shorts): words that do not match the voice, captions covering an important part of the picture.
6. {closing}
7. Anything that looks like low-effort "AI slop" or could break YouTube rules.

Answer ONLY with JSON: {{"verdict": "PASS" or "FIX", "problems": [{{"at": "m:ss", "type": "...", "what": "...",
"fix": "..."}}], "good": "one sentence on what works"}}. verdict is FIX only if at least one problem should be fixed
before posting.

SCRIPT:
{script}
"""


def review(video: Path, script: str, kind: str, key: str) -> dict:
    f = upload(video, key)
    closing = ('The Short must end with the spoken line "The full story is on YouTube. Search Origin and Flaw."'
               if kind == "short" else "The long video should end cleanly (no cut-off last sentence).")
    body = {"contents": [{"parts": [{"file_data": {"mime_type": "video/mp4", "file_uri": f["uri"]}},
                                    {"text": PROMPT.format(kind=kind, closing=closing, script=script[:30000])}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    r = None
    for model in (MODEL, "gemini-3.5-flash", "gemini-2.5-flash-lite"):  # busy (503) or missing (404): try the next
        for attempt in range(3):
            r = requests.post(f"{API}/v1beta/models/{model}:generateContent", headers={"x-goog-api-key": key},
                              json=body, timeout=900)
            if r.status_code not in (500, 503):
                break
            time.sleep(20 * (attempt + 1))
        if r.ok or r.status_code == 429:
            print(f"(reviewed by {model})")
            break
    requests.delete(f"{API}/v1beta/{f['name']}", headers={"x-goog-api-key": key}, timeout=60)
    if r.status_code == 429:
        sys.exit("free Gemini limit used up for today: review again tomorrow (no money is spent)")
    if not r.ok:
        sys.exit(f"Gemini said {r.status_code}: {r.text[:500]}")
    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--kind", choices=["long", "short"], required=True)
    ap.add_argument("--script", help="script file (default: script_en.txt for long, short_en.txt for short)")
    a = ap.parse_args()
    folder = ROOT / "episodes" / a.episode
    script = (Path(a.script) if a.script else folder / ("script_en.txt" if a.kind == "long" else "short_en.txt"))
    video = Path(a.file)
    res = review(video, script.read_text(encoding="utf-8"), a.kind, free_key())
    lines = [f"# AI review: {video.name} ({a.episode}, {a.kind})", "", f"**Verdict: {res.get('verdict')}**", "",
             res.get("good", ""), ""]
    for p in res.get("problems", []):
        lines.append(f"- {p.get('at')} [{p.get('type')}] {p.get('what')} -> {p.get('fix')}")
    out = video.with_suffix(".review.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(0 if res.get("verdict") == "PASS" else 1)


if __name__ == "__main__":
    main()
