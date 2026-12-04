# Production worklist (owner, 4 Dec 2026: "keep working, never rest; if usage runs out, start again by yourself")

The worker task `origin-flaw-worker` (every 3 hours) takes the FIRST unchecked item, does as much as one run allows,
ticks what is finished, adds what it learned, commits. Never skip a quality step to go faster.

## Owner's standing words (4 Dec 2026, before leaving)
- Keep making new videos without stopping.
- Pick stories almost nobody has covered (scout seat: check YouTube for existing videos on the topic first).
- No "typical AI style": no generic AI-looking faces or glossy stock look, no robotic script phrases
  ("In a world where...", "Let's dive in", "fascinating", "delve"), no repeated sentence rhythms. Real, specific,
  human narration; pictures that match the exact words.
- Perfection: every still, every render, every Short is checked on a contact sheet before it is scheduled.

## Queue status (update every run)
- Scheduled to 10 Dec 22:30 (evening) and 10 Dec 05:00 (morning). Keep at least 5 days ahead.

## Items
- [ ] EP08 Sucralose stills: 74 Flow images queued 4 Dec (jobs 698da2b0, 230378cd, folders
      flow-mcp-out/OriginAndFlaw-EP08-stills-0/-1, scene numbers in team/state/ep08_ns0.json and ep08_ns1.json = the order of
      scenes without stock and without images in episodes/ep08-sucralose/episode.json). Check EVERY image on a numbered
      contact sheet (wrong tiles from the account: ID cards, certificates, personal photos -> delete at once, redo).
      Copy good ones to episodes/ep08-sucralose/images/NN.jpeg. Hook scenes 1-4 have no clips: stills are fine.
- [ ] EP08 render: queue/next.txt "ep08-sucralose no long,arabic,dubs,short,thumb <ts>". Check qa.txt, contact sheet of
      the long video every 8 s, hand-pick ~10 matching pictures for the main Short (episode.json short.scenes) and
      re-render the Short; Short must end "The full story is on YouTube. Search Origin and Flaw."
- [ ] Schedule EP08 long for the next free evening after 10 Dec in queue/publish.txt.
- [ ] EP08 extra Shorts b/c/d (pattern: EP06/EP07 extra_shorts, ~90-110 words, facts only from the script,
      10 hand-picked scenes each, last line as above). Render "extra", contact-sheet, schedule morning/evening slots.
- [ ] EP09 onward: run the team (team/TEAM.md) - scout, researcher, fact-checker, psychologist, script, plain
      language, Spanish - then stills (Pixabay first via tools/stock.py, Flow for the rest), cue_check limit 30,
      render, review, schedule. One new long episode a week minimum.
- [ ] Growth: Reddit drafts for the owner (memory reddit-coach), honest only. No bots, no fake engagement.
