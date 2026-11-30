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
3. Playlist: add to the series playlist (create "Origin & Flaw: engineering disasters" if none exists).
4. End screen: subscribe element + "best for viewer" video, last 20 s.
5. Pinned comment: one question to the viewer + the next episode's day. No links to outside sites.

## Shorts, every Short
6. Related video = its long episode (standing rule, 29 Nov). If the long one is not out yet, set it the night it is.
7. Same language/altered-content check as step 1.

## Not possible from this PC yet
- Extra audio tracks (audio_track_ar.m4a, audio_track_es.m4a): the built-in browser cannot hand a binary file to the
  page. Needs Claude in Chrome (file upload) or the owner. Arabic/Spanish viewers get auto-translated CC meanwhile.

## State on 30 Nov 2026
- EP03 Gimli: language English, English CC (script spelling) published.
- EP02 Roman concrete: language English (channel default set here), English CC rebuilt from the script, published.
- EP01 Hyatt: language English (US), English + Arabic CC and 7 title translations already existed (done by hand
  earlier); whether its English CC is the old whisper spelling is NOT checked yet.
- Playlists, end screens, pinned comments: not done on any video yet.
