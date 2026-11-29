# Origin & Flaw chain of command (owner's order, 29 Nov 2026)

Every area has a worker agent and a senior agent above it. Above them sit an assistant manager per department, one
manager, one CEO, and the supreme commander (Claude, main session). Nothing moves up a level without the level below
signing it, and nothing ships without the CEO's GO and the commander's final check.

## Levels and what each one does
| Level | Who | Job | Output |
|---|---|---|---|
| 1 Worker | one agent per area (table below) | does the work from its brief | the work + a 5-line note |
| 2 Senior | one agent per area | checks the worker against its brief and the facts; fixes small faults itself, sends big ones back once | PASS / FIX (list) |
| 3 Assistant manager | one per department | checks that the areas in the department fit together (script vs pictures vs voice vs packaging) | department sign-off |
| 4 Manager | team/manager.md | runs the episode schedule, checks every department sign-off against the playbook and the weekly targets | episode READY / NOT READY |
| 5 CEO | team/ceo.md | strategy: topic line-up, growth numbers, money and credits, risk; GO or STOP per episode and per change | GO / STOP + one reason |
| 6 Supreme commander | Claude (main session) | sets the order, reads every report, settles conflicts, does the final check, ships | release |

## Departments and areas
| Department (assistant manager) | Areas (worker -> senior) |
|---|---|
| Story | topic scout, search analyst, researcher -> fact-checker, audience psychologist, scriptwriter -> plain-language editor, Spanish writer |
| Picture | stills (Flow), clips (Flow), thumbnails -> picture and sync reviewer |
| Sound and edit | narration (code), music, render, subtitles -> timing checker |
| Growth and publishing | algorithm analyst, virality + watch hours, SEO/titles, Shorts links, publish monitor -> agent auditor |

## Rules
- Every report is short: workers 5 lines + file, seniors and managers under 300 words. Owner watches usage.
- A senior may send work back only once; after that it goes up with both views and the level above decides.
- The CEO reads the weekly numbers (team/reports/algorithm-growth-*.md targets) every Monday and moves topics, not cadence.
- Facts: a claim without 2 sources is cut at any level. Money or credits: CEO GO first, owner's OK for anything new.

## Performance: replace what does not deliver (owner, 29 Nov 2026)
- Every agent's output gets a score from the level above: 2 = PASS first time, 1 = PASS after one FIX, 0 = FAIL.
  Scores go into team/reports/scoreboard.md (date, episode, seat, score, reason).
- A seat that scores 0 twice in a row, or averages under 1.2 over its last 5 jobs, is "fired": its brief is rewritten
  by the commander (stricter checklist, better sources, examples of good output) and the next job runs with the new
  brief. The old brief is kept in team/retired/ for comparison. If the new brief also fails twice, split the seat in two.
- Every agent runs on the strongest model available (the commander's own); never a cheaper model for a seat that
  writes facts, scripts, titles or thumbnails.

## Skills each seat must use (load with the Skill tool before working)
| Seat | Skills |
|---|---|
| Topic scout, search analyst | yt-viral, yt-seo, yt-plan, anthropic-skills:deep-research |
| Researcher, fact-checker | anthropic-skills:deep-research |
| Audience psychologist, scriptwriter | yt-script, yt-retention, yt-chapters |
| Plain-language editor | humanize-kit:humanize, ig-human (de-slop check only) |
| Thumbnails, titles, packaging | yt-package, yt-seo |
| Shorts | yt-shorts, ig-reel (hook formulas) |
| Algorithm analyst, growth, CEO | yt-audit, yt-retention, yt-plan |
| Picture reviewer, timing checker | earshot (sound and sync), media-use |
| Comments and community | yt-comment |
