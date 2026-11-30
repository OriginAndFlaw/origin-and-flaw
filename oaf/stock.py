"""Pixabay stock video chosen with tools/stock.py: fetched at render time (nothing large in git) and fitted to the
scene's length. Pixabay Content License: free for commercial use, no attribution required."""
from __future__ import annotations

from pathlib import Path

import requests

from .common import ROOT, log, run


def fetch(scene: dict, ep_id: str) -> Path | None:
    st = scene.get("stock")
    if not st:
        return None
    cache = ROOT / "out" / ep_id / "stock" / f"{int(scene['n']):02d}_{st['id']}.mp4"
    if cache.exists() and cache.stat().st_size > 100_000:
        return cache
    cache.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            r = requests.get(st["url"], timeout=300)
            if r.status_code == 200 and len(r.content) > 100_000:
                cache.write_bytes(r.content)
                return cache
            log(f"stock {scene['n']}: HTTP {r.status_code}")
        except requests.RequestException as e:
            log(f"stock {scene['n']} attempt {attempt + 1}: {e}")
    return None


def fit(src: Path, dur: float, have: float, dst: Path, cfg: dict, w: int, h: int,
        overlay: Path | None = None) -> Path:
    """Cut to `dur`; a clip a little short is slowed (at most 1.5x longer) instead of freezing on its last frame.
    Starts 0.5 s in when there is room (stock clips often open on a fade)."""
    fps = cfg["video"]["fps"]
    start = 0.5 if have >= dur + 1.0 else 0.0
    slow = min(1.5, max(1.0, dur / max(0.1, have - start)))
    vf = (f"setpts={slow:.4f}*PTS,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},"
          f"setsar=1,tpad=stop_mode=clone:stop_duration={dur:.3f}")
    from .render import enc  # same encoder settings as every other segment
    cmd = ["ffmpeg", "-y", "-ss", f"{start:.2f}", "-i", str(src)]
    if overlay:
        cmd += ["-i", str(overlay), "-filter_complex", f"[0:v]{vf}[b];[b][1:v]overlay=0:0,format=yuv420p"]
    else:
        cmd += ["-vf", vf + ",format=yuv420p"]
    run(cmd + ["-t", f"{dur:.3f}"] + enc(cfg) + ["-an", str(dst)])
    return dst
