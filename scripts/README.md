# Motion Edit Lab scripts

Runnable command-line tools for the one-command motion pipeline, pre-delivery QA, reference-video analysis, and zero-repetition audio selection. All paths are resolved relative to the repository root, so the tools work from any checkout.

## Requirements

- Python 3.9 or newer
- ffmpeg and ffprobe on PATH
- Python packages:

```bash
pip install -r scripts/requirements.txt
```

If a dependency is missing, each script prints what to install and exits with code 2 instead of crashing.

## qa_audit.py: pre-delivery visual and audio QA

```bash
python3 scripts/qa_audit.py examples/01-motion-graphics-tokyo-rail.mp4
python3 scripts/qa_audit.py examples/03-3d-animation-optica-lens.mp4 --json qa_optica.json --contact-sheet qa_optica.jpg
python3 scripts/qa_audit.py final.mp4 --sample-fps 5 --grid 5x3 --strict
```

Checks:

| Check | What it reports |
|---|---|
| Probe | resolution, aspect, fps, duration, codec, profile, pixel format, audio stream |
| Edge-margin sweep | minimum foreground margin to each border (% of frame), spans under 3% (warning) and under 1% (hard flag), closest side, timestamps |
| Frozen frames | streaks of near-identical frames longer than 1.5 s (a hold that runs to the end is reported as an end-card hold) |
| Empty canvas | flat frames (low luma std dev) lasting longer than 0.25 s |
| Flicker | 1-frame luminance jumps over 8% and isolated SSIM dips outside scene cuts |
| WCAG 2.2 AA contrast | text-like regions vs local backdrop, 4.5:1 normal text, 3.0:1 large display (heuristic) |
| Loudness | EBU R128 integrated LUFS (target -14.0 +/- 1.5) and true peak (max -1.0 dBTP) via ffmpeg loudnorm |
| Contact sheet | labeled timestamped grid (`--contact-sheet`, `--grid 4x3` or `5x3`) |

Exit codes: 0 no hard failures, 1 at least one hard failure, 2 usage or dependency error. `--strict` turns warnings into failures, `--strict-contrast` turns contrast findings into failures.

Limits: the edge sweep is pixel based. Full-bleed illustration, decorative frames near the border, and elements crossing the frame during whip transitions can be flagged and should be confirmed on the contact sheet. Contrast detection is heuristic and reported as a warning by default.

## analyze_video.py: reference video analysis

```bash
python3 scripts/analyze_video.py examples/05-launch-video-arc-studio-9x16.mp4 --out-dir analysis/arc
python3 scripts/analyze_video.py reference.mp4 --json stats.json --contact-sheet sheet.jpg --scene-threshold 10
```

Writes `stats.json` (schema `motion-edit-lab.video-analysis.v1`) with metadata, cut times from ffmpeg scdet, shot count, cuts per minute, median, average, shortest and longest shot, EBU R128 integrated LUFS, LRA and true peak, audio onsets and tempo estimated from spectral flux, and cut-to-onset sync within 80 ms compared with a 1000-trial Monte Carlo chance baseline. Also writes a timestamped `contact_sheet.jpg`.

## audio_picker.py: zero-repetition stem picker

```bash
python3 scripts/audio_picker.py --verify
python3 scripts/audio_picker.py --list-categories
python3 scripts/audio_picker.py --category 05 --count 2 --exclude-used
python3 scripts/audio_picker.py --mood 2d_sumi_ink --type sfx --exclude-used
python3 scripts/audio_picker.py --query "paper" --count 3 --exclude-used --log-project my_launch_film
```

Reads `audio/manifest.json` and `audio/usage_log.json` by default (override with `--manifest` and `--usage-log`). `--exclude-used` skips stems already logged by earlier projects. `--log-project <name>` records the selection so later projects never reuse it. `--verify` confirms every manifest stem exists on disk and that no stem appears in more than one project.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## run_pipeline.py: one-command brief to finished MP4

```bash
python3 scripts/run_pipeline.py --brief scripts/sample_brief.json --out-dir out/sample
python3 scripts/run_pipeline.py --title "Pocket Notes" --subtitle "Capture ideas in a tap" \
    --format social --aspect 9:16 --duration 10 --cta "Download free" --out-dir out/pocket
python3 scripts/run_pipeline.py --brief scripts/sample_brief.json \
    --narration "Meet Northwind Studio. Plan less and ship more." --out-dir out/narrated
python3 scripts/run_pipeline.py --title "Pocket Notes" --vo-audio my_voice.wav \
    --narration "Transcript of my voice." --aspect 9:16 --out-dir out/vo --no-log
```

Inputs: `--brief` JSON (see `scripts/sample_brief.json`) and/or CLI flags `--title`, `--subtitle`, `--format` (launch, explainer, social, motion-graphics, 2d, 3d, ui), `--aspect 16:9|9:16`, `--duration`, `--cta`, `--narration`, `--vo-audio`. CLI flags override brief fields.

Stages:

| Stage | Output | What happens |
|---|---|---|
| 1. Voiceover (optional) | `voiceover.wav`, `captions.json`, `captions.srt` | Uses `--vo-audio` if given, otherwise local TTS (kokoro, edge-tts, or espeak-ng). Word timing comes from faster-whisper or openai-whisper when installed, otherwise proportional timing across the detected speech span. |
| 2. Storyboard | `storyboard.json` | Timed shots (hook, core beats, payoff, end card), palette, audio cues, and a 7% layout inset so the measured safe margin stays at or above 6%. Optional brief fields: `hook`, `payoff`, `cta`, `beats` (list of strings or `{headline, detail}`), `palette`. |
| 3. Audio selection | `audio_selection.json` | Picks a genre-matched music bed plus transition and impact SFX from `audio/manifest.json`, skipping stems already in `audio/usage_log.json`. Logs the choice unless `--no-log` (alias `--dry-log`) is passed. `--usage-log` points at an alternate log. |
| 4. Render | silent video (removed afterwards) | Pillow + numpy frames at 30 fps: kinetic type reveals, spring card entrances, animated charts and arcs, eased slide transitions without double-exposure, continuous ambient motion, progress bar, and word-highlighted kinetic captions when narration exists. All foreground layers are clipped to the safe box. H.264, yuv420p. |
| 5. Mix and master | `master.wav`, `output.mp4` | Music bed with fades, SFX on shot transitions, voiceover with sidechain ducking of the music by about 8 dB, two-pass `loudnorm` to -14 LUFS with true peak at or below -1.0 dBTP, AAC mux. |
| 6. QA gate | `qa_report.json`, `contact_sheet.jpg`, `pipeline_summary.json` | Runs `qa_audit.py` on `output.mp4` and prints the summary. |

Exit codes: 0 finished and QA passed, 1 QA hard failure, 2 usage or dependency error.

Note: the starter pack has a limited number of unused music beds. When every genre candidate was already logged, the picker reuses the best match and records `"zero_repetition": false` in `audio_selection.json`.

## review_studio.py: local click-the-frame review studio

```bash
python3 scripts/review_studio.py examples/03-3d-animation-optica-lens.mp4 --qa qa_optica.json
python3 scripts/review_studio.py final.mp4 --notes review_notes.json --port 8765 --no-browser
python3 scripts/review_studio.py            # no video: opens on the first MP4 in examples/
```

Uses only the Python standard library (ffprobe is used for fps, duration, and resolution when available). Options: `--qa` (a `qa_audit.py` JSON report), `--notes` (default `./review_notes.json`), `--port` (default 8765, `0` picks a free port), `--host` (default 127.0.0.1), `--no-browser`.

The studio page (`studio/index.html`) provides:

| Feature | Details |
|---|---|
| Transport | play/pause (Space), 0.5x and 1x speed, -1f and +1f frame stepping at the probed fps (arrow keys), draggable timeline scrub bar |
| QA markers | edge-margin hard flags and warnings, frozen and empty-canvas streaks, flicker, and contrast findings from `--qa`, plus a loudness summary; click a flag to jump to it |
| Frame pins | click anywhere on the video frame to drop a numbered pin with x%, y%, timestamp, and frame number, then write a note with a category: timing, layout, copy, audio, motion, or other |
| Notes | saved to the notes file; edit or delete pins from the list |
| Copy Revision Prompt | builds a timestamped Markdown revision prompt listing every pin's time, frame, position, category, and requested fix, ready to paste into Claude Code, Codex, Cursor, or another assistant |
| Navigation | video switcher for every MP4 in `examples/`, and a tab for the technique gallery |

HTTP endpoints: `GET /` (studio), `GET /gallery/` (technique gallery), `GET /video?id=<name>` (video with HTTP Range support, so scrubbing works in every browser), `GET /api/info`, `GET /api/notes`, `POST /api/notes` (add, or edit when `id` is given), `DELETE /api/notes/<id>`, `POST /api/select` (switch video), and `GET /api/export-prompt` (Markdown revision prompt).

## build_gallery.py: technique library gallery

```bash
python3 scripts/build_gallery.py
python3 scripts/build_gallery.py --check
python3 scripts/build_gallery.py --library library/techniques.json --out gallery/index.html
```

Reads `library/techniques.json` (83 technique families) and writes the self-contained `gallery/index.html` with inline CSS, JavaScript, and data, so it works offline from `file://` or served at `/gallery/` by the review studio. The builder validates the library (required fields, unique ids, public reference links, and public-safe text) and fails if a family has no preview. Each card gets a live animated CSS/SVG preview of its motion archetype, for example kinetic word slam, mask wipe reveal, spring pop, 3D tilt rack-focus, count-up roll, beat-cut pulse, dark-reset divider, and 12 fps stepped editorial overlay. Rebuild the gallery after editing `library/techniques.json`.
