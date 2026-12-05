"""Check machine translations of an episode against the English script with free Gemini (owner 5 Dec 2026).

    python -X utf8 tools/translation_check.py ep08-sucralose hi pt ar

Uses only the billing-free key (~/.flow-mcp/gemini-key-oaf). Prints problems per language and writes
out/<ep>/translation_check.json. Fix a line in episodes/<ep>/script_<lang>.txt by hand, then render the dubs."""
import json, sys, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
API = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
NAMES = {"es": "Spanish", "hi": "Hindi", "pt": "Brazilian Portuguese", "ar": "Arabic", "fr": "French", "de": "German", "id": "Indonesian"}
PROMPT = """You check a machine translation of a documentary narration from English into {lang}. It will be read aloud
by a voice for a YouTube audio track. List only REAL problems: wrong meaning, wrong or dropped numbers, dates, units or
names, sentences left out, words a native listener would find wrong or awkward, anything that sounds machine-made.
For each give the problem sentence in {lang}, what is wrong, and a corrected sentence in {lang}.
Answer ONLY JSON: {{"ok": true|false, "problems": [{{"line": "...", "what": "...", "fixed": "..."}}]}}

ENGLISH:
{en}

{lang} TRANSLATION:
{tr}
"""


def ask(key, text):
    for model in ("gemini-flash-latest", "gemini-3.5-flash", "gemini-2.5-flash-lite"):
        for attempt in range(3):
            r = requests.post(API.format(m=model), headers={"x-goog-api-key": key}, timeout=600, json={
                "contents": [{"parts": [{"text": text}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1}})
            if r.status_code not in (500, 503):
                break
            time.sleep(20 * (attempt + 1))
        if r.status_code == 429:
            sys.exit("free Gemini limit used up for today (no money is spent)")
        if r.ok:
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
    sys.exit(f"Gemini said {r.status_code}: {r.text[:300]}")


def main():
    ep, langs = sys.argv[1], sys.argv[2:]
    key = (Path.home() / ".flow-mcp" / "gemini-key-oaf").read_text(encoding="utf-8").strip()
    folder = ROOT / "episodes" / ep
    res = {}
    for lang in langs:
        for stem in ("script", "short"):
            en, tr = folder / f"{stem}_en.txt", folder / f"{stem}_{lang}.txt"
            if not (en.exists() and tr.exists()):
                continue
            out = ask(key, PROMPT.format(lang=NAMES.get(lang, lang), en=en.read_text(encoding="utf-8"),
                                         tr=tr.read_text(encoding="utf-8")))
            res[f"{stem}_{lang}"] = out
            print(f"\n== {stem}_{lang}: {'OK' if out.get('ok') else 'FIX'} ({len(out.get('problems', []))} problems)")
            for p in out.get("problems", []):
                print(f"- {p.get('what')}\n  now:   {p.get('line')}\n  fixed: {p.get('fixed')}")
    o = ROOT / "out" / ep
    o.mkdir(parents=True, exist_ok=True)
    (o / "translation_check.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
