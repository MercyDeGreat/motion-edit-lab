---
name: "motion-video-analysis"
description: "Use when asked to study, break down, or learn from motion design / ad / explainer / launch videos (TikTok, YouTube, X): download, measure cuts and loudness, write shot-by-shot breakdowns, and add patterns to the motion technique library."
---
# Motion video analysis

Use this workflow to study and quantitatively break down any motion design, ad, explainer, or launch video. If a shared technique library (`library.json`, keys: `families`, `videos`, `batches`) exists in your working directory, merge new findings into it; otherwise run standalone in your current working directory and save per-video outputs (`REPORT.md`, `stats.json`, and contact sheets) locally.

## Runnable analyzer

From the repository root, `scripts/analyze_video.py` produces the measurements below in one command (needs ffmpeg, ffprobe, numpy, and Pillow; see `scripts/requirements.txt`):

```bash
python3 scripts/analyze_video.py reference.mp4 --out-dir analysis/reference
python3 scripts/analyze_video.py reference.mp4 --json analysis/reference/stats.json --scene-threshold 10
```

It probes metadata with `ffprobe`, detects cuts with `ffmpeg scdet`, reports shot count, cuts per minute, and median, shortest, and longest shot length, measures integrated LUFS, LRA, and true peak from the EBU R128 summary, estimates audio onsets and tempo from spectral flux, computes cut-to-onset sync within 80 ms against a 1000-trial Monte Carlo chance baseline, and writes a timestamped contact sheet. Output `stats.json` follows the `motion-edit-lab.video-analysis.v1` schema. Still review the contact sheet by eye and write the shot-by-shot breakdown yourself.

## Per video
1. **Download.** Run `pip install -U yt-dlp`. Resolve short links first with `curl -L`, then run `yt-dlp`, saving the info JSON (creator, caption, hashtags, sound, views, duration).
   - YouTube "confirm you're not a bot": download one at a time with the mobile web client (`--extractor-args youtube:player_client=mweb`) and retry 403/429 errors with backoff. Expect 360p.
2. **Cuts.** Use PySceneDetect or `ffmpeg` `select='gt(scene,T)'`, tune `T` for each video, and spot-check with a contact sheet.
   - Count hard cuts and soft or morph transitions separately.
   - AI morphs and particle tunnels inflate counts. Text swapped white-on-white gets under-counted.
   - Report the shot count, hard cuts, average, shortest, and longest shot.
3. **Frames.** Take one frame per cut and per shot midpoint, every 0.25s across the first 3s, and the last 2s. Build contact sheets and LOOK at them with Read.
   - Use OCR for on-screen text, but correct it by eye.
4. **Audio.** Measure integrated loudness (LUFS), true peak (dBTP), and loudness range (LRA) from the **final Summary block** of `ffmpeg -i input.mp4 -filter_complex ebur128=peak=true -f null -` (never parse intermediate per-frame lines), plus `librosa` onset times and BPM.
   - Measure how many cuts fall within `±80 ms` of an audio onset AND compute a **Monte Carlo chance baseline** (`N >= 1000` trials of random uniform cut timestamps over the video duration, measuring the mean % falling within `±80 ms` of an onset). Report both raw sync % and **lift over chance (pp)**, because dense audio makes raw sync % look artificially high.
   - Mark audio as VO, music, SFX, or silence. Transcription invents words on music-only audio, so verify by ear or label it by hand.
   - Note any audio dip of `10–30 dB` before a key line.
5. **Breakdown table.** One row per shot: timecode, duration, what moves, easing, camera, type (style, size, animation, exact text word for word), palette, transition, sound sync, and purpose.
   - Call out the hook (first `1.5–3s`) and the final beat (CTA, loop, or bookend).
   - Note what makes it unique, which tools were used, and how authentic any "made with AI" claim is.
   - Flag content problems (unsafe themes, reposts or watermarks, typos).

## Synthesis
- If a shared `library.json` exists, map patterns to existing family IDs (add a new family only when supported by two or more examples or one clear case, and merge append-only after a backup). When running standalone, list the extracted technique families directly in `REPORT.md`.
- Report median and range stats for each group (brand / explainer / creator / launch / TikTok).
- Deliver a concise report or Page with a stats table, technique families, per-video breakdowns, and contact sheets.

## Rules
Never fabricate numbers, links, or descriptions, and list any failures with their errors. The analysis is for learning patterns only. Never reuse reference frames or sequences in output.
