"""Deliver a rendered episode.

mode none : nothing (the GitHub Actions run keeps the files as a downloadable artifact)
mode api  : YouTube Data API v3 with the channel owner's OAuth refresh token
            (secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN). An unaudited Google Cloud project
            can only upload PRIVATE videos; request the free audit to post public automatically.
mode make : POST the file URLs to a Make.com webhook (MAKE_WEBHOOK_URL) whose YouTube module uploads them.

python -m oaf.upload --episode ep01-hyatt-regency [--base-url https://.../releases/download/ep01/]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata

import requests

from .common import OUT, env, load_config, load_episode, log

# the searchable topic name for an Instagram caption ("ig_topic" in episode.json overrides it)
IG_TOPIC = {"ep01-hyatt-regency": "the Hyatt Regency walkway collapse", "ep02-roman-concrete": "Roman concrete",
            "ep03-gimli-glider": "the Gimli Glider", "ep04-teflon": "Teflon", "ep05-antikythera": "the Antikythera mechanism",
            "ep06-tacoma": "the Tacoma Narrows Bridge", "ep07-laufenburg": "the Laufenburg bridge", "ep08-sucralose": "sucralose"}
IG_SKIP = {"documentary", "origin and flaw", "engineering mistakes", "the 1 inch mistake"}
IG_ASKS = ["Had you heard this story before? Tell us in the comments.",
           "Would you have spotted the flaw? Tell us in the comments.",
           "Which story should we tell next? Tell us in the comments."]


def ig_caption(ep: dict, title: str) -> str:
    """Instagram Reel caption (rules as of Dec 2025: the Reel carries the hook, so line 1 is the one ask;
    search terms as plain words in the body; no link; at most 5 specific hashtags; AI use disclosed)."""
    clean = re.sub(r"\s*#\w+", "", title).strip()
    tags = [t for t in ep.get("tags", []) if t.lower() not in IG_SKIP]
    ask = IG_ASKS[sum(map(ord, clean)) % len(IG_ASKS)]
    topic = ep.get("ig_topic") or IG_TOPIC.get(ep.get("id", ""), "")
    body = f"{clean}\n\nThe true story of {topic}, explained in under a minute." if topic else clean
    tagset = []
    for t in tags[:3] + ["engineering", "history"]:
        h = "#" + re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", t.lower()))
        if len(h) > 2 and h not in tagset:
            tagset.append(h)
    return (f"{ask}\n\n{body}\n\nThe full documentary is on our YouTube channel, Origin & Flaw (link in bio).\n\n"
            f"Made with AI visuals and narration.\n\n{' '.join(tagset[:5])}")[:2100]


SUB_LINK = "https://www.youtube.com/@OriginAndFlaw?sub_confirmation=1"


def fb_caption(ep: dict, title: str) -> str:
    """Facebook Reel caption: links are clickable there, so it invites the viewer to the full film on YouTube and says
    what they get (owner, 4 Dec: every Facebook reel carries the YouTube invitation and its benefit)."""
    clean = re.sub(r"\s*#\w+", "", title).strip()
    topic = ep.get("ig_topic") or IG_TOPIC.get(ep.get("id", ""), "")
    ig = ig_caption(ep, title)
    tags = ig.rsplit("\n\n", 1)[-1]
    return (f"{clean}\n\n"
            f"This was the short version. The full documentary on {topic or 'this story'} is free on YouTube: "
            f"the whole story, the evidence and the flaw nobody talks about, explained in about ten minutes.\n"
            f"Watch and subscribe: {SUB_LINK}\n\n"
            "One invention, one hidden flaw, every week. Subscribe so you never miss the next one.\n\n"
            f"Made with AI visuals and narration.\n\n{tags}")[:2100]


def yt_client():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None, refresh_token=env("YT_REFRESH_TOKEN"), client_id=env("YT_CLIENT_ID"),
                        client_secret=env("YT_CLIENT_SECRET"), token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.upload",
                                "https://www.googleapis.com/auth/youtube.force-ssl"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def api_upload(yt, path, title, description, tags, cfg) -> str:
    from googleapiclient.http import MediaFileUpload
    up = cfg["upload"]
    body = {"snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:30],
                        "categoryId": up["category_id"], "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": up["privacy"], "selfDeclaredMadeForKids": up["made_for_kids"],
                       "containsSyntheticMedia": bool(up.get("ai_disclosure", True))}}
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(path), chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            log(f"upload {int(status.progress() * 100)}%")
    return resp["id"]


def real_chapters(description: str, out, base_url: str) -> str:
    """Swap the planned chapter list in the description for the times the render really produced
    (chapters.txt, from the narration), so YouTube's chapters land on the right words."""
    txt = None
    if (out / "chapters.txt").exists():
        txt = (out / "chapters.txt").read_text(encoding="utf-8")
    elif base_url:
        r = requests.get(base_url + "chapters.txt", timeout=30)
        txt = r.text if r.status_code == 200 else None
    if not txt:
        return description
    lines = description.splitlines()
    keep, skipping = [], False
    for ln in lines:
        if ln.strip() == "Chapters":
            keep.append(ln)
            keep.extend(txt.strip().splitlines())
            skipping = True
            continue
        if skipping and re.match(r"^\d+:\d\d ", ln):
            continue
        skipping = False
        keep.append(ln)
    return "\n".join(keep)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--base-url", default="", help="public folder URL of the files (mode make)")
    ap.add_argument("--short", default="", help="post only this extra Short (its id, e.g. b), mode make")
    a = ap.parse_args()
    cfg = load_config()
    ep, _ = load_episode(a.episode)
    out = OUT / a.episode
    mode = cfg["upload"]["mode"]
    if mode == "none":
        log("upload mode is none: files stay in the run's artifact")
        return
    if mode == "make":
        # one webhook call per video; the scenario uploads it and sets the thumbnail when one is given
        url = env("MAKE_WEBHOOK_URL")
        up = cfg["upload"]
        def have(name: str) -> bool:  # local render folder, else the published release
            if (out / name).exists():
                return True
            if not a.base_url:
                return False
            return requests.head(a.base_url + name, allow_redirects=True, timeout=30).status_code == 200
        if a.short:  # a day without a new episode: one extra Short, pointing at the episode it came from
            x = next(x for x in ep.get("extra_shorts", []) if x["id"] == a.short)
            calls = [{"kind": "short", "file": f"short_{a.short}_en.mp4", "title": x["title"], "thumb": "",
                      "description": f"{x['title']}\n\nFull documentary: \"{ep['title']}\" on @OriginAndFlaw\n\n"
                                     "#shorts #history #engineering"}]
        else:
            calls = []
        calls = calls or [{"kind": "long", "file": "long_upload.mp4" if have("long_upload.mp4") else "long.mp4",
                  "title": ep["title"], "description": real_chapters(ep["description"], out, a.base_url),
                  "thumb": "thumbnail.jpg"}]
        if not a.short and have("short_en.mp4"):
            calls.append({"kind": "short", "file": "short_en.mp4", "title": ep["short"]["title"], "thumb": "",
                          "description": f"{ep['short']['title']}\n\nFull documentary on the channel.\n\n"
                                         "#shorts #history #engineering"})
        missing = [c["file"] for c in calls if not have(c["file"])]
        if missing:  # never send Make a link to nothing: a 404 there switches the whole scenario off
            raise SystemExit(f"not ready, nothing posted: {', '.join(missing)} missing for {a.episode}")
        for c in calls:
            payload = {"episode": a.episode, "kind": c["kind"], "title": c["title"][:100],
                       "description": c["description"][:4900], "tags": ",".join(ep["tags"])[:480],
                       "video_url": a.base_url + c["file"],
                       "thumbnail_url": a.base_url + c["thumb"] if c["thumb"] else "",
                       "privacy": up["privacy"], "category_id": up["category_id"]}
            r = requests.post(url, json=payload, timeout=60)
            log(f"Make webhook ({c['kind']}) answered {r.status_code}")
            r.raise_for_status()
            ig = os.environ.get("MAKE_IG_WEBHOOK_URL", "")
            if c["kind"] == "short" and ig:  # the same Short as an Instagram Reel (@originandflaw); never fatal
                cap = ig_caption(ep, c["title"])
                try:
                    ri = requests.post(ig, json={**payload, "caption": cap[:2100], "fb_caption": fb_caption(ep, c["title"])}, timeout=60)
                    log(f"Instagram webhook answered {ri.status_code}")
                except requests.RequestException as e:
                    log(f"Instagram webhook failed (YouTube upload is unaffected): {e}")
        return
    yt = yt_client()
    vid = api_upload(yt, out / "long.mp4", ep["title"], ep["description"], ep["tags"], cfg)
    log(f"long video uploaded: https://youtu.be/{vid}")
    from googleapiclient.http import MediaFileUpload
    if (out / "thumbnail.jpg").exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(out / "thumbnail.jpg"))).execute()
        except Exception as e:
            log(f"thumbnail not set (channel may need phone verification): {e}")
    for lang, name in (("en", "English"), ("ar", "العربية")):
        srt = out / f"long_{lang}.srt"
        if srt.exists():
            yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": lang, "name": name}},
                                 media_body=MediaFileUpload(str(srt))).execute()
    short_desc = f"{ep['short']['title']}\n\nFull story: https://youtu.be/{vid}\n\n#shorts #history #engineering"
    sid = api_upload(yt, out / "short_en.mp4", ep["short"]["title"], short_desc, ep["tags"][:10], cfg)
    log(f"short uploaded: https://youtu.be/{sid}  (set its Related Video to the long one in Studio)")
    (out / "uploaded.json").write_text(json.dumps({"long": vid, "short": sid}), encoding="utf-8")


if __name__ == "__main__":
    main()
