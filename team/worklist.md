# Production worklist (owner, 4 Dec 2026: "keep working, never rest; if usage runs out, start again by yourself")

The worker task `origin-flaw-worker` (every 3 hours) takes the FIRST unchecked item, does as much as one run allows,
ticks what is finished, adds what it learned, commits. Never skip a quality step to go faster.

## Needs the owner
- 4 Dec ~16:00: the Flow Chrome window (CDP 9333) is SIGNED OUT of Google (flow.google.com/about). All 74 EP08 still
  jobs failed with "Not signed in". The owner signs in to Flow in that Chrome window (npm run login in
  C:/Users/HP/flow-mcp if the window is closed). Then re-send the EP08 stills (scratch json ep08_g0/ep08_g1 or rebuild
  from team/state/ep08_ns0/ns1 + episode.json prompts) on the 8799 server.

## Owner's standing words (4 Dec 2026, before leaving)
- Keep making new videos without stopping.
- Pick stories almost nobody has covered (scout seat: check YouTube for existing videos on the topic first).
- No "typical AI style": no generic AI-looking faces or glossy stock look, no robotic script phrases
  ("In a world where...", "Let's dive in", "fascinating", "delve"), no repeated sentence rhythms. Real, specific,
  human narration; pictures that match the exact words.
- Perfection: every still, every render, every Short is checked on a contact sheet before it is scheduled.

## Queue status (update every run)
- Scheduled to 10 Dec 22:30 (evening) and 10 Dec 05:00 (morning). Keep at least 5 days ahead.

## Flow note (4 Dec 2026)
- Flow changed: the aspect ratio is a menu now. flow-mcp/src/flow.ts has the fix (pickAspect), built into dist, but
  the server on port 8787 is Claude's own process and runs the OLD code until the Claude app restarts (never kill it).
  Until then use a second server with the new code: in C:/Users/HP/flow-mcp run, in the background,
  `FLOW_MCP_PORT=8799 FLOW_MCP_HOME=C:/Users/HP/.flow-mcp-8799 node dist/studio.js` (token in that folder), and send
  image jobs with /api/generate {"project", "scenes":[{"prompt","type":"image","aspect_ratio":"16:9"}]}.
  Agent mode is broken; generate makes them one by one (~30 s each).

## Items
- [ ] EP08 Sucralose stills: 74 Flow images re-queued 4 Dec on the 8799 server (the first two batches failed on the
      aspect menu), folders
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
- [ ] WHILE FLOW IS BLOCKED: write EP09 (team seats: scout -> researcher -> fact-checker -> psychologist -> script ->
      plain language -> Spanish), stock picks on Pixabay; stills wait for Flow.
- [ ] EP09 onward: run the team (team/TEAM.md) - scout, researcher, fact-checker, psychologist, script, plain
      language, Spanish - then stills (Pixabay first via tools/stock.py, Flow for the rest), cue_check limit 30,
      render, review, schedule. One new long episode a week minimum.
- [ ] Growth: Reddit drafts for the owner (memory reddit-coach), honest only. No bots, no fake engagement.
