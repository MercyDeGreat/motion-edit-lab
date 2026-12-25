# Motion Edit Lab scripts

Runnable command-line tools for pre-delivery QA, reference-video analysis, and zero-repetition audio selection. All paths are resolved relative to the repository root, so the tools work from any checkout.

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
