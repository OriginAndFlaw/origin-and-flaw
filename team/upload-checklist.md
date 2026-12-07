# Proper upload checklist (owner's order, 30 Nov 2026: "proper uploading ellam follow cheyyoo")

Make uploads only the file, title, description, tags, thumbnail, category and privacy. Everything below is done
in YouTube Studio (built-in browser, the owner is signed in) right after each post. Nothing here is optional.

## Long video, same night
1. Details: Altered content = Yes; Made for kids = No; Category Education; Video language English and Title and
   description language English (the channel default is English since 30 Nov, so new uploads should already show it:
   check, do not assume).
2. English CC from the SCRIPT spelling: release `long_en.srt` if the release is from 28 Nov or later, else rebuild it
   with `oaf.subtitles.script_timed` (EP01/EP02 release srt files were whisper-spelled: "Potswally", "Haven Steel").
   Upload: Languages -> Upload manual -> With timing -> Continue, and put the file into the hidden
   `input[type=file]` (no native picker in the built-in browser: the page JS sets `files` with a DataTransfer and
   fires `change`). Open Edit subtitles, check the first lines are ours, Publish. Never upload a second English track.
3. Playlist: the series playlist is "Engineering Disasters Explained" (already exists; EP04 was in it on upload).
4. End screen: subscribe element + "best for viewer" video, last 20 s.
5. Pinned comment: one question to the viewer + the next episode's day. No links to outside sites.

## Shorts, every Short
6. Related video = its long episode (standing rule, 29 Nov). Also a pinned comment with ONE short question about the Short's story (owner, 4 Dec: every YouTube video, long or Short, carries a question comment). If the long one is not out yet, set it the night it is.
7. Same language/altered-content check as step 1.

## Not possible from this PC yet
- Extra audio tracks (audio_track_ar.m4a, audio_track_es.m4a): the built-in browser cannot hand a binary file to the
  page. Needs Claude in Chrome (file upload) or the owner. Arabic/Spanish viewers get auto-translated CC meanwhile.

## State on 30 Nov 2026
- EP03 Gimli: language English, English CC (script spelling) published.
- EP02 Roman concrete: language English (channel default set here), English CC rebuilt from the script, published.
- EP01 Hyatt: language English (US), English + Arabic CC and 7 title translations already existed (done by hand
  earlier); whether its English CC is the old whisper spelling is NOT checked yet.
- EP04 Teflon (posted 30 Nov 22:30): video + title language English set by hand (the channel default did NOT
  apply: both were "Select"), altered content Yes, English CC from the release srt published (230 cues, script
  spelling), in playlist, end screen subscribe + best-for-viewer (last 20 s), pinned comment with the 2 Dec teaser.
  Tags field was EMPTY (0/500) although Make is meant to send tags: check the Make scenario.
- Related video checked on all 8 Shorts up to 30 Nov: every one points to its own long episode.
- 1 Dec: EP01-EP03 all have end screens (subscribe + best-for-viewer, last 20 s) and pinned comments (already
  there). EP02 and EP03 were NOT in the series playlist: added. EP01's English (US) CC was the whisper text ("Haven
  Steel", "hanging by a threat", "At 5:07 in the evening" instead of 7:05): replaced with the script-spelled srt
  (205 cues) via Options -> Upload file -> With timing, published. EP01-EP04 now all match this checklist.
- Tags: the Make scenario's YouTube "Upload a Video" module had an EMPTY Tags field (advanced settings). Fixed 1 Dec:
  Tags mapped to split(1.tags; ,). Uploads from EP05 on should carry tags; check the first one.
- 2 Dec (nightly check, 22:58 Qatar): EP05 Antikythera long (HzM5dR35yKA, 10:24) + its Short (LkiNfQ0-otM) posted
  22:31 Qatar, morning extra Short "Why Modern Concrete Cracks So Fast" (2xnupRHhG14) at 05:01. Both Shorts reached
  Instagram (7 posts). Studio steps 1-7 for EP05 NOT done: the built-in browser was signed OUT of Google (YouTube
  sign-in page) and Instagram. Still to do: EP05 language/altered content, English CC, playlist, end screen, pinned
  comment, tags check (first upload after the Make tags fix), Related video on LkiNfQ0-otM and 2xnupRHhG14.
- 3 Dec (owner signed back in): EP05 HzM5dR35yKA done - language English, AI label Yes, in playlist, end screen,
  pinned comment (teaser for EP06, Thu 4 Dec), English CC from the release srt (218 cues, script spelling) published.
  TAGS ARRIVED from Make (235/500): the 1 Dec mapping fix works. Related video + language set on Shorts
  qTMyQ-MhGbA (Gimli b), 2xnupRHhG14 (Roman d), LkiNfQ0-otM (EP05 main), NvZosTgOD5s (Hyatt d). New Shorts still
  arrive with language "Select" and Related "None": the nightly check must keep doing both.
- 4 Dec (check at 12:00 Qatar, before tonight's 22:30 EP06 Tacoma): new Shorts since 3 Dec: Ii3_Ae6NdV8 "Why Every
  Engineer Studies This One Nut" (Hyatt extra, posted 4 Dec 00:23 Qatar - the 22:30 run started 2 h late on GitHub's
  schedule) and jRzC0PDHsuo "How a Fishing Line Put Teflon in Your Kitchen" (Teflon b, 06:36 Qatar, 1.5 h late).
  Instagram has 10 posts (3 new, all reached). Studio steps NOT done: the built-in browser is signed OUT of Google
  and Instagram again. Still to do: language + Related video on Ii3_Ae6NdV8 and jRzC0PDHsuo, and everything for
  tonight's EP06 long video and its Short.
- 4 Dec (nightly check, 22:50-23:10 Qatar): EP06 Tacoma long osT_hmi-9Ag (10:30) + its Short BFBGXvOHNDA (0:27)
  posted 22:31 Qatar, both public. Long: video + title language English set (both were "Select"), AI label Yes
  (already), added to "Engineering Disasters Explained", English CC from release long_en.srt (239 cues, script
  spelling, first line "In the summer of nineteen forty") published, end screen subscribe + best-for-viewer (last 20 s).
  Tags arrived (259/500). Short BFBGXvOHNDA: language English, Related video = osT_hmi-9Ag. Ii3_Ae6NdV8 and
  jRzC0PDHsuo were already done (English, Related = their long episodes). NOT done: pinned question comments on
  osT_hmi-9Ag and BFBGXvOHNDA - the watch page's comment section never loads while the Browser pane is hidden
  (scheduled run, no window). Instagram 13 posts (Tacoma reel reached; no comments, no DMs); Facebook page Tacoma
  reel posted 22:31, no viewer comments. Analytics: 19 subscribers, 28.3 watch hours in the last 28 days.

- 7 Dec (nightly check, 23:26 Qatar): Short hK-c8MrfiE8 "Why This Ancient Gear Has 223 Teeth" (EP05 extra, 0:57) posted
  22:45 Qatar (publish run started 22:44, not 22:30); morning Short E3SO3rVIBtY (Tacoma b, 0:37) at 05:01. Both public.
  Instagram 19 posts (all reached, 0 comments on the latest 7); Facebook has tonight's reel. Studio steps NOT done: the
  built-in browser is signed OUT of Google, Instagram and Facebook. To check/do: language, altered content, Related
  video and question comment on hK-c8MrfiE8, E3SO3rVIBtY, s2k0qaMrFak, jkbKyH99QA0, lCAMPh-R6BA, wWUXHnS93yE (no
  record here of 5-6 Dec work); question comments on osT_hmi-9Ag and BFBGXvOHNDA. DMs and Facebook comments not read.

- [ ] AI review (free, never costs money): `python -X utf8 -m oaf.review --episode <ep> --file <long.mp4> --kind long` and the same with `--kind short` for every Short. FIX = do not schedule; fix and render again. A PASS is a second opinion, not a replacement for the contact-sheet and listening checks.
