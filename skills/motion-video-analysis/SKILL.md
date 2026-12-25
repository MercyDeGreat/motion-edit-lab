---
name: motion-video-analysis
description: >-
  Use when asked to study, break down, or learn from motion design / ad /
  explainer / launch videos (TikTok, YouTube, X): download, measure cuts and
  loudness, write shot-by-shot breakdowns, and add patterns to the motion
  technique library.
---
# Motion video analysis

The shared library lives at `/workspace/motion-lab/library.json` (keys: families, videos, batches). Each batch gets its own folder: `/workspace/motion-lab/<batch-name>/NN/` per video, plus REPORT.md and stats.json.

## Per video
1. **Download.** Run `pip install -U yt-dlp`. Resolve short links first with `curl -L`, then run yt-dlp, saving the info JSON (creator, caption, hashtags, sound, views, duration).
   - YouTube "confirm you're not a bot": download one at a time with the mobile web client (`--extractor-args youtube:player_client=mweb`) and retry 403/429 errors with backoff. Expect 360p.
2. **Cuts.** Use PySceneDetect or ffmpeg `select='gt(scene,T)'`, tune T for each video, and spot-check with a contact sheet.
   - Count hard cuts and soft or morph transitions separately.
   - AI morphs and particle tunnels inflate counts. Text swapped white-on-white gets under-counted.
   - Report the shot count, hard cuts, average, shortest and longest shot.
3. **Frames.** Take one frame per cut and per shot midpoint, every 0.25s across the first 3s, and the last 2s. Build contact sheets and LOOK at them with Read.
   - Use OCR for the on-screen text, but correct it by eye.
4. **Audio.** Measure ebur128 LUFS, true peak and LRA, plus librosa onsets and BPM.
   - Measure how many cuts fall within ±80ms of an onset AND the chance baseline (random cut times). Report the lift over chance, because dense audio makes the raw sync % look high.
   - Mark it VO, music, SFX or silence. Transcription invents words on music-only audio, so verify by ear or label it by hand.
   - Note any audio dip of 10–30 dB before a key line.
5. **Breakdown table.** One row per shot: timecode, duration, what moves, easing, camera, type (style, size, animation, the text word for word), palette, transition, sound sync, and purpose.
   - Call out the hook (first 1.5–3s) and the final beat (CTA, loop or bookend).
   - Note what makes it unique, which tools were used and how authentic its "made with AI" claim is.
   - Flag content problems (unsafe themes, reposts or watermarks, typos).

## Synthesis
- Map patterns to the existing family ids in library.json. Only add a new family when two or more examples or one clear case support it, and flag it as new.
- Merge into library.json by adding only, after a backup. Never delete.
- Report median and range stats for each group (brand / explainer / creator / launch / TikTok).
- Write a Page with a stats table, the families, per-video sections and contact sheets.

## Rules
Never fabricate numbers, links or descriptions, and list any failures with their errors. The analysis is for learning patterns only. Never reuse frames or sequences in output.
