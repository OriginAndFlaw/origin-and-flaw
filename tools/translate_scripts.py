"""Translate an episode's English narration into the dub languages (free Gemini from the billing-free project
first, else the free Google endpoint; run on a PC). Check the result with tools/translation_check.py.

    python -X utf8 tools/translate_scripts.py ep04-teflon            # every language in config dubs
    python -X utf8 tools/translate_scripts.py ep04-teflon es pt     # only these

Writes episodes/<ep>/script_<lang>.txt and short_<lang>.txt next to the English ones. A script that
already exists is never overwritten (Arabic is written by hand), so hand-fixed files stay.
Read a few lines of every result before rendering: names, numbers and units must survive.
"""
import json
import sys
import time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
URL = "https://translate.googleapis.com/translate_a/single"


def tr(text: str, lang: str) -> str:
    for attempt in range(5):
        r = requests.get(URL, params={"client": "gtx", "sl": "en", "tl": lang, "dt": "t", "q": text}, timeout=30)
        if r.status_code == 200:
            return "".join(part[0] for part in r.json()[0] if part[0])
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"translation to {lang} failed: HTTP {r.status_code}")


LANG_NAMES = {"es": "Latin American Spanish", "hi": "Hindi", "pt": "Brazilian Portuguese", "ar": "Modern Standard Arabic",
              "fr": "French", "de": "German", "id": "Indonesian"}
GEMINI_PROMPT = """Translate this YouTube documentary narration from English into {lang}. A voice will READ IT ALOUD as an
audio track, so write natural, spoken {lang} that a native narrator would say, not a word-for-word copy.
Rules: keep every fact, number, date and name exactly; years are spoken in English in the source ("twenty sixteen" =
the year 2016): write them as years the way a {lang} narrator would read them; keep brand, product and journal
names as they are known in {lang} (Splenda, Nature, Cell); keep the channel name "Origin and Flaw" in English; keep
the paragraph breaks; keep it about as long as the English. Answer with the translation only.

{text}"""


def gemini_tr(text: str, lang: str) -> str | None:
    """Free Gemini (billing-free project key) translation of the whole script; None when no key or it fails."""
    kf = Path.home() / ".flow-mcp" / "gemini-key-oaf"
    if not kf.exists():
        return None
    key = kf.read_text(encoding="utf-8").strip()
    for model in ("gemini-flash-latest", "gemini-3.5-flash", "gemini-2.5-flash-lite"):
        for attempt in range(3):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              headers={"x-goog-api-key": key}, timeout=600, json={
                                  "contents": [{"parts": [{"text": GEMINI_PROMPT.format(lang=LANG_NAMES.get(lang, lang), text=text)}]}],
                                  "generationConfig": {"temperature": 0.3}})
            if r.status_code not in (500, 503):
                break
            time.sleep(20 * (attempt + 1))
        if r.ok:
            return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        if r.status_code == 429:
            return None
    return None


def translate_file(src: Path, dst: Path, lang: str) -> None:
    if dst.exists():
        print(f"keep {dst.name}")
        return
    g = gemini_tr(src.read_text(encoding="utf-8"), lang)
    if g:
        dst.write_text(g + "\n", encoding="utf-8")
        print(f"wrote {dst.name} (Gemini): {len(g.split())} words")
        return
    print(f"{dst.name}: Gemini unavailable, using the plain translator (check years and names by hand)")
    paras = src.read_text(encoding="utf-8").split("\n\n")
    out = []
    for p in paras:
        out.append(tr(p.strip(), lang) if p.strip() else "")
        time.sleep(0.6)
    dst.write_text("\n\n".join(out).strip() + "\n", encoding="utf-8")
    print(f"wrote {dst.name}: {len(dst.read_text(encoding='utf-8').split())} words")


def main() -> None:
    ep_id = sys.argv[1]
    cfg = yaml.safe_load((ROOT / "config.yml").read_text(encoding="utf-8"))
    langs = sys.argv[2:] or [l for l in cfg["dubs"] if l != "ar"]
    folder = ROOT / "episodes" / ep_id
    ep = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
    for lang in langs:
        translate_file(folder / ep["scripts"]["en"], folder / f"script_{lang}.txt", lang)
        if ep.get("short", {}).get("en"):
            translate_file(folder / ep["short"]["en"], folder / f"short_{lang}.txt", lang)


if __name__ == "__main__":
    main()
