"""Pillow graphics: chapter title overlays, callouts and thumbnails.

Thumbnails follow team/reports/thumbnails-2026-11-29.md: a mid-teal ground (never black), a warm amber rim on the
hero, at most 3 words in Anton (cream, one amber word, dark stroke) in the left 40%, and nothing in the bottom-right
timestamp corner or the top-right hover-icon corner. `python -m oaf.cards <ep>` writes the A/B/C variants from
episode.json "thumbnails" plus a QA sheet (full size, 320x180 and 168x94 on white and on dark).
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AMBER = (232, 168, 72)
CREAM = (238, 228, 210)


def _font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    names = (["georgiab.ttf", "DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf"] if bold
             else ["georgiai.ttf", "DejaVuSerif-Italic.ttf", "NotoSerif-Italic.ttf"])
    dirs = [r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/noto",
            os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")]
    for d in dirs:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def chapter_overlay(number: int, title: str, dst: Path, w: int = 1920, h: int = 1080) -> Path:
    """Transparent PNG: small 'CHAPTER N' and the title, lower-left, with a soft dark band behind."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    band = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Top-left: the bottom of the frame belongs to the viewer's closed captions, which must never collide.
    ImageDraw.Draw(band).rectangle((0, int(h * 0.06), int(w * 0.62), int(h * 0.24)), fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, band.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    x = int(w * 0.06)
    d.text((x, int(h * 0.085)), f"CHAPTER {number}", font=_font(True, int(h * 0.028)), fill=AMBER)
    d.line((x, int(h * 0.13), x + int(w * 0.08), int(h * 0.13)), fill=AMBER, width=3)
    d.text((x, int(h * 0.145)), title, font=_font(True, int(h * 0.058)), fill=CREAM)
    im.save(dst)
    return dst


def callout(text: str, dst: Path, w: int = 1920, h: int = 1080) -> Path:
    """Transparent PNG: one big number or very short fact (e.g. "114", "60% -> 30%") in amber, upper right,
    away from the chapter card (upper left) and the viewer's captions (bottom). Numbers read in any language."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((int(w * 0.56), int(h * 0.04), int(w * 0.98), int(h * 0.46)), fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(im)
    size = int(h * (0.16 if len(text) <= 6 else 0.10))
    font = _font(True, size)
    tw = d.textlength(text, font=font)
    x, y = int(w * 0.94 - tw), int(h * 0.12)
    d.text((x + 3, y + 4), text, font=font, fill=(0, 0, 0, 160))
    d.text((x, y), text, font=font, fill=AMBER)
    d.line((x, y + size + int(h * 0.025), x + min(tw, w * 0.2), y + size + int(h * 0.025)), fill=CREAM, width=4)
    im.save(dst)
    return dst


# ---------------------------------------------------------------- thumbnails
TW, TH = 1280, 720
TEAL_LO = (31, 78, 86)        # #1F4E56
TEAL_HI = (42, 102, 112)      # #2A6670
TEXT_CREAM = (244, 235, 221)  # #F4EBDD
STROKE = (8, 22, 26)
TEXT_LEFT = 0.045             # left margin, fraction of the width
TEXT_ZONE = 0.40              # text never passes 40% of the width
MIN_CAP = 0.13                # cap height >= 13% of the frame height
STAMP = (0.78, 0.82)          # bottom-right timestamp box starts here (x, y) -> 22% x 18%
HOVER = (0.80, 0.16)          # top-right hover icons: x >= 80%, y <= 16%
FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def _display_font(size: int) -> ImageFont.FreeTypeFont:
    """Anton, else Archivo Black, else the old bold font."""
    for n in ("Anton-Regular.ttf", "ArchivoBlack-Regular.ttf"):
        if (FONTS / n).exists():
            return ImageFont.truetype(str(FONTS / n), size)
    return _font(True, size)


def _cap_ratio() -> float:
    b = _display_font(1000).getbbox("H", anchor="ls")
    return (b[3] - b[1]) / 1000


def _cover(im: Image.Image, w: int, h: int, focus=(0.5, 0.5), zoom: float = 1.0, at=(0.5, 0.5)) -> Image.Image:
    """Scale `im` to cover w x h (times zoom) and put source point `focus` at output point `at`. When the subject
    is pushed right past the picture's left edge, a blurred stretch of the picture fills the gap (it sits under the
    teal text field anyway)."""
    sw, sh = im.size
    s = max(w / sw, h / sh) * max(float(zoom), 1.0)
    big = im.resize((max(1, round(sw * s)), max(1, round(sh * s))), Image.LANCZOS)
    ox = round(at[0] * w - focus[0] * big.width)
    oy = round(at[1] * h - focus[1] * big.height)
    ox = min(ox, 0) if ox <= 0 else ox          # a gap is only allowed on the left
    ox = max(ox, w - big.width)
    oy = min(0, max(oy, h - big.height))
    out = Image.new("RGB", (w, h))
    out.paste(big, (ox, oy))
    if ox <= 0:
        return out
    back = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    feather = Image.new("L", (w, h), 0)
    fd = ImageDraw.Draw(feather)
    ramp = 160
    for x in range(ox, w):
        fd.line((x, 0, x, h), fill=min(255, int(255 * (x - ox) / ramp)))
    return Image.composite(out, back, feather)


def _grade(im: Image.Image, rim: float = 0.55, warm_from: float = 0.42) -> Image.Image:
    """Lift shadows to mid teal (screen blend, so detail stays) and warm the hero side with amber light plus an
    amber rim on its strong edges: a warm hero on a cool ground."""
    import numpy as np
    a = np.asarray(im, dtype=np.float32) / 255.0
    h, w = a.shape[:2]
    L = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lo, hi = np.array(TEAL_LO, np.float32), np.array(TEAL_HI, np.float32)
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    teal = (lo + (hi - lo) * (1 - np.abs(ys - 0.5) * 2)) / 255.0
    k = (0.95 * (1 - L) ** 2.2)[..., None]
    a = 1 - (1 - a) * (1 - teal * k)                     # black -> #1F4E56..#2A6670, never black
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    g = np.clip((xs - warm_from) / 0.25, 0, 1)            # warm light only on the hero side
    amber = np.array(AMBER, np.float32) / 255.0
    a = a + (amber * 0.38)[None, None, :] * ((L ** 2) * g)[..., None]
    if rim > 0:
        Li = Image.fromarray(np.uint8(np.clip(L, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(2))
        e = np.asarray(Li.filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0
        e = np.clip((e - 0.10) / 0.25, 0, 1) * np.clip((L - 0.25) / 0.3, 0, 1)
        e = np.asarray(Image.fromarray(np.uint8(e * 255)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255.0
        a = a + amber[None, None, :] * (e * g * rim)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))


def _text_panel(im: Image.Image, pos: str, strength: float = 0.80) -> Image.Image:
    """Mid-teal field behind the text: the left side, or a top/bottom band on the left."""
    import numpy as np
    w, h = im.size
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    ax = np.clip((0.60 - xs) / 0.32, 0, 1) ** 1.4         # full to ~28% of the width, gone by 60%
    if pos == "top":
        ay = np.clip((0.62 - ys) / 0.30, 0, 1)
    elif pos == "bottom":
        ay = np.clip((ys - 0.38) / 0.30, 0, 1)
    else:
        ay = np.ones_like(ys)
    alpha = (ax * ay * strength)[..., None]
    lo, hi = np.array(TEAL_LO, np.float32), np.array(TEAL_HI, np.float32)
    teal = (lo + (hi - lo) * (1 - np.abs(ys - 0.5) * 2)[..., None]) * np.ones((1, w, 1), np.float32)
    a = np.asarray(im, dtype=np.float32)
    return Image.fromarray(np.uint8(a * (1 - alpha) + teal * alpha))


NEQ = "≠"


def _tlen(f: ImageFont.FreeTypeFont, t: str) -> float:
    return _cap_ratio() * f.size * 0.62 if t == NEQ else f.getlength(t)


def _draw_neq(d: ImageDraw.ImageDraw, x: float, base: float, f, col, stroke: int) -> tuple:
    cap = _cap_ratio() * f.size
    w, th = cap * 0.62, cap * 0.13
    mid = base - cap * 0.5
    bars = [(x, mid - cap * 0.07 - th, x + w, mid - cap * 0.07), (x, mid + cap * 0.07, x + w, mid + cap * 0.07 + th)]
    slash = (x + w * 0.22, base - cap * 0.08, x + w * 0.78, base - cap * 0.92)
    sw = int(cap * 0.11)
    for b in bars:
        d.rectangle((b[0] - stroke, b[1] - stroke, b[2] + stroke, b[3] + stroke), fill=STROKE)
    d.line(slash, fill=STROKE, width=sw + 2 * stroke)
    for b in bars:
        d.rectangle(b, fill=col)
    d.line(slash, fill=col, width=sw)
    return (int(x - stroke), int(base - cap * 0.92 - stroke), int(x + w + stroke), int(base - cap * 0.08 + stroke))


def _clean_words(words: str) -> list[str]:
    toks = [t.strip(".").upper() for t in (words or "").split()]
    toks = [t for t in toks if t]
    if len(toks) > 3:
        raise ValueError(f"thumbnail text has {len(toks)} words, the limit is 3: {words!r}")
    return toks


def _fit_lines(toks: list[str], max_w: int, max_h: int) -> tuple[list[list[str]], int, bool]:
    """Best 1- or 2-line arrangement and the biggest font size that fits. Returns (lines, size, fits)."""
    cap = _cap_ratio()
    smin = int(MIN_CAP * TH / cap + 0.999)
    smax = int(0.25 * TH / cap)   # caps at most 25% of the frame height
    # never start a line with a bare symbol ("KG / = LB" reads wrong): keep it with the word before it
    options = [[toks]] + [[toks[:i], toks[i:]] for i in range(1, len(toks)) if any(c.isalnum() for c in toks[i])]
    best = None
    for lines in options:
        def fits(s: int, lines=lines) -> bool:
            f = _display_font(s)
            sp = f.getlength(" ")
            wid = max(sum(_tlen(f, t) for t in ln) + sp * (len(ln) - 1) for ln in lines) + 20
            hgt = cap * s * (len(lines) + 0.22 * (len(lines) - 1))
            return wid <= max_w and hgt <= max_h
        lo, hi = smin, smax
        if not fits(lo):
            continue
        while lo < hi:
            mid = (lo + hi + 1) // 2
            lo, hi = (mid, hi) if fits(mid) else (lo, mid - 1)
        if best is None or lo > best[1] + 6:   # fewer lines unless the split is clearly bigger
            best = (lines, lo)
    if best is None:
        return ([toks] if len(toks) == 1 else [toks[:1], toks[1:]]), smin, False
    return best[0], best[1], True


def _draw_words(im: Image.Image, toks: list[str], amber: str, pos: str) -> dict:
    """Cream words with the amber word(s), 10 px dark stroke and a soft shadow, inside the left 40%."""
    info = {"ok": True, "notes": [], "bbox": None}
    if not toks:
        return info
    x0 = int(TEXT_LEFT * TW)
    lines, size, ok = _fit_lines(toks, int(TEXT_ZONE * TW) - x0, int(TH * 0.78))
    if not ok:
        info["ok"] = False
        info["notes"].append("text does not fit the left 40% at the minimum size")
    f = _display_font(size)
    cap = _cap_ratio() * size
    pitch = cap * 1.22
    block = cap + pitch * (len(lines) - 1)
    y_top = {"top": TH * 0.09, "bottom": TH * 0.80 - block}.get(pos, (TH - block) / 2)
    amb = {a.strip(".").upper() for a in (amber or "").split()}
    sp = f.getlength(" ")
    stroke = 10
    shadow = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(shadow)
    runs = []
    for i, ln in enumerate(lines):
        base = y_top + cap + i * pitch
        x = x0
        for t in ln:
            runs.append((x, base, t, AMBER if t in amb else TEXT_CREAM))
            if t != NEQ:
                sd.text((x + 6, base + 8), t, font=f, anchor="ls", fill=190, stroke_width=stroke)
            x += _tlen(f, t) + sp
    im.paste(Image.new("RGB", im.size, (0, 0, 0)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    boxes = []
    for x, base, t, col in runs:
        if t == NEQ:   # Anton's not-equal glyph has no slash: draw the sign ourselves at cap size
            boxes.append(_draw_neq(d, x, base, f, col, stroke))
            continue
        d.text((x, base), t, font=f, anchor="ls", fill=col, stroke_width=stroke, stroke_fill=STROKE)
        boxes.append(d.textbbox((x, base), t, font=f, anchor="ls", stroke_width=stroke))
    bb = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    info.update(bbox=bb, size=size, cap_px=round(cap), lines=[" ".join(l) for l in lines])
    if cap < MIN_CAP * TH - 0.5:
        info["ok"] = False
        info["notes"].append(f"cap height {cap:.0f}px < {MIN_CAP * TH:.0f}px")
    if bb[2] > TEXT_ZONE * TW:
        info["ok"] = False
        info["notes"].append(f"text reaches x={bb[2]} (> 40% = {int(TEXT_ZONE * TW)})")
    if bb[2] > STAMP[0] * TW and bb[3] > STAMP[1] * TH:
        info["ok"] = False
        info["notes"].append("text in the timestamp corner")
    if bb[2] > HOVER[0] * TW and bb[1] < HOVER[1] * TH:
        info["ok"] = False
        info["notes"].append("text in the top-right corner")
    return info


def _save_under(im: Image.Image, dst: Path, limit: int = 2_000_000) -> Path:
    for q in (92, 88, 84, 80, 75, 70):
        im.save(dst, quality=q, optimize=True)
        if dst.stat().st_size < limit:
            break
    return dst


def compose_thumb(pics: list[Path], words: str, dst: Path, amber: str = "", layout: str = "hero",
                  focus=None, zoom=None, text_pos: str | None = None, hero_x: float | None = 0.66) -> dict:
    """One 1280x720 thumbnail. layout "hero": one picture, the subject (`focus`, fractions of the source) placed
    at the right third, text left. layout "split": two pictures side by side (before | after) with a thin amber
    divider, text top-left on the left half (or one ready-made split picture). Returns a QA info dict."""
    toks = _clean_words(words)
    if layout == "split":
        if len(pics) == 1:
            img = _cover(Image.open(pics[0]).convert("RGB"), TW, TH)
        else:
            fs = focus or [(0.5, 0.5), (0.5, 0.5)]
            zs = zoom or [1.0, 1.0]
            img = Image.new("RGB", (TW, TH))
            half = TW // 2
            for k, p in enumerate(pics[:2]):
                img.paste(_cover(Image.open(p).convert("RGB"), half, TH, tuple(fs[k]), float(zs[k])), (k * half, 0))
        img = ImageEnhance.Contrast(img).enhance(1.10)
        img = _grade(img, warm_from=0.0)
        pos = text_pos or "top"
        if toks:
            img = _text_panel(img, pos, 0.72)
        if len(pics) > 1:
            ImageDraw.Draw(img).rectangle((TW // 2 - 3, 0, TW // 2 + 2, TH), fill=AMBER)
    else:
        img = _cover(Image.open(pics[0]).convert("RGB"), TW, TH, tuple(focus or (0.5, 0.5)), float(zoom or 1.0),
                     at=(hero_x, 0.5) if hero_x else (0.5, 0.5))
        img = ImageEnhance.Contrast(img).enhance(1.12)
        img = _grade(img)
        pos = text_pos or "middle"
        if toks:
            img = _text_panel(img, pos)
    info = _draw_words(img, toks, amber, pos)
    _save_under(img, dst)
    info["bytes"] = dst.stat().st_size
    return info


def thumbnail(still: Path, words: str, dst: Path) -> Path:
    """1280x720 for the render pipeline: the still with a mid-teal lift and amber rim light, its subject moved to
    the right third, and the words (max 3, full stops dropped) in Anton on the left, the last word in amber."""
    toks = _clean_words(" ".join((words or "").split()[:3]))
    compose_thumb([Path(still)], " ".join(toks), Path(dst), amber=toks[-1] if toks else "")
    return dst


def _resolve(spec, folder: Path) -> Path:
    """A file name in <episode>/images/ or a scene number -> the existing still (never generates one)."""
    img = folder / "images"
    if isinstance(spec, str) and not spec.strip().isdigit():
        p = img / spec
        if p.exists():
            return p
        raise FileNotFoundError(p)
    n = int(spec)
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        p = img / f"{n:02d}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"no still for scene {n} in {img}")


def _pics_for(v: dict, folder: Path) -> tuple[list[Path], str]:
    """images/thumb_<id>.* (a picture made for this thumbnail) wins; else the variant's image(s), else scene(s)."""
    img = folder / "images"
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        own = img / f"thumb_{v['id']}{ext}"
        if own.exists():
            return [own], own.name
    if v.get("layout") == "split":
        specs = v.get("images") or v.get("scenes") or []
        if len(specs) < 2:
            raise ValueError(f"split variant {v['id']} needs two images or scenes")
        out = []
        for sp, fb in zip(specs, v.get("scenes") or specs):
            try:
                out.append(_resolve(sp, folder))
            except FileNotFoundError:
                out.append(_resolve(fb, folder))
        return out, " | ".join(p.name for p in out)
    spec = v.get("image", v.get("scene"))
    try:
        p = _resolve(spec, folder)
    except FileNotFoundError:
        if v.get("scene") is None:
            raise
        p = _resolve(v["scene"], folder)
    return [p], p.name


def _zones(im: Image.Image) -> Image.Image:
    """A copy with the no-text zones (timestamp, hover icons) outlined and the 40% text line dashed."""
    im = im.copy()
    d = ImageDraw.Draw(im)
    w, h = im.size
    red = (255, 60, 60)
    d.rectangle((int(STAMP[0] * w), int(STAMP[1] * h), w - 1, h - 1), outline=red, width=3)
    d.rectangle((int(HOVER[0] * w), 0, w - 1, int(HOVER[1] * h)), outline=red, width=3)
    for y in range(0, h, 24):
        d.line((int(TEXT_ZONE * w), y, int(TEXT_ZONE * w), y + 10), fill=(255, 255, 255), width=2)
    return im


def check_sheet(items: list[tuple[str, Path, dict]], dst: Path) -> Path:
    """Every variant at full size (zones outlined) and at 320x180 and 168x94 on white and on #0F0F0F."""
    pad, lab = 24, 56
    colw = pad + (320 + pad) * 2
    rowh = lab + TH + pad
    sheet = Image.new("RGB", (pad + TW + colw, pad + rowh * len(items)), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    fl = _display_font(30)
    fs = _font(True, 18)
    for r, (vid, path, info) in enumerate(items):
        y = pad + r * rowh
        im = Image.open(path).convert("RGB")
        note = "OK" if info.get("ok", True) else "CHECK: " + "; ".join(info.get("notes", []))
        d.text((pad, y + 8), f"{vid}   {info.get('words', '')}   [{info.get('layout', '')}]   {info.get('source', '')}"
               f"   cap {info.get('cap_px', '-')}px   {info.get('bytes', 0) // 1024} KB   {note}",
               font=fl, fill=(240, 240, 240))
        sheet.paste(_zones(im), (pad, y + lab))
        x0 = pad * 2 + TW
        for j, bg in enumerate([(255, 255, 255), (15, 15, 15)]):
            cx = x0 + j * (320 + pad)
            d.rectangle((cx - 8, y + lab, cx + 320 + 8, y + lab + 180 + 94 + pad * 3 + 40), fill=bg)
            cy = y + lab + pad
            for sw, sh in [(320, 180), (168, 94)]:
                sheet.paste(im.resize((sw, sh), Image.LANCZOS), (cx, cy))
                d.text((cx, cy + sh + 2), f"{sw}x{sh}", font=fs, fill=(120, 120, 120))
                cy += sh + pad + 14
    sheet.save(dst, quality=88)
    return dst


def thumbnail_variants(ep: dict, folder: Path, cfg: dict | None, out: Path) -> list[Path]:
    """Write <out>/thumb_<id>.jpg for every entry of episode.json "thumbnails", plus <out>/thumb_check.jpg.
    `out` is the episode's output folder (out/<ep>). Entry keys:
      id "A" | words "ONE NUT" (max 3) | amber "NUT" | layout "hero" | "split"
      image "thumb_A.jpg" or a scene number | scene <fallback scene number>
      images [left, right] / scenes [left, right] for a split
      focus [x, y] where the subject sits in the source (0-1; a list of two for a split) | zoom 1.0 (or [z1, z2])
      text_pos "middle" | "top" | "bottom" | hero_x 0.66 (where the subject lands; null = plain centre crop)
    images/thumb_<id>.jpg, when present, is used instead of the scene still."""
    variants = ep.get("thumbnails") or []
    if not variants:
        th = ep.get("thumbnail") or {}
        variants = [{"id": "A", "scene": th.get("scene", 7), "words": th.get("words", "")}]
    out.mkdir(parents=True, exist_ok=True)
    done, items = [], []
    for v in variants:
        pics, source = _pics_for(v, folder)
        layout = v.get("layout", "hero")
        if layout not in ("hero", "split") or (layout == "split" and len(pics) == 1 and
                                                 pics[0].name.startswith("thumb_") is False):
            layout = "hero"
        dst = out / f"thumb_{v['id']}.jpg"
        info = compose_thumb(pics, v.get("words", ""), dst, amber=v.get("amber", ""), layout=layout,
                             focus=v.get("focus"), zoom=v.get("zoom"), text_pos=v.get("text_pos"),
                             hero_x=v.get("hero_x", 0.66))
        info.update(words=v.get("words", ""), layout=layout, source=source)
        status = "ok" if info["ok"] else "CHECK " + "; ".join(info["notes"])
        print(f"[oaf] {dst.name}: {source}, cap {info.get('cap_px', '-')}px, {info['bytes'] // 1024} KB, {status}",
              flush=True)
        done.append(dst)
        items.append((v["id"], dst, info))
    check_sheet(items, out / "thumb_check.jpg")
    print(f"[oaf] QA sheet: {out / 'thumb_check.jpg'}", flush=True)
    return done


def main() -> None:
    import argparse
    from .common import OUT, load_episode
    ap = argparse.ArgumentParser(description="Make the A/B/C thumbnail variants and their QA sheet.")
    ap.add_argument("episode")
    a = ap.parse_args()
    ep, folder = load_episode(a.episode)
    thumbnail_variants(ep, folder, None, OUT / a.episode)


if __name__ == "__main__":
    main()
