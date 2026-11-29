# Thumbnail seat: spec + per-episode variants (29 Nov 2026)

## What the research says (short)
- YouTube Test & Compare picks winners on **watch time share**, not CTR. A thumbnail that over-promises loses even if it gets clicks. Up to 3 variants. The more they differ, the faster a test finishes. Run each test about 2 weeks. ([YouTube Help](https://support.google.com/youtube/answer/13861714))
- Large studies find faces give little edge. Eden looked at 507k videos and found breakout thumbnails "look almost identical" to flops: the **idea** wins, styling comes second. vidIQ found most breakout thumbnails carry **3 words or fewer**, and that high contrast alone does not separate them. ([Eden](https://eden.so/blog/what-makes-a-good-youtube-thumbnail/), [vidIQ](https://vidiq.com/research/youtube-thumbnail-study/), [SEJ on faces](https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/))
- Paddy Galloway puts it at about 80-90% "psychology of the click" and keeps thumbnails simple enough to read mid-scroll. ([Colin & Samir](https://www.colinandsamir.com/resources/the-new-rules-of-youtube-from-paddy-galloway))
- Niche pattern (from looking at Real Engineering, Wendover, Plainly Difficult, Fall of Civilizations, Practical Engineering): **one object, big, lit against a plain field**. Disaster channels use the moment just before or just after the failure. Engineering channels use a clean cutaway or diagram. History channels use a single monument in mood light. Few use faces. When text appears it is short and reads like a claim or a number.

## The spec (build into `oaf/cards.py`)
**Composition**
- One hero subject covering **45-60% of the frame**, its centre at the **right third** (x around 62-70%). Text sits on the left 40%, which must be kept empty in the picture prompt ("negative space on the left").
- Fill the frame: no tiny planes in a big sky. Crop in until the subject breaks the edge.
- Keep the **bottom-right 22% x 18%** (timestamp) and the top-right corner (hover icons) free of text and key detail.

**Picture types that work without a face**: an object close-up (the failed part), a before/after split, a clean 3D cutaway or diagram (teal ground, one amber highlight), a "moment before" wide shot, and a silhouette or gloved hand for human scale.
- A red circle or arrow is **allowed only around something that is really in the frame and in the video**. Use one at most. Never circle a made-up crack.

**Colour**
- Many viewers use dark mode, so our dark-on-dark look disappears there. Lift the background to **mid teal (#1F4E56 to #2A6670)**, never black. Give the hero an **amber rim light** so it separates from the ground.
- Text: cream #F4EBDD with a 1-2 word **amber (#E8A848) accent**, or black text on a solid amber box. Text gets a 10 px dark stroke plus a soft shadow.
- Keep each thumbnail to two main colours plus one accent. A warm hero on a cool ground is the contrast we use.

**Text**
- **Max 3 words**, no full stops. It must not repeat the title; it adds to it.
- Font: **Anton** (Google Fonts, OFL). Fallback Archivo Black. Drop Georgia: serifs smear at mobile size.
- Size: cap height **≥ 13% of the frame height** (≥ 95 px at 720p; Anton at about 150 px). At 168x94 that is about 12 px tall, the smallest that reads.
- Placement: left, vertically centred or top-left. Two lines at most.
- **QA gate**: downscale to 168x94 and to 320x180 and look at both on a white and on a #0F0F0F ground. If the subject cannot be named in 1 second, fail it.

**Avoid**
- Promises the video does not keep: explosions, fake death tolls, "BANNED", invented wreckage.
- AI faces and crowds, and the glossy plastic "AI render" look. Ask for "35mm documentary photograph, natural imperfections".
- Clutter: more than one subject, arrows and circles together, logos.
- Tiny or serif text, text in the timestamp corner, and baked-in text from the image model (always "no text").
- Every thumbnail looking the same. Ours all read as one dark amber block, so on the home feed nothing changes.

**3 A/B recipes (every episode)**
- **A: Object** — the failed or key object in macro, filling the right 60%, with a claim word.
- **B: Contrast** — a before/after or two-state split (left vs right, with a thin amber divider), with a number or short claim. Text goes on the split, not over a subject.
- **C: Scene** — a wide "moment" shot (scale, place, the people as silhouettes), with no text or one word. It tests whether text helps at all.

Prompt suffix for all: `16:9, photorealistic 35mm documentary photograph, dark teal background lifted to mid-tone, warm amber rim light on the subject, clean empty negative space on the left third, no text, no letters, no logos, no recognisable faces`.

## Per-episode variants
Words = overlay. L = layout (hero right / text left unless stated).

**EP01 Hyatt walkway** (114 dead, 1981; a rod change doubled the load on one nut)
- A: "Macro of a single steel hex nut and washer pulled through the bottom flange of a deformed box beam, threaded rod hanging below." Words: **ONE NUT**. L: nut at the right third, huge.
- B: "Split diagram on teal: left, one continuous rod through two box beams; right, two offset rods, the upper beam's nut glowing amber under strain." Words: **ONE CHANGE**. L: words across the top, the split below.
- C: "Wide low-angle view of a tall hotel atrium with three suspended walkways hanging on thin rods, empty and silent, evening light." Words: **114**. L: number in the left void.

**EP02 Roman concrete** (lime clasts self-heal cracks)
- A: "Macro of grey Roman concrete with a thin crack filled by white crystal calcite growing from a bright lime fragment." Words: **IT HEALS**.
- B: "Split: left, a modern concrete pillar cracked and rust-stained; right, a 2,000-year-old Roman harbour pier, intact, in sea spray." Words: **50 vs 2,000**.
- C: "Inside the Pantheon dome looking up, oculus light beam, coffers crisp." Words: **STILL STANDING**. L: oculus at the right third (shift the current crop).

**EP03 Gimli Glider** (767 out of fuel at 41,000 ft, unit error, landed on a disused runway)
- A: "Close-up of a dark airliner cockpit fuel gauge reading zero, warning lights amber." Words: **NO FUEL**.
- B: "Split: a fuel calculation on paper, kilograms vs pounds circled; right, a silent jet over prairie." Words: **KG ≠ LB**.
- C: "A large twin-engine jet, engines dark, gliding low toward an old runway with tiny figures and cars on it, dusk, jet filling half the frame." Words: **41,000 FT**. L: jet big, right.

**EP04 Teflon** (a gas cylinder that went "empty", sawn open, white powder; later used in the Manhattan Project)
- A: "A steel gas cylinder sawn open on a 1938 lab bench, white waxy powder spilling out, amber lamp." Words: **EMPTY TANK?**
- B: "Split: left, a modern non-stick frying pan, an egg sliding; right, 1940s industrial pipework and valve seals in a wartime plant." Words: **PAN ↔ BOMB**.
- C: "A white waxy flake on a gloved fingertip, the open cylinder blurred behind." Words: **ACCIDENT**.

**EP05 Antikythera** (bronze gears from a 1901 shipwreck find)
- A: "Corroded green bronze fragment, one precise gear wheel exposed, hard rim light." Words: **2,000 YEARS**. L: lump at the right, bigger than now, text not over it.
- B: "Split: left, the corroded lump; right, a clean bronze reconstruction of the gear train." Words: **A COMPUTER**.
- C: "Diver's lamp over a bronze lump on the seabed among amphorae, blue-green water." Words: **FROM THE SEA**.

**EP06 Tacoma Narrows** (1940, the deck twisted; one abandoned car stayed on it)
- A: "Suspension bridge deck **visibly twisted** 30 degrees, one 1930s car abandoned mid-span, grey water." Words: **IT TWISTED**. L: twist across the right 2/3.
- B: "Split: a calm flat bridge deck vs the same deck rippling in waves." Words: **42 MPH**.
- C: "Low view along a rippling road deck, a car tilted and empty, silhouette of a man walking away." Words: **THEY RODE IT**.

**EP07 Laufenburg** (two sea-level references 27 cm apart; correction applied the wrong way = 54 cm)
- A: "Two concrete bridge halves meeting over a green river, one end clearly higher, a visible step at the joint." Words: **54 CM**.
- B: "Split: left, the German bank; right, the Swiss bank; an amber level line on each, offset by a clear gap." Words: **+27 / −27**.
- C: "Close-up of a surveyor's level staff at the bridge joint, the gap between the two deck edges sharp." Words: **WRONG SIGN**.

**EP08 Sucralose** (told to "test" it, he heard "taste")
- A: "Gloved fingertip with white grains near the lips of a faceless figure cropped at the chin, lab flask behind." Words: **TEST → TASTE**.
- B: "Split: left, a tiny pinch of white crystals on a glass slide; right, a tall heap of sugar cubes, same lighting." Words: **600× SWEETER**.
- C: "1970s lab bench, a beaker of white powder, a note card with a pencilled underline, warm lamp." Words: **MISHEARD**.

## Current thumbnails: what is weak
No `thumbnail.jpg` exists in any `out/*` folder. I re-rendered EP01-06 from `cards.py` with their `episode.json` settings (EP07/08 have no stills yet). Check `oaf.monitor` to see whether YouTube still has auto-frames.
1. **EP04 "BOMB PAN" — weakest.** The hero is a featureless white slab that reads as a phone or tile, not a pan. Nothing in it says "bomb", and the words cover the object. A viewer cannot name it at 168 px.
2. **EP06**: the bridge is straight, so the one thing the story is about (the twist) is missing. It looks like any bridge.
3. **EP07** (planned scene 14): generic evening traffic, and "+27 → −27" has no meaning without the step.
4. **EP03**: the plane is about 10% of the frame and tiny at mobile size.
5. All of them: the same black-left gradient, Georgia serif and amber, so the set looks like one image repeated. The black ground vanishes in dark mode. Full stops waste width.
Best of the set: EP01 (a clear object, a short claim) and EP05 (a strong object, but the text overlaps it).

## Code changes for cards.py
Anton font file in `assets/fonts`; a mid-teal lift instead of the black gradient; hero kept in the right 60%; a no-text zone in the bottom-right; `thumbnail_variants()` writing `thumb_A/B/C.jpg`; and the 168x94 QA preview sheet.
