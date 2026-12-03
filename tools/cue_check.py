"""Cue check before recording or rendering an episode (owner's rule: every picture on time, none held too long).
    python tools/cue_check.py <episode-id> [max_words]
Lists every scene cue that is not found in the English script in order, and every stretch where one still would
cover more than `max_words` spoken words (default 30, about 11 s; owner 3 Dec: one picture must not stay long, it gets boring): those need another still. Exit 1 on any problem.
EP04 (28 Nov) held one still for 33 s and another for 31 s; Gemini's review caught it only after rendering."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())


def main() -> int:
    ep = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    folder = ROOT / "episodes" / ep
    d = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
    words = [w for w in (norm(x) for x in (folder / d["scripts"]["en"]).read_text(encoding="utf-8").split()) if w]
    problems, marks, last = [], [], -1
    prev = None
    for s in d["scenes"]:
        cue = s.get("cue")
        after_clip, prev = prev is not None and prev["tool"] == "flow" and prev.get("cue"), s
        if not cue:
            # a still straight after a cued chapter clip continues that clip's words: it needs no cue of its own
            if s["tool"] != "flow" and not after_clip:
                problems.append(f"scene {s['n']}: no cue")
            continue
        want = [w for w in (norm(x) for x in cue.split()) if w]
        i = next((i for i in range(last + 1, len(words)) if words[i:i + len(want)] == want), None)
        if i is None:
            problems.append(f"scene {s['n']}: cue not found after the previous one: {cue!r}")
            continue
        marks.append((s["n"], i))
        last = i
    marks.append(("end", len(words)))
    for (n, i), (_, j) in zip(marks, marks[1:]):
        if j - i > limit:
            problems.append(f"scene {n}: one still for {j - i} words (~{(j - i) / 2.6:.0f} s) from "
                            f"\"{' '.join(words[i:i + 8])}...\"")
    for p in problems:
        print(p)
    print(f"{len(marks) - 1} cues checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
