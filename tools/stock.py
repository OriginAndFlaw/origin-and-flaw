"""Pixabay stock video for body scenes (owner, 30 Nov 2026: "use Pixabay as much as possible, Flow only for what
Pixabay cannot have").

    python -X utf8 tools/stock.py search <ep> [n ...]   candidates per scene -> out/<ep>/stock/sheet_*.jpg
    python -X utf8 tools/stock.py pick <ep> 17:2 18:1    chosen candidate -> scene["stock"] (URL + licence record)
    python -X utf8 tools/stock.py drop <ep> 17 18        scene goes back to a still (Flow)

Queries come from scene["stock_query"]. Videos only (Pixabay photos stop at 1280 px through the API, too soft for
1080p). The render downloads the chosen file itself (oaf/stock.py), so nothing large is committed.
Pixabay Content License: free for commercial use, no attribution needed; we credit Pixabay in the description anyway.
The key is read from PIXABAY_API_KEY or ~/.flow-mcp/pixabay-key and never printed.
"""
from __future__ import annotations

import io
import json
import os
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def key() -> str:
    k = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not k:
        p = Path.home() / ".flow-mcp" / "pixabay-key"
        k = p.read_text(encoding="utf-8").strip() if p.exists() else ""
    if not k:
        raise SystemExit("no Pixabay key (PIXABAY_API_KEY or ~/.flow-mcp/pixabay-key)")
    return k


def load(ep: str) -> tuple[Path, dict]:
    p = ROOT / "episodes" / ep / "episode.json"
    return p, json.loads(p.read_text(encoding="utf-8"))


def save(p: Path, e: dict) -> None:
    p.write_text(json.dumps(e, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def needed(scenes: list[dict]) -> dict[int, float]:
    """Seconds each scene is on screen, from the planned start times."""
    def sec(t: str) -> float:
        m, s = t.split(":")
        return int(m) * 60 + float(s)
    out = {}
    for a, b in zip(scenes, scenes[1:] + [None]):
        out[int(a["n"])] = (sec(b["t"]) - sec(a["t"])) if b else 12.0
    return out


def search(q: str, k: str, n: int = 4) -> list[dict]:
    r = requests.get("https://pixabay.com/api/videos/", timeout=60,
                     params={"key": k, "q": q[:100], "safesearch": "true", "per_page": 20, "min_width": 1920})
    r.raise_for_status()
    hits = []
    for h in r.json().get("hits", []):
        v = h["videos"].get("medium") or {}
        if v.get("width", 0) < 1920 or not v.get("url"):
            v = h["videos"].get("large") or {}
        if v.get("width", 0) < 1920 or not v.get("url"):
            continue
        hits.append({"id": h["id"], "page": h["pageURL"], "user": h["user"], "tags": h["tags"],
                     "duration": h["duration"], "url": v["url"], "w": v["width"], "h": v["height"],
                     "thumb": v.get("thumbnail") or h["videos"]["tiny"].get("thumbnail", "")})
        if len(hits) >= n:
            break
    return hits


def sheet(rows: list[tuple[int, str, list[dict]]], dst: Path) -> None:
    tw, th, pad, lab = 384, 216, 6, 34
    im = Image.new("RGB", (pad + 4 * (tw + pad) + 0, len(rows) * (th + lab + pad) + pad), (20, 20, 20))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        f = ImageFont.load_default()
    for r, (n, q, hits) in enumerate(rows):
        y = pad + r * (th + lab + pad)
        d.text((pad, y + 2), f"#{n}  {q}"[:90], fill=(240, 200, 90), font=f)
        for c, h in enumerate(hits):
            x = pad + c * (tw + pad)
            try:
                t = Image.open(io.BytesIO(requests.get(h["thumb"], timeout=60).content)).convert("RGB")
                im.paste(t.resize((tw, th)), (x, y + lab))
            except Exception:
                pass
            d.rectangle((x, y + lab, x + 70, y + lab + 22), fill=(0, 0, 0))
            d.text((x + 4, y + lab + 2), f"{c + 1}  {h['duration']}s", fill=(255, 255, 255), font=f)
    im.save(dst, quality=85)


def cmd_search(ep: str, only: list[int]) -> None:
    p, e = load(ep)
    k = key()
    need = needed(e["scenes"])
    out = ROOT / "out" / ep / "stock"
    out.mkdir(parents=True, exist_ok=True)
    cand_p = out / "candidates.json"
    cands = json.loads(cand_p.read_text(encoding="utf-8")) if cand_p.exists() else {}
    rows = []
    for s in e["scenes"]:
        n = int(s["n"])
        if not s.get("stock_query") or (only and n not in only):
            continue
        hits = [h for h in search(s["stock_query"], k, 12) if h["duration"] >= min(need[n], 20) * 0.75][:4]
        cands[str(n)] = hits
        rows.append((n, f"{s['stock_query']}  (needs {need[n]:.0f}s)", hits))
    cand_p.write_text(json.dumps(cands, indent=1), encoding="utf-8")
    for i in range(0, len(rows), 8):
        sheet(rows[i:i + 8], out / f"sheet_{i // 8 + 1:02d}.jpg")
    print(f"{len(rows)} scenes searched, {sum(1 for r in rows if not r[2])} with no candidate; sheets in {out}")


def cmd_pick(ep: str, picks: list[str]) -> None:
    p, e = load(ep)
    cands = json.loads((ROOT / "out" / ep / "stock" / "candidates.json").read_text(encoding="utf-8"))
    by_n = {int(s["n"]): s for s in e["scenes"]}
    for pk in picks:
        n, c = (int(x) for x in pk.split(":"))
        h = cands[str(n)][c - 1]
        by_n[n]["stock"] = {"url": h["url"], "page": h["page"], "user": h["user"], "id": h["id"],
                            "duration": h["duration"], "licence": "Pixabay Content License"}
    save(p, e)
    print(f"{len(picks)} scenes now use Pixabay video")


def cmd_drop(ep: str, ns: list[int]) -> None:
    p, e = load(ep)
    for s in e["scenes"]:
        if int(s["n"]) in ns:
            s.pop("stock", None)
    save(p, e)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    if a[0] == "search":
        cmd_search(a[1], [int(x) for x in a[2:]])
    elif a[0] == "pick":
        cmd_pick(a[1], a[2:])
    elif a[0] == "drop":
        cmd_drop(a[1], [int(x) for x in a[2:]])
    else:
        raise SystemExit(__doc__)
