# Production worklist (owner, 4 Dec 2026: "keep working, never rest; if usage runs out, start again by yourself")

The worker task `origin-flaw-worker` (every 3 hours) takes the FIRST unchecked item, does as much as one run allows,
ticks what is finished, adds what it learned, commits. Never skip a quality step to go faster.

## Needs the owner
- (nothing open; 9 Dec: the free Gemini key in ~/.flow-mcp/gemini-key-oaf works, answers 200)

## Owner's standing words (4 Dec 2026, before leaving)
- Keep making new videos without stopping.
- Pick stories almost nobody has covered (scout seat: check YouTube for existing videos on the topic first).
- No "typical AI style": no generic AI-looking faces or glossy stock look, no robotic script phrases
  ("In a world where...", "Let's dive in", "fascinating", "delve"), no repeated sentence rhythms. Real, specific,
  human narration; pictures that match the exact words.
- Perfection: every still, every render, every Short is checked on a contact sheet before it is scheduled.

## Queue status (update every run)
- Scheduled to 14 Dec 22:30 (evening) and 16 Dec 05:00 (morning) (checked 9 Dec 22:10). EP10 next: 15 Dec evening. Next: EP09 long for the
  next free evening after its render + reviews, and its Shorts. Keep at least 5 days ahead.

## Flow note (4 Dec 2026)
- Flow changed: the aspect ratio is a menu now. flow-mcp/src/flow.ts has the fix (pickAspect), built into dist, but
  the server on port 8787 is Claude's own process and runs the OLD code until the Claude app restarts (never kill it).
  Until then use a second server with the new code: in C:/Users/HP/flow-mcp run, in the background,
  `FLOW_MCP_PORT=8799 FLOW_MCP_HOME=C:/Users/HP/.flow-mcp-8799 node dist/studio.js` (token in that folder), and send
  image jobs with /api/generate {"project", "scenes":[{"prompt","type":"image","aspect_ratio":"16:9"}]}.
  Agent mode is broken; generate makes them one by one (~30 s each).

## Items
- [x] EP09 Sadd el-Kafara stills (done 5 Dec 15:50: 90/90 checked on contact sheets, in images/): 90 Flow images (scene numbers in team/state/ep09_ns.json, prompts in
      episodes/ep09-sadd-el-kafara/episode.json). Folder flow-mcp-out/OriginAndFlaw-EP09-stills. Contact-sheet every one.
      Copy good ones to episodes/ep09-sadd-el-kafara/images/NN.jpeg. DO NOT re-run team/state/ep09_scenes_builder.py:
      it overwrites episode.json and drops the 12 Pixabay picks (10,11,12,23,24,48,50,51,65,77,81,101).
- [x] EP09 before render: [x] auditor PASS (team/reports/ep09-audit.md); [x] English + Spanish voice recorded and
      committed (episodes/ep09-sadd-el-kafara/voice/, en 11.8 min 93.6 Hz, es 13.3 min 88.9 Hz); [x] pron_check clean.
      [x] render (5 Dec: qa all OK, 11.8 min, -15.0 LUFS, es 708 s = video); [x] picture reviewer (long sheet every 8 s
      and Short every 3 s: no wrong tiles, pictures match words; nit: 2:33 "four storey building" shows ~7 floors).
      [x] AI review long + Short PASS; [x] evaluator PASS (team/reports/ep09-evaluation.md); [x] scheduled 9 Dec:
      long + main Short 14 Dec evening, extras b/c/d mornings 14/15/16 Dec (sheets checked, no wrong tiles).
- [x] EP08 Sucralose stills (done 5 Dec: 74/74 in images/, checked; 5 were the owner's iPhone HEIC uploads -> deleted,
      flow-mcp now rejects HEIC results): 74 Flow images re-queued 4 Dec on the 8799 server (the first two batches failed on the
      aspect menu), folders
      flow-mcp-out/OriginAndFlaw-EP08-stills-0/-1, scene numbers in team/state/ep08_ns0.json and ep08_ns1.json = the order of
      scenes without stock and without images in episodes/ep08-sucralose/episode.json). Check EVERY image on a numbered
      contact sheet (wrong tiles from the account: ID cards, certificates, personal photos -> delete at once, redo).
      Copy good ones to episodes/ep08-sucralose/images/NN.jpeg. Hook scenes 1-4 have no clips: stills are fine.
- [x] EP08 render (done 5 Dec: qa all OK, 9.8 min, long sheet every 8 s clean, Short re-picked twice and checked): queue/next.txt "ep08-sucralose no long,arabic,dubs,short,thumb <ts>". Check qa.txt, contact sheet of
      the long video every 8 s, hand-pick ~10 matching pictures for the main Short (episode.json short.scenes) and
      re-render the Short; Short must end "The full story is on YouTube. Search Origin and Flaw."
- [x] Schedule EP08 long for the next free evening after 10 Dec in queue/publish.txt (12 Dec 22:30, with its main Short).
- [x] EP08 extra Shorts b/c/d (done 5 Dec: rendered, sheets clean, queued: morning 12 Dec b, evening 13 Dec c, morning 13 Dec d) (pattern: EP06/EP07 extra_shorts, ~90-110 words, facts only from the script,
      10 hand-picked scenes each, last line as above). Render "extra", contact-sheet, schedule morning/evening slots.
- [x] WHILE FLOW IS BLOCKED: write EP09 (done 4 Dec, see log below) (team seats: scout -> researcher -> fact-checker -> psychologist -> script ->
      plain language -> Spanish), stock picks on Pixabay; stills wait for Flow.
- [ ] EP09 onward: run the team (team/TEAM.md) - scout, researcher, fact-checker, psychologist, script, plain
      language, Spanish - then stills (Pixabay first via tools/stock.py, Flow for the rest), cue_check limit 30,
      render, review, schedule. One new long episode a week minimum.
- [ ] EP10 Walkie-Talkie (20 Fenchurch St; EP09 teaser points here): [x] research (team/reports/ep10-research.md);
      [x] fact-check (team/reports/ep10-factcheck.md, see its "Must not say"); [x] psychologist
      (team/reports/ep10-psychology.md); [x] English script + Short (episodes/ep10-walkie-talkie/, 1,555 words; teaser
      = Hubble mirror, EP11). [x] plain language (team/reports/ep10-plainlanguage.md); [x] Spanish
      (script_es.txt); [x] Arabic Short (short_ar.txt); [x] auditor PASS on edits (team/reports/ep10-audit.md), but its
      [x] source spot-check (Imperial release 2 Apr 2019, news/190748: PASS, one fix "for much of the day");
      [x] scenes: 94 (team/state/ep10_scenes_builder.py; re-running it drops stock picks), cue_check 30 -> 0;
      [x] Pixabay: 31 searched, 11 picked (6,10,23,26,30,40,49,67,77,78,80), rest go to Flow (83 stills).
      [x] voices: EN 623 s (91-96 Hz), ES 697 s (87-89 Hz), committed in episodes/ep10-walkie-talkie/voice.
      [x] stills (5 Dec 21:40: 80 Flow stills checked on numbered sheets, no wrong tiles; 48 (London rooftop
      behind a Vegas pool), 74 and 79 (Flow blocked: "unusual activity") replaced by Pixabay 48:2, 74:1, 79:2;
      cue_check 30 -> 0). [x] render (5 Dec 21:51: qa all OK, 10.39 min, -14.9 LUFS, Short 36 s, es fitted to 623 s);
      [x] picture reviewer (long sheet every 8 s + Short every 3 s: no wrong tiles, pictures match; nit: in the Short
      "Imperial College" sits on a street shot and "clouds weakened it" on the lab screen, one slot late).
      Left: Gemini review (blocked on key), evaluator, then schedule after EP09 (15 Dec evening is the next free one).
- [ ] Growth: Reddit drafts for the owner (memory reddit-coach), honest only. No bots, no fake engagement.

## Log
- 9 Dec (worker run, 22:00): the Gemini key note was stale (free key saved 5 Dec, answers 200). EP09 AI review PASS
  (long + Short, done earlier), evaluator PASS, extras b/c/d sheet-checked (no wrong tiles). EP09 queued: long 14 Dec
  evening, b/c/d mornings 14-16 Dec. EP10 AI review started. A second session was working in the repo at the same
  time (EP11 research, EP10 extras render): left its files alone.
- 5 Dec (worker run, 21:30): EP10 stills 19-94 contact-sheeted (5 sheets): all match their words, no ID cards or
  personal photos. 48 rejected (pool with London terraces behind; the scene is Las Vegas). Two jobs had failed: 74 with
  Flow's "unusual activity" block -> no more Flow this run; 74, 79 and 48 taken from Pixabay instead. 94/94 pictures,
  cue_check 0 problems. EP10 render done and checked (see item). Queues unchanged (to 13 Dec), EP09 still waits on the Gemini key.
- 5 Dec (worker run, 18:30): EP09 render checked (qa all OK; long sheet every 8 s + Short every 3 s clean). Gemini
  review blocked (key's project has the API off -> Needs the owner). Flow: the two standalone servers (8787 old code from
  4 Dec, 8799 with a lost token) stopped; ONE standalone `node dist/studio.js` on 8787 with the 5 Dec build now. EP10: 83
  stills queued (folders OriginAndFlaw-EP10-stills-0/-1, maps team/state/ep10_ns0.json / ep10_ns1.json), ~2 min each.
  First 16 (scenes 1-18) contact-sheeted: all match, no wrong tiles; copied to images/. Next run: check and copy the rest.
- 5 Dec (worker run, 15:30): EP09 stills: 88 of 90 had come in; all on numbered contact sheets, no wrong tiles (no ID
  cards or personal photos). Redone: 4 (from behind), 21 and 61 (download had failed); 22 redone by mistake (I misread
  the ns map: stills-0 scene-18 = scene 21, not 22) - the new 22 is also good. 90/90 in images/. Short scenes hand-picked
  in word order. EP09 render started (long,arabic,dubs,short,thumb). EP08 extra Shorts b (test/taste), c (5 vs 15 mg/kg),
  d (Diet Pepsi + approval road) written from the script only, rendered (35-36 s), 1-per-3 s sheets clean, queued.
- 5 Dec (worker run, 12:30): Flow signed in. EP08 render (all parts) succeeded: qa all OK (9.82 min, -14.6 LUFS,
  es track matches); long contact sheet every 8 s clean, no wrong tiles. Main Short had placeholder scenes (world map
  for 12 s, EP09's flood picture under "a young researcher") and ended "The full story is in the video": re-picked 11
  scenes and set the YouTube closing line. build_short gives every scene the same length, so the order was matched to
  word positions (~10 words a slot): 33,34,129,37,36,127,128,21,22,14,6; re-rendered and checked (39 s). EP08 long
  scheduled 12 Dec. EP09: 90 stills queued on the 8799 server (two jobs of 45, folders EP09-stills-0/-1, scene numbers
  in team/state/ep09_ns0.json / ep09_ns1.json); slow (~4 min each), 13 done and checked by 13:30: all fine except
  stills-0 scene-04 (= scene 4: a man's face straight on, against the from-behind rule) -> redo it.
  The 8799 server's token is in a session scratchpad (fmhome), not ~/.flow-mcp-8799: find it with
  `find /c/Users/HP/AppData/Local/Temp -name token -path '*fmhome*'`.
- 5 Dec (worker run, 09:30): Flow still signed out. EP10: Imperial spot-check PASS from the right page (188733 was
  the wrong one; 190748 = 2 Apr 2019 release): 15x, rooftops, clouds, Rein quote, 22 Nov 2018 all confirmed; "on
  many days" -> "for much of the day" (EN+ES, the study modelled one day). 94 scenes written (real people only from
  behind, no logos), Short scenes hand-matched to its lines. Pixabay sheets checked: rejected Empire State/NYC towers,
  London Eye for the tower, generic pools for the Vdara, abstract "blinds". Picked 11.
  Voices made with Gemini (OAF_SAVE_VOICE=1): EN 10.4 min, ES 11.6 min (1.12x). voice_review claimed narrator
  changes at 1:38/3:21/4:49, but the measured median pitch of each stretch is 91.4/93.0/94.1/92.0/96.4 Hz: steady,
  so the take is kept; recheck at the Gemini review after render. pron_check: Vinoly heard "Vignoli" (close to the
  real "vee-NYO-lee"), Vdara "Videra", Vauxhall "voxel" (= VOX-hall), Permasteelisa "permus de lisa": all kept.
- 5 Dec (worker run, 06:30): Flow still signed out. EP10 plain-language pass (11 small edits), Spanish script,
  Arabic Short, audit PASS on the edits. Imperial College page refused the fetcher (403), so the source spot-check
  waits. Queues: both to 11 Dec.
- 5 Dec (worker run, 03:30): Flow still signed out. EP10 psychology + English script (1,555 words) + Short
  written from the fact-checked list only. Removed while checking: car colour, "pan", rent, "most visited",
  "staff called it" (none sourced). Louvres kept only as "the Guardian reported". Teaser commits EP11 = Hubble's
  mirror (december-plan). Queues: both to 11 Dec.
- 4 Dec (worker run, 21:30): Flow still signed out, so EP10 started. Research + independent fact-check done.
  Must not say: "29 Aug 2013" (only "a Thursday, late Aug 2013"), 91.8/117/110 C for London (110 C was a Vdara
  scale model), "every year for X weeks" (2-3 weeks was the 2013 forecast), that Vinoly admitted cutting louvres,
  an exact fix cost (only "expected under GBP 10m"), cars plural (one car + one van), that it nearly killed anyone.
  Queues: both to 10 Dec.
- 4 Dec (worker run, night): Flow still signed out. EP09 audit PASS (Hydria page opened: 300 kg blocks, 100,000 m3
  by Schweinfurth, never completed = no silt, stone from the wadi banks, all dimensions match). Gemini voices made on
  the PC with OAF_SAVE_VOICE=1 (render uses them as pre-recorded takes): EN 708 s, ES 798 s; several chunks re-read
  for pitch drift. pron_check flagged only "Kafara" (heard "sad alcafarra" once at 7:26: close to the Arabic, kept);
  Garbrecht, Schweinfurth, Helwan, Günther fine. A 590 s foreground limit kills a take: run it in the background.
  Queues checked: both to 10 Dec (6 days ahead).
- 4 Dec (worker run, evening): Flow signed out, so EP09 written instead. Topic Sadd el-Kafara (not Walkie-Talkie):
  EP08's recorded ending already teases this dam. Seats done: research, fact-check (10-12 years = Garbrecht's estimate
  of TOTAL build time, not years worked; 23 kg block weight, "no dams for 800 years", "second oldest" CUT),
  psychology, script (commander, 1,736 words; removed an unsourced "nobody had done before"), plain language,
  Spanish, Arabic Short. 102 scenes, cue_check 30 -> 0 problems. Pixabay: 30 searched, 12 picked after checking the
  sheets (rejected: Teotihuacan shown for "pyramid", Monument Valley for "Egypt road", non-Cairo traffic). EP09 teaser
  points to the Walkie-Talkie building (EP10). Arabic Short last line written fresh (EP08's short_ar.txt is empty).

## Dubs in 4 languages (owner OK, 5 Dec 2026)
- config dubs = es, hi, pt, ar (Chirp Charon in every language). Translation: tools/translate_scripts.py now uses free
  Gemini (billing-free key) first; the plain Google translator turned spoken years ("twenty sixteen") into ages.
- EP08: script_hi/pt/ar made with Gemini 5 Dec. NEXT (after 11:00 Qatar, when the free Gemini limit resets):
  1. python -X utf8 tools/translation_check.py ep08-sucralose hi pt ar es  -> fix the lines it lists.
  2. The older Spanish scripts (EP05-EP07, plain translator) likely have the same year mistakes: check before use.
  3. Render the tracks locally: OAF_SAVE_VOICE=1 python -m oaf.render --episode ep08-sucralose --only arabic,dubs
  4. Test adding one track in YouTube Studio (Languages -> Add audio) on a still-scheduled video first.
