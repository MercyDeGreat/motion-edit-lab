---
name: Motion QA, Measurement, and Critique Protocol
description: Pre-delivery visual and technical QA combining contact-sheet audits, per-frame bounding-box edge-margin sweeps, frozen-frame and SSIM flicker detection, WCAG 2.2 AA pixel contrast checks, and -14 LUFS verification.
---

# Motion QA, Measurement, and Critique Protocol

Never ship a motion video on "looks good in the preview player." First-pass visual impressions miss sub-frame sync drift, clipped audio peaks, illegible 0.6-second text flashes, safe-zone overlaps, and placeholder assets. Run this deterministic QA protocol before every final delivery.

## 1. Visual Inspection: Contact Sheets, Hero Filmstrips & Full-Res Frames

Generate three visual artifacts from the rendered MP4 so you inspect both macro pacing and pixel-level craft:

### A. 1 fps Macro Contact Sheet (Pacing, Arc & Dead-Span Audit)
```bash
ffmpeg -hide_banner -y -i out/final.mp4 \
  -vf "fps=1,scale=480:-1,drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=6x10" \
  -frames:v 1 qa/contact_sheet_1fps.jpg
```

### B. 0.25 s Dense Filmstrip Around Hero Cuts & Drop (Transition Audit)
```bash
ffmpeg -hide_banner -y -ss 3.5 -t 3.0 -i out/final.mp4 \
  -vf "fps=4,scale=480:-1,tile=4x3" \
  -frames:v 1 qa/hero_drop_strip.jpg
```

### C. Full-Resolution Stills at 5–8 Key Moments (Typography, Edges & Banding)
```bash
for t in 0.5 4.6 12.0 24.0 38.0 52.0 58.5; do
  ffmpeg -hide_banner -y -ss "$t" -i out/final.mp4 -frames:v 1 "qa/fullres_${t}s.png"
done
```
**What to inspect at 100% zoom:**
- Crisp font hinting, kerning, and line breaks (zero orphan single words or clipped descenders).
- Smooth dark-background gradients (zero 8-bit banding blocks; add 1–2% subtle film grain if banding appears).
- Zero accidental black frames, unloaded `<img>` blanks, or stray 1-frame flash glitches.
- **Mobile 50% scale test:** Shrink a full-res still to ~360 px wide; if the headline isn't effortless to read in 1 second, increase type size or contrast.

## 2. Legibility & Hold-Time Audit

Viewers cannot read moving text. Measure **settled hold time** (frames where text is at ≥95% opacity and zero velocity):

| Text Element | Minimum Settled Hold | Reading-Speed Rule | Contrast Floor (WCAG) |
|---|---|---|---|
| **Hero Hook / Key Claim (4–7 words)** | **≥ 1.2 s** (36 frames @ 30 fps) | ~3 words/sec max during motion | **≥ 7:1** (white on obsidian, or crisp dark scrim) |
| **Multi-Line Feature / Stat Callout** | **≥ 1.8–2.5 s** | Add +0.3 s per extra 2 words | **≥ 4.5:1** body, **≥ 7:1** numbers |
| **End-Card Logo + CTA + URL/Store Badges** | **≥ 2.5–3.5 s** | Viewers need time to parse brand + action | **≥ 7:1** on primary CTA |
| **Rapid Kinetic Word Stabs (1–2 words)** | **0.35–0.6 s** | Only for rhythmic hype beats, never key specs | High-contrast full-frame scale |

## 3. Safe-Zone & Edge-Bleed Audit

Social UI overlays (captions, usernames, like/share stacks, progress bars) silently cover poorly framed motion graphics:

| Format | Resolution | Safe Title Margins (Keep All Text & Logos Inside) | Danger Zones to Keep Clear |
|---|---|---|---|
| **16:9 Horizontal (YouTube / X / Web)** | 1920×1080 / 3840×2160 | **5% left/right, 8% top/bottom** (96 px / 86 px at 1080p) | Bottom 12% (YouTube scrub bar & CC captions) |
| **9:16 Vertical (TikTok / Reels / Shorts)** | 1080×1920 / 2160×3840 | **Top ≥ 14% (270 px), Bottom ≥ 22% (420 px), Right ≥ 14% (150 px), Left ≥ 6% (65 px)** | Right action column (like/comment/share) & bottom caption stack |
| **1:1 Square (LinkedIn / Feeds)** | 1080×1080 | **8% all sides** (86 px) | Bottom 10% (feed controls) |

**Automated Safe-Zone Overlay Preview (FFmpeg):**
```bash
ffmpeg -hide_banner -y -i qa/fullres_58.5s.png \
  -vf "drawbox=x=iw*0.05:y=ih*0.08:w=iw*0.90:h=ih*0.84:color=lime@0.7:t=3" \
  qa/safezone_check.png
```


## 3A. Mandatory Visual Craft Gates (Hero Edge-Crop, Banding, Anti-CSS-Slop & Settled Hold)

Run these four non-negotiable gates on your 1 fps contact sheet and 5–8 full-resolution key stills **before** scoring or shipping:

1. **Hero Edge-Crop Audit:** Inspect every shot where a hero product, character, or portrait appears. Flag and fix any frame where the hero object **awkwardly clips or touches the frame boundary** (top, bottom, left, or right) unless the shot is an intentional, art-directed macro close-up. Verify breathing margin around hero silhouettes and centered captions.
2. **Dark-Gradient Banding Check:** Zoom to 100% on full-resolution stills in dark obsidian/slate shadow gradients (`#05060A`–`#1A1E28`). If concentric 8-bit quantization rings or macro-blocking appear, fix at the source: switch WebGL `EffectComposer` to `THREE.HalfFloatType`, use `AgX`/`ACES` tone mapping, pre-bake 16-bit/2× gradients, and add **1–2% monochrome film grain / dithering** before H.264 encode (CRF ≤ 16–18).
3. **Anti-CSS-Slop Audit (Automatic Reject):** Immediately reject and rebuild if a flagship launch, 3D reveal, or brand promo relies on:
   - Generic dark rounded HTML/CSS cards with buzzword feature labels or fake inline charts.
   - Flat `remotion-dev/template-three` 3D defaults (`meshPhongMaterial`, no strip softboxes, linear spin, `<ThreeCanvas linear>`).
   - Plain concatenated slide cuts with zero carried motion or overlapping transitions.
4. **1.5–2.5 s Settled Hold Check:** Measure the exact duration from when the final easing/spring reaches rest (`>= 99%` settled) until the cut or fade-out on every hero reveal, key data insight, and final brand lockup. Hero moments and end cards **must hold settled for 1.5–2.5 s** (with optional 1–2% `smootherstep` micro-drift), and music must carry cleanly under the end card without an abrupt early cutoff.

## 4. Automated Technical, Loudness & Beat-Sync Verification

Run this single verification pass on every final MP4 before handoff:

### A. Container, Codec, FPS, Pixel Format & Stream Duration Match
```bash
ffprobe -v error -show_entries format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,duration \
  -of default=noprint_wrappers=1 out/final.mp4
```
Verify: `pix_fmt=yuv420p`, `sample_rate=48000`, exact target resolution/fps, and video/audio durations match within **±0.05 s**.

### B. EBU R128 Loudness, True Peak & Unintended Silence Check
```bash
ffmpeg -hide_banner -i out/final.mp4 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 15
ffmpeg -hide_banner -i out/final.mp4 -af "silencedetect=noise=-45dB:d=0.15" -f null - 2>&1 | grep silence_
```
Verify: Integrated loudness **−14.0 LUFS (±0.5 LU)**, True Peak **≤ −1.0 dBFS**, and zero unintended mid-film silences.

### C. Cut-to-Beat & Cut-to-Onset Offset Audit (Python / librosa)
Measure whether hero payoffs land on kicks (±33–75 ms) and travel cuts land on SFX onsets:
```python
import json, librosa, numpy as np

CUTS_SEC = [4.60, 12.37, 26.77, 30.03, 51.07]  # Replace with your cue sheet / scene cuts
y, sr = librosa.load("out/final.mp4", sr=48000, mono=True)
_, beat_f = librosa.beat.beat_track(y=y, sr=sr)
beats = librosa.frames_to_time(beat_f, sr=sr)
onset_f = librosa.onset.onset_detect(y=y, sr=sr, delta=0.07, wait=2)
onsets = librosa.frames_to_time(onset_f, sr=sr)

for t in CUTS_SEC:
    db = float(beats[np.argmin(np.abs(beats - t))] - t) * 1000
    do = float(onsets[np.argmin(np.abs(onsets - t))] - t) * 1000
    print(f"cut {t:6.2f}s | nearest beat: {db:+6.1f} ms | nearest onset: {do:+6.1f} ms")
```

## 5. Real-Asset Authenticity Audit

- **Zero placeholders:** Verify every screenshot, avatar, product metric, logo lockup, and store badge is a real supplied asset: never Lorem Ipsum, generic stock avatars, or guessed UI mockups.
- **Script fidelity:** Line-by-line diff of on-screen copy against the approved script. Every word, number, currency figure, and brand capitalization must match verbatim.
- **Zero AI artifacts:** Inspect all hybrid AI plates at 100% zoom for warped edges, melted text, or temporal flicker.

## 6. The 100-Point Motion Critique Scorecard

Score strictly (5 = student/rough, 6 = template, 7 = solid pro, 8 = agency grade, 9 = award shortlist, 10 = benchmark). **Do not inflate first renders.**

| # | Dimension | Max | Pass Gate | What Distinguishes 8+ from ≤6 |
|---|---|---:|---:|---|
| 1 | **Hook & First 1.5 s** | 10 | ≥ 7 | Immediate visual/diegetic curiosity in ≤0.5 s; zero slow logo fade-in |
| 2 | **Concept & Script Fidelity** | 10 | ≥ 8 | Every approved line/asset honored; clear narrative arc with unmistakable hero moment |
| 3 | **Motion Craft & Physics** | 10 | ≥ 7 | Natural easing, anticipation, follow-through, velocity arcs; zero robotic linear moves |
| 4 | **Typography & Legibility** | 10 | ≥ 8 | Clean hierarchy, ≥1.2 s settled holds, mobile-readable scale, zero orphan wraps |
| 5 | **Composition & Safe Zones** | 10 | ≥ 8 | Disciplined grid, negative space, zero edge bleeds or platform UI collisions |
| 6 | **Finish, Lighting & Texture** | 10 | ≥ 7 | Cohesive palette, rim light/depth, zero 8-bit banding, integrated screenshots |
| 7 | **Sound Design & Musicality** | 10 | ≥ 7 | Tactile real SFX, sparse-to-drop contrast, zero beep spam, clean end-card hold |
| 8 | **Audio-Visual Sync** | 10 | ≥ 8 | Payoffs within ±40 ms of kicks; travel cuts led by whooshes; verified by measurement |
| 9 | **Asset Authenticity** | 10 | **10** | 100% real supplied screenshots, avatars, logos, and copy: zero placeholders |
| 10 | **Technical & Loudness Spec** | 10 | **9** | Exact res/fps, `yuv420p`, `+faststart`, −14 LUFS (±0.5), ≤ −1.0 dBTP |

**Ship Gates:**
- **≥ 85 / 100** (and all mandatory gates passed): **Ready to ship.**
- **72–84 / 100:** Targeted polish pass on the 2–3 lowest-scoring dimensions, then re-verify.
- **< 72 / 100** (or Asset Authenticity < 10 / Loudness failing): **Hold delivery and fix root causes.**

## 7. Automated Defect Detection & Delivery Spec Matrix

### A. Automated Black-Frame & Unintended Freeze Detector (FFmpeg)
Catch accidental blank frames or dead static spans before anyone watches the render:
```bash
# Detect unintended black frames (>= 1 frame at 30 fps = 0.033 s)
ffmpeg -hide_banner -i out/final.mp4 -vf "blackdetect=d=0.03:pix_th=0.08" -an -f null - 2>&1 | grep blackdetect

# Detect unintended static freezes (>= 2.5 s with near-zero pixel diff)
ffmpeg -hide_banner -i out/final.mp4 -vf "freezedetect=n=-60dB:d=2.5" -an -f null - 2>&1 | grep freezedetect
```

### B. Platform Delivery Spec Matrix

| Target | Resolution | FPS | Video Codec & Profile | Bitrate / CRF | Audio Spec | Color Tags |
|---|---|---|---|---|---|---|
| **4K Master (YouTube / Web)** | 3840×2160 | 30 / 60 | H.264 High@L5.1, `yuv420p` | CRF 16–18 (35–50 Mbps) | AAC-LC 320 kbps, 48 kHz | `bt709` |
| **1080p Social (X / LinkedIn)** | 1920×1080 | 30 / 60 | H.264 High@L4.2, `yuv420p` | CRF 18–20 (10–16 Mbps) | AAC-LC 256–320 kbps, 48 kHz | `bt709` |
| **9:16 Vertical (Reels/TikTok/Shorts)** | 1080×1920 | 30 / 60 | H.264 High@L4.2, `yuv420p` | CRF 18 (12–18 Mbps) | AAC-LC 256 kbps, 48 kHz | `bt709` |

### C. Independent Adversarial Critique Prompt
Run this prompt in a fresh review session alongside the contact sheet, hero filmstrip, and `ebur128` log so self-bias never slips through:
```text
You are a senior motion design creative director judging a commercial film you did NOT create.
Be specific and unsentimental. Inspect the 1 fps contact sheet, 0.25 s hero filmstrip, full-res stills, and audio log.
1. List every technical defect (safe-zone clips, banding, blank frames, loudness/true-peak violations, A/V sync drift).
2. List every craft weakness (robotic easing, rushed text holds < 1.2 s, weak hook, generic stock feel, flat lighting).
3. Score all 10 dimensions of the 100-Point Motion Scorecard (5 = rough, 7 = pro, 8 = agency, 9 = shortlist).
4. Give the exact top 3 highest-leverage fixes required to push the cut above 85/100.
```

## 8. Anti-Patterns (Never Do)

- **Shipping Cropped Heroes or Banded Shadows:** Ignoring a hero object clipped by a frame edge or 8-bit banding in dark backgrounds because it looked okay in a tiny thumbnail.
- **Passing CSS-Card Slop Through QA:** Scoring a dark-card buzzword slideshow above 70/100; flagship craft requires real art direction, 3D/illustrated/real visual plates, and carried-motion transitions.
- **Shipping Blank Frame-0s or Ghosted Dissolves:** Opening on an empty white/black frame (`0.0–0.2 s`), leaving washed-out blank frames mid-transition, or using slow opacity cross-dissolves that double-expose two different character poses or 3D hero objects.
- **Unreadable Micro-Labels at Mobile Scale:** Shipping subtitles, chart annotations, or lockup sub-lines below **24–28 px at 1080p** (or **< 32 px on 9:16 vertical**) that vanish on a phone screen.

- **Trusting a single-pass AI video description without frame/audio measurement:** Automated video summaries routinely hallucinate dates, logo morphs, silences, and "tuned SFX." Always verify against stills and FFmpeg/librosa numbers.
- **Shipping without inspecting a contact sheet:** Guarantees missed typos, clipped safe zones, or accidental blank frames.
- **Grading your own first render 9/10:** Inflated self-critique hides template-level easing and rushed text holds. Run an adversarial critique pass.
- **Ignoring audio true peak after AAC encoding:** A −0.2 dBFS WAV clips above 0 dBFS once lossy AAC compression runs. Always verify `ebur128` on the **final MP4**.
- **Delivering placeholder assets as "close enough":** One fake avatar or stock UI mockup undermines the entire brand film.

## 4A. Quantitative Pixel-Level & Temporal QA Automation (Beyond Visual Eyeballing)

Contact-sheet inspection catches creative and typographic issues, but human and VLM eyes easily miss single-frame edge touches, subtle temporal flicker, and borderline text contrast. Run automated pixel metrics on sampled frames before shipping any flagship render:

### 1. Per-Frame Bounding-Box Edge-Margin Sweep (Prevents Accidental Hero Clipping)
- For every animated 3D or 2D hero shot, project or threshold the hero object across **all frames** (not just hero stills) and verify minimum margin to all 4 frame borders (`>= 4%` of frame width/height unless an intentional macro crop is specified in the brief).
- Flag the exact frame index (`f_0198`) and side (`right: 0px`) whenever a moving object touches an edge during an explode, pan, or camera glide, so camera distance is corrected *before* committing to a slow final ray-traced render.

### 2. Frozen-Frame & Empty-Canvas Streak Detector (Python / NumPy)
- Sample rendered frames at step = 2 to 4 frames and compute frame-to-frame mean absolute pixel difference (`diff = np.mean(np.abs(f[t] - f[t-1]))`) plus foreground coverage.
- **Frozen-frame fail:** Any unintended `diff < 0.15` streak lasting `> 1.5 s` outside a deliberate end-card hold or dramatic silence beat.
- **Empty-canvas fail:** Any frame streak `> 0.25 s` where foreground subject height is `< 8%` of canvas height and no intentional dark-reset act divider is active.

### 3. Temporal Flicker & Smoothness Check (SSIM / Optical Flow)
- For AI-generated plates, 2D-in-3D hybrid renders, and denoised Cycles passes, compute frame-to-frame SSIM spikes and luminance variance (`ffmpeg -vf signalstats`). Sudden 1-frame luminance jumps (`> 8%` YAVG delta outside a cut) indicate denoiser boiling or AI flicker and must be trimmed or re-rendered with higher samples / temporal denoising.

### 4. Automated WCAG 2.2 AA Rendered-Pixel Contrast Gate
- Sample actual rendered foreground glyph pixels against their local backdrop region: require contrast ratio **>= 4.5:1** for body/caption text (`< 36 px` at 1080p) and **>= 3.0:1** for large display headlines (`>= 36 px` bold). Never trust CSS color tokens alone when gradients, glows, or video plates sit behind text.

### 5. One-Command Automated QA (`scripts/qa_audit.py`)

The repository ships a runnable implementation of the checks above. Run it from the repository root on every final render before delivery:

```bash
pip install -r scripts/requirements.txt   # numpy, scipy, Pillow (ffmpeg and ffprobe must be on PATH)
python3 scripts/qa_audit.py final.mp4
python3 scripts/qa_audit.py final.mp4 --json qa_report.json --contact-sheet qa_contact.jpg --grid 4x3
python3 scripts/qa_audit.py final.mp4 --sample-fps 5 --strict-contrast
```

What it measures:

- **Probe:** resolution, aspect, fps, duration, codec, profile, pixel format, and audio stream presence and duration.
- **Edge-margin sweep (`--sample-fps`, default 2):** isolates foreground elements by strong edges, reports the minimum margin to each border as a percentage of frame width or height, and lists spans under 3% (warning) and under 1% (hard flag) with timestamps and the closest side. Full-bleed illustration is tagged `likely full-bleed art` so it can be judged separately.
- **Frozen-frame and empty-canvas streaks:** consecutive near-identical frames (mean abs diff below `--frozen-diff`, default 0.15) lasting over 1.5 s, and flat frames (std dev below `--empty-std`) lasting over 0.25 s. A static hold that runs to the end is reported as an end-card hold warning.
- **SSIM and luminance flicker:** 1-frame luminance jumps over 8% and isolated SSIM dips outside scene cuts.
- **WCAG 2.2 AA rendered-pixel contrast:** text-like regions measured against their local backdrop, requiring 4.5:1 for normal text and 3.0:1 for large display text. Results are heuristic, so confirm borderline regions by eye.
- **EBU R128 loudness (`ffmpeg loudnorm`):** integrated loudness within -14.0 +/- 1.5 LUFS and true peak at or below -1.0 dBTP.
- **Contact sheet (`--contact-sheet`):** labeled, timestamped grid for visual inspection.

Exit code 0 means no hard failures, 1 means at least one hard failure, and 2 means a usage or dependency error. Use `--strict` to treat warnings as failures.

## 9. Pre-Ship Master QA Checklist

- [ ] 1 fps contact sheet, 0.25 s hero filmstrip, and 5+ full-resolution stills visually inspected.
- [ ] Every key headline holds settled for **≥ 1.2 s** and passes the 50% mobile-scale legibility check.
- [ ] All text, logos, and CTAs sit cleanly inside platform safe zones (verified with overlay box).
- [ ] `ffprobe` confirms exact resolution, fps, `yuv420p`, 48 kHz audio, and ±0.05 s A/V duration match.
- [ ] `ebur128` on final MP4 confirms **−14.0 LUFS (±0.5 LU)** and **≤ −1.0 dBTP**; zero unintended silences.
- [ ] Cut-to-beat / cut-to-onset offsets measured and confirmed aligned to the cue sheet.
- [ ] 100% real supplied assets and verbatim approved script verified; **Scorecard ≥ 85/100**.
- [ ] **Hero Edge-Crop Audit passed:** Zero unintended hero clipping/edge touches on contact sheet and full-res stills.
- [ ] **Dark-Gradient Banding Check passed:** Smooth dark roll-off verified at 100% zoom (HalfFloat/AgX + subtle grain).
- [ ] **Anti-CSS-Slop Audit passed:** Zero generic dark HTML/CSS buzzword cards or flat `template-three` defaults.
- [ ] **1.5–2.5 s Settled Hold Check passed:** Every hero frame and end-card lockup holds cleanly for 1.5–2.5 s with music running underneath.
- [ ] **Frame-0 Hook & Zero-Ghost-Dissolve Check passed:** Frame 0 (`0.0–0.2 s`) has an immediate visual anchor (zero blank opening/transition frames) and zero ghosted double-exposure character/object cross-dissolves.
- [ ] **Mobile Micro-Label Floor passed:** All subtitles, lockup sub-lines, and chart annotations are ≥ 24–28 px (1080p) / ≥ 32 px (9:16) and crisp at 50% scale.
- [ ] **Audio Rotation Write-Back passed:** Every music bed and SFX file used in the render is logged in `audio/usage_log.json` (check with `python3 scripts/audio_picker.py --verify`) with **0 overlap** across sibling videos.
- [ ] Per-frame bounding-box edge-margin sweep passed across all animated frames (zero accidental edge touches during pans/explodes).
- [ ] Automated pixel-metrics check passed: zero unintended frozen-frame streaks (>1.5 s), zero empty-canvas streaks (>0.25 s), and zero 1-frame luminance flicker spikes (>8% YAVG).
- [ ] WCAG 2.2 AA rendered-pixel contrast verified (>= 4.5:1 body/captions, >= 3.0:1 large display headlines).
