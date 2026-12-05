"""Narration: edge-tts (free, no key) or Google Cloud TTS Chirp 3 HD. Then auto-editor tightens pauses."""
from __future__ import annotations

import asyncio
import base64
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import requests

from .common import env, log, run


def clean_for_speech(text: str) -> str:
    """Strip anything a voice should not read: markdown, brackets, stage notes."""
    text = re.sub(r"\[[^\]]*\]", "", text)
    text = re.sub(r"[*_#>`|]", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


async def _edge(text: str, voice: str, rate: str, out: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def _chirp_key() -> str:
    """Service-account JSON for Cloud TTS: GOOGLE_TTS_KEY_JSON (cloud), else ~/.flow-mcp/google-tts-key.json (this PC,
    put there by the owner; 29 Nov 2026, paid from the GCP free-trial credit)."""
    k = env("GOOGLE_TTS_KEY_JSON")
    if k:
        return k
    f = Path.home() / ".flow-mcp" / "google-tts-key.json"
    return f.read_text(encoding="utf-8-sig") if f.exists() else ""


# Owner 5 Dec 2026: the voice bill must stay at 0. Cloud TTS gives ~1,000,000 Chirp 3 HD characters a month free per
# billing account, shared with The Time's Shadow (its own cap: 800,000). This channel may use 180,000 (~7 full
# episodes); past that, the month's remaining takes are read by edge-tts (free). The count lives in the repo
# (budget/chirp-YYYY-MM.txt) so GitHub renders and local renders add up in one place.
CHIRP_MONTH_CAP = 180_000
_LEDGER_DIR = Path(__file__).resolve().parent.parent / "budget"


def _chirp_ledger() -> Path:
    import time
    return _LEDGER_DIR / f"chirp-{time.strftime('%Y-%m', time.gmtime())}.txt"


def chirp_used() -> int:
    try:
        return int(_chirp_ledger().read_text().strip() or 0)
    except (OSError, ValueError):
        return 0


def _chirp_add(n: int) -> None:
    _LEDGER_DIR.mkdir(exist_ok=True)
    _chirp_ledger().write_text(str(chirp_used() + n))


def _chirp(text: str, voice: str, rate: float, out: Path) -> None:
    """Google Cloud TTS REST with a service-account key (GOOGLE_TTS_KEY_JSON). Chunks at ~4,500 bytes."""
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request

    info = json.loads(_chirp_key())
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"])
    creds.refresh(Request())
    lang = "-".join(voice.split("-")[:2])
    chunks, cur = [], ""
    for para in text.split("\n"):
        if len((cur + "\n" + para).encode()) > 4500 and cur:
            chunks.append(cur)
            cur = para
        else:
            cur = (cur + "\n" + para).strip()
    if cur:
        chunks.append(cur)
    parts = []
    for i, chunk in enumerate(chunks):
        r = requests.post(
            "https://texttospeech.googleapis.com/v1/text:synthesize",
            headers={"Authorization": f"Bearer {creds.token}"},
            json={"input": {"text": chunk},
                  "voice": {"languageCode": lang, "name": voice},
                  "audioConfig": {"audioEncoding": "LINEAR16", "speakingRate": rate, "sampleRateHertz": 24000}},
            timeout=300)
        r.raise_for_status()
        part = out.with_name(f"{out.stem}_part{i}.wav")
        part.write_bytes(base64.b64decode(r.json()["audioContent"]))
        parts.append(part)
    lst = out.with_name(out.stem + "_parts.txt")
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), str(out)])


class GeminiQuota(Exception):
    pass


def _gemini_key() -> str:
    k = env("GEMINI_API_KEY")
    if k:
        return k.strip()
    # Origin & Flaw has its own key from another Google account (29 Nov 2026): the shared key also runs The Time's
    # Shadow and its free daily limit ran out. The shared key is only a fallback while the own key is missing.
    for name in ("gemini-key-oaf", "gemini-key"):
        f = Path.home() / ".flow-mcp" / name
        if f.exists() and f.read_text(encoding="utf-8").strip():
            return f.read_text(encoding="utf-8").strip()
    return ""


def _chunks(text: str, limit: int = 1500) -> list[str]:
    """Split at paragraph (then sentence) ends so each request stays a natural read."""
    out, cur = [], ""
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        pieces = [para] if len(para) <= limit else re.split(r"(?<=[.!?।؟])\s+", para)
        for piece in pieces:
            if cur and len(cur) + len(piece) + 2 > limit:
                out.append(cur)
                cur = ""
            cur = f"{cur}\n\n{piece}" if cur else piece
    if cur:
        out.append(cur)
    return out


def median_pitch(path: Path) -> float:
    """Median speaking pitch (Hz) by autocorrelation over voiced 40 ms frames; 0 when nothing is voiced."""
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    sr, win, out = 16000, 640, []
    for i in range(0, len(x) - win, win):
        seg = x[i:i + win] - x[i:i + win].mean()
        if np.sqrt((seg ** 2).mean()) < 0.02:
            continue
        c = np.correlate(seg, seg, "full")[win - 1:]
        k = sr // 300 + int(np.argmax(c[sr // 300:sr // 70]))
        if c[k] > 0.3 * c[0]:
            out.append(sr / k)
    return float(np.median(out)) if out else 0.0


_LISTENER = None


def heard_ratio(audio: Path, text: str) -> float:
    """Share of `text`'s words that a speech listener hears, in order (difflib matching blocks)."""
    global _LISTENER
    import difflib
    import numpy as np
    from faster_whisper import WhisperModel
    if _LISTENER is None:
        _LISTENER = WhisperModel("base", device="cpu", compute_type="int8")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    segs, _ = _LISTENER.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, beam_size=1)
    norm = lambda s: [w for w in re.sub(r"[^\w\s]", " ", s.lower()).split() if w]
    want, got = norm(text), norm(" ".join(s.text for s in segs))
    if not want:
        return 1.0
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(want)


def _gemini(text: str, voice: str, style: str, model: str, out_wav: Path) -> None:
    """Google AI Studio text-to-speech, read in chunks and joined with short pauses. Raises GeminiQuota
    when the free daily limit is used up (the caller then reads the whole thing with edge-tts)."""
    key = _gemini_key()
    if not key:
        raise GeminiQuota("no Gemini key")
    parts = []
    pitches: list[float] = []
    for i, chunk in enumerate(_chunks(text)):
        words = len(chunk.split())
        for attempt in range(8):
            prompt = f"Read {style}:\n\n{chunk}" if style and attempt < 2 else chunk
            try:
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                  headers={"content-type": "application/json", "x-goog-api-key": key}, timeout=300,
                                  json={"contents": [{"parts": [{"text": prompt}]}],
                                        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                                            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})
            except requests.exceptions.RequestException as e:  # EP06 ES (29 Nov): connection reset mid-reply
                log(f"Gemini take {i}: network error ({str(e)[:60]}): asking again")
                time.sleep(10)
                continue
            if r.status_code == 429 or "quota" in r.text[:500].lower():
                raise GeminiQuota(r.text[:200])
            if r.status_code >= 500:
                continue
            r.raise_for_status()
            cand = (r.json().get("candidates") or [{}])[0]
            inline = next((p["inlineData"] for p in cand.get("content", {}).get("parts", []) if "inlineData" in p), None)
            if inline is None:  # EP05 (29 Nov): a reply with no audio at all (finishReason only): ask again
                log(f"Gemini take {i} came back with no audio ({cand.get('finishReason')}): asking again")
                if attempt == 7:
                    raise RuntimeError(f"Gemini gave no audio for chunk {i} five times ({cand.get('finishReason')})")
                continue
            rate = int(re.search(r"rate=(\d+)", inline.get("mimeType", "")).group(1)) if "rate=" in inline.get("mimeType", "") else 24000
            raw = out_wav.with_name(f"{out_wav.stem}_g{i:02d}.pcm")
            raw.write_bytes(base64.b64decode(inline["data"]))
            part = out_wav.with_name(f"{out_wav.stem}_g{i:02d}.wav")
            run(["ffmpeg", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", str(raw), "-ar", "48000",
                 "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad=pad_dur=0.45", "-ar", "48000", str(part)])
            # each chunk levelled on its own: EP04's chunks differed by up to 3 dB, which a listener (and Gemini's
            # review) heard as a different narrator at every join. Chunks are 6,000 characters (was 2,400): fewer joins.
            secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(part)], capture_output=True, text=True).stdout or 0)
            if secs >= words / 0.9:  # far longer than any natural read = the model rambled: ask again
                log(f"Gemini take {i} is {secs:.0f}s for {words} words: asking again")
                continue
            # The take must say THIS chunk's words: EP05 (28 Nov) had a chunk that repeated earlier lines and skipped a
            # whole section (eclipse dials, "Who built it?"), so chapters and pictures ran against the wrong words.
            said = heard_ratio(part, chunk)
            if said < 0.85:
                log(f"Gemini take {i} says only {said:.0%} of its text: asking again")
                if attempt == 7:
                    raise RuntimeError(f"Gemini chunk {i} never read its own text ({said:.0%})")
                continue
            # The same prebuilt voice can come back as a different-sounding narrator in one chunk (EP04, 28 Nov:
            # 2:40-5:20 at ~150 Hz against ~98 Hz elsewhere; the viewer hears two narrators). Every chunk must sit
            # within 7% of the chunks accepted so far, or it is read again. 29 Nov: a 6,000-character chunk drifted INSIDE
            # itself (EP04 6:00-7:30 at ~88 Hz and 3-4 dB quieter against ~100 Hz before; the review heard "a different
            # voice" again), so chunks are 1,500 characters (~1.5 min, little room to drift) and the check is 7%.
            p = median_pitch(part)
            ref_pitch = sorted(pitches)[len(pitches) // 2] if pitches else 0.0
            if not ref_pitch or not p or abs(p - ref_pitch) <= 0.07 * ref_pitch:
                pitches.append(p)
                parts.append(part)
                break
            if attempt == 7:
                raise RuntimeError(f"Gemini chunk {i} keeps coming back in another voice ({p:.0f} Hz vs {ref_pitch:.0f} Hz)")
            log(f"Gemini take {i} sounds like another narrator ({p:.0f} Hz vs {ref_pitch:.0f} Hz): asking again")
        else:
            raise RuntimeError(f"Gemini could not read chunk {i}")
    lst = out_wav.with_name(out_wav.stem + "_g.txt")
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out_wav)])


def trim_silence(src: Path, dst: Path, tool: str = "ffmpeg") -> Path:
    """Shorten every pause longer than 0.6 s to 0.35 s. Default is ffmpeg silenceremove: auto-editor 2x
    (tested 2026-11-25) squeezed the opening words and inserted 4 s gaps, so it is opt-in only."""
    if tool == "auto-editor" and shutil.which("auto-editor"):
        p = subprocess.run(["auto-editor", str(src), "--edit", "audio:threshold=0.03", "--margin", "0.25s",
                            "--no-open", "-o", str(dst)], capture_output=True, text=True)
        if p.returncode == 0 and dst.exists():
            return dst
        log("auto-editor failed, using ffmpeg silenceremove")
    run(["ffmpeg", "-y", "-i", str(src), "-af",
         "silenceremove=stop_periods=-1:stop_duration=0.6:stop_silence=0.35:stop_threshold=-45dB", str(dst)])
    return dst


# Pre-recorded narration: render sets PREREC to episodes/<ep>/voice. A Gemini take made on the PC (where the key
# lives) is saved there as <hash>.m4a when OAF_SAVE_VOICE=1, committed, and reused by the cloud render.
PREREC: Path | None = None


def _take_id(text: str, lang: str, vc: dict) -> str:
    import hashlib
    g = vc.get("gemini", {})
    sig = f"{lang}|{g.get('voices', {}).get(lang, g.get('voice'))}|{g.get('style')}|{text}"
    return hashlib.sha1(sig.encode("utf-8")).hexdigest()[:16]


def narrate(text: str, lang: str, cfg: dict, out_wav: Path) -> Path:
    """Speak `text` in `lang` ("en"/"ar"); returns a 48 kHz mono WAV, loudness-levelled."""
    import os
    text = clean_for_speech(text)
    vc = cfg["voice"]
    # Words the voice gets wrong are respelled for speech only (config voice.pronounce, whole words, English):
    # EP02 said "kills" for kilns, "Potalana" for pozzolana, "Aston" for Aspdin (viewer review 27 Nov).
    if lang == "en":
        import re as _re
        for word, say in (vc.get("pronounce") or {}).items():
            text = _re.sub(rf"{_re.escape(word)}", say, text, flags=_re.I)
    take = PREREC / f"{_take_id(text, lang, vc)}.m4a" if PREREC else None
    if take and take.exists() and vc["engine"] in ("gemini", "chirp"):  # a take recorded earlier (e.g. on the Cloud credit before it expires) costs nothing to reuse
        log(f"using the pre-recorded {lang} narration {take.name}")
        run(["ffmpeg", "-y", "-i", str(take), "-ac", "1", "-ar", "48000", str(out_wav)])
        return out_wav
    raw = out_wav.with_name(out_wav.stem + "_raw")
    engine = vc["engine"]
    if engine == "chirp" and not _chirp_key():
        log("chirp chosen but no Cloud TTS key (GOOGLE_TTS_KEY_JSON or ~/.flow-mcp/google-tts-key.json): using edge-tts")
        engine = "edge"
    if engine == "gemini":
        g = vc["gemini"]
        try:
            raw = raw.with_suffix(".wav")
            _gemini(text, g.get("voices", {}).get(lang, g["voice"]), g.get("style", ""), g["model"], raw)
        except (GeminiQuota, RuntimeError) as e:
            # 29 Nov 2026: Gemini stays the narrator (same voice as every episode so far, more expressive); when it
            # cannot finish a take, Chirp 3 HD Charon (same voice family, ~96 Hz like Gemini's ~95-100) reads the WHOLE
            # take, so one episode never mixes two engines. edge-tts only when there is no Cloud TTS key either.
            engine = "chirp" if _chirp_key() and lang in vc.get("chirp", {}) else "edge"
            log(f"Gemini voice not available ({str(e)[:80]}): reading {lang} with {engine}")
    if engine == "chirp" and chirp_used() + len(text) > CHIRP_MONTH_CAP:
        log(f"Chirp monthly cap: {chirp_used()} of {CHIRP_MONTH_CAP} characters used this month: reading {lang} with edge-tts so the card is never billed")
        engine = "edge"
    if engine == "chirp":
        raw = raw.with_suffix(".wav")
        _chirp(text, vc["chirp"][lang], vc["chirp"]["speaking_rate"], raw)
        _chirp_add(len(text))
    elif engine == "edge":
        raw = raw.with_suffix(".mp3")
        asyncio.run(_edge(text, vc["edge"][lang], vc["edge"]["rate"], raw))
    wav = out_wav.with_name(out_wav.stem + "_full.wav")
    run(["ffmpeg", "-y", "-i", str(raw), "-ac", "1", "-ar", "48000", str(wav)])
    if vc.get("trim_silence"):
        wav = trim_silence(wav, out_wav.with_name(out_wav.stem + "_tight.wav"), vc.get("trim_tool", "ffmpeg"))
    run(["ffmpeg", "-y", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1",
         str(out_wav)])
    if take and engine in ("gemini", "chirp") and os.environ.get("OAF_SAVE_VOICE") == "1":
        take.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-i", str(out_wav), "-c:a", "aac", "-b:a", "128k", str(take)])
        log(f"saved {lang} narration as {take}")
    return out_wav
