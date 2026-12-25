---
name: Motion Sound Design and Beat Sync
description: Use when designing, layering, syncing, or mastering audio for motion graphics, launch videos, UI explainers, or social promos — from cue-sheet architecture to -14 LUFS delivery.
---

# Motion Sound Design and Beat Sync

Sound carries half or more of a motion piece's perceived craft. Great motion audio is **architectural, not decorative**: every whoosh, click, sub-drop, and musical shift either telegraphs a cut, grounds a physical impact, or regulates energy across the arc.

## 1. Core Audio Architecture Patterns

| Pattern | Measured Benchmark | Best For | Key Mechanism |
|---|---|---|---|
| **Sparse Intro → Hard Drop** | 0–4.5 s sparse foley (+10 dB sub), 400 ms breath dip (−7 to −9 dB RMS) → full kick/sub drop (+47 dB sub, 40 dB prominence) | Consumer app launches, mascot/brand reveals | Contrast creates perceived impact without pushing master loudness into clipping |
| **SFX-Led Travel / Kick-Led Payoff** | Travel cuts land on 70–210 ms HF whooshes **150–250 ms before/after** the downbeat; hero arrivals & CTA lockups land **within ±40–75 ms of the kick** | Fast-paced 110–130 BPM launch reels | Cuts feel alive and choreographed instead of robotic metronome slideshows |
| **Constant-Energy Sidechain Bed** | Loudness range (LRA) **1.8–3.2 LU**; 80 ms RMS ducks of 8–27 dB between quarter-note kicks; zero dead-air gaps | 15–60 s social promos, autoplay feeds | Keeps mobile viewers locked in; rhythm comes from sidechain pump, not silence |
| **Diegetic UI-as-Percussion** | Typing ticks, message pops, swipe whooshes, and tap clicks placed on 8th/16th subdivisions of the bed | Phone-first UI demos, SaaS/fintech explainers | Makes interface motion feel tactile and physical without melodic clutter |
| **Mascot / Character Foley** | Short organic pops, blinks, cloth rustles, and spring boings (40–180 ms) panned slightly around center | Illustrated explainers, character-led hooks | Grounds 2D vector characters in physical weight before the music enters |

> **Verified myth-bust:** In high-performing 120 BPM commercial motion reels, SFX do **not** need to be pitch-tuned to the music key (measured 59.0% in-key vs. 58.3% random chance), and long 2-second risers are often unnecessary. Short **70–210 ms high-frequency whooshes (4–12 kHz, ≥25 dB rise)** drive pace far more cleanly.

## 2. The 4-Layer Motion Audio Stack

Organize every timeline or programmatic mix into four buses so you can EQ, pan, and duck them independently:

| Bus | Role | EQ & Dynamics Targets | Level Guide (Peak) |
|---|---|---|---|
| **1. Music / Bed** | Tempo, mood, sidechain pulse | HPF 80–100 Hz on non-bass; carve −2 to −3 dB at 2–4 kHz under VO; duck −6 to −12 dB under VO | −10 to −14 dBFS |
| **2. Transition SFX** | Whooshes, swipes, whip-pans | Band-focus 1.5–12 kHz; align peak **0–60 ms before** the visual cut; vary pitch ±1–3 semitones | −6 to −10 dBFS |
| **3. Impact & UI Foley** | Sub-drops, landings, taps, pops | Dual-band impacts: transient snap (2–8 kHz, 15–40 ms) + sub thump (40–80 Hz, 120–300 ms) | Impacts −4 to −6 dBFS; UI −14 to −20 dBFS |
| **4. Voiceover (optional)** | Narrative clarity | Mono center; HPF 80 Hz; de-ess 5–8 kHz; compress 3:1 (10 ms attack, 80 ms release, 3–4 dB GR) | −3 to −6 dBFS |

**Tempo-to-style pairing:**
- **95–108 BPM:** Editorial, luxury hardware, Apple-style minimal product films.
- **112–122 BPM:** Consumer app launches, fintech/SaaS promos, upbeat kinetic typography.
- **124–132 BPM:** Gaming, high-energy hype reels, rapid-fire meme/social explainers.

## 3. Cue-Sheet Workflow (Single Source of Truth)

Never eyeball SFX placement across a 30–60 s timeline. Author a machine-readable cue sheet (`cues.json` or `cues.csv`) first, then drive both visual keyframes and audio placement from the same timestamps.

```json
{
  "fps": 30,
  "bpm": 120,
  "beatZeroSec": 0.058,
  "cues": [
    { "id": "intro_pop", "t": 0.80, "kind": "foley", "asset": "sfx/pop_soft.wav", "gainDb": -10, "sync": "visual_pop" },
    { "id": "pre_drop_whoosh", "t": 4.16, "kind": "whoosh", "asset": "sfx/whoosh_hf_150ms.wav", "gainDb": -6, "sync": "pre_downbeat" },
    { "id": "hero_drop", "t": 4.598, "kind": "impact", "asset": "sfx/sub_impact.wav", "gainDb": -4, "sync": "kick_downbeat" },
    { "id": "ui_tap_1", "t": 8.25, "kind": "ui", "asset": "sfx/tap_muted.wav", "gainDb": -14, "sync": "eighth_note" },
    { "id": "cta_lockup", "t": 51.067, "kind": "impact", "asset": "sfx/logo_resolve.wav", "gainDb": -5, "sync": "kick_downbeat" }
  ]
}
```

**Timing rules when authoring the cue sheet:**
1. **Beat grid formula:** `beat_t(n) = beatZeroSec + n * (60 / bpm)`.
2. **Anticipation offset:** Start visual bursts, sunbursts, or flashes **80–120 ms before** a major kick drop; align the visual peak/settlement to the exact kick frame (±1 frame at 30 fps = ±33 ms).
3. **Whoosh lead-in:** Place the peak of a 120–200 ms whoosh **0–60 ms before** a travel cut or zoom-through so the sound pulls the eye into the next frame.
4. **End-card music hold:** Let the bed carry into the final logo/CTA and fade out only in the last **0.5–1.0 s** (never cut music abruptly 3 seconds early).

## 4. Sourcing Real Royalty-Free Audio

Use real recorded or professionally designed samples — never raw oscillator beeps.
- **Commercial-safe free libraries:** Mixkit (free SFX & stock music), Freesound (filter strictly by `CC0` license for zero-attribution commercial use), Pixabay Audio, Sonniss GDC Game Audio bundles (annual royalty-free packs).
- **Asset hygiene:** Batch-convert all stems to **48 kHz, 24-bit stereo PCM WAV** before mixing so sample-rate mismatches never cause clicks or timing drift:
  ```bash
  ffmpeg -hide_banner -y -i input.mp3 -ar 48000 -ac 2 -c:a pcm_s24le sfx/clean_48k.wav
  ```
- **Phone-first mono compatibility:** Top-performing mobile promos run tight stereo (**side/mid RMS ratio ~0.18–0.35**). Always audition the mix summed to mono (`-af "pan=mono|c0=0.5*c0+0.5*c1"`) so wide stereo whooshes don't phase-cancel on phone speakers.

## 5. Programmatic Mixing & Two-Pass Loudness Mastering (FFmpeg)

### Assemble Bed + Delayed SFX Cues in One Pass
```bash
ffmpeg -hide_banner -y \
  -i audio/bed_48k.wav \
  -i sfx/whoosh_hf_150ms.wav \
  -i sfx/sub_impact.wav \
  -filter_complex "
    [0:a]volume=0.85[bed];
    [1:a]adelay=4160|4160,volume=-6dB[s1];
    [2:a]adelay=4598|4598,volume=-4dB[s2];
    [bed][s1][s2]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.89:attack=5:release=50[out]
  " \
  -map "[out]" -ar 48000 -c:a pcm_s24le out/raw_mix.wav
```
Always set `normalize=0` on `amix` so FFmpeg doesn't silently divide your bed volume by the number of SFX inputs.

### Platform Loudness Targets

| Platform | Target Integrated Loudness | True Peak Ceiling | Recommended LRA |
|---|---|---|---|
| **YouTube / X / LinkedIn / Web** | **−14.0 LUFS** (±0.5 LU) | **≤ −1.0 dBTP** | 2–6 LU |
| **TikTok / Instagram Reels / Shorts** | **−14.0 LUFS** (±0.5 LU) | **≤ −1.0 dBTP** | 2–5 LU |
| **Broadcast (EBU R128 / ATSC A/85)** | **−23.0 / −24.0 LUFS** | **≤ −1.0 / −2.0 dBTP** | 5–10 LU |

### Two-Pass Linear EBU R128 Loudnorm
**Pass 1 — Measure:**
```bash
ffmpeg -hide_banner -i out/raw_mix.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=4:print_format=json" \
  -f null -
```

**Pass 2 — Apply linear gain (plug Pass 1 JSON values):**
```bash
ffmpeg -hide_banner -y -i out/raw_mix.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=4:measured_I=-16.4:measured_LRA=5.2:measured_TP=-2.1:measured_thresh=-27.0:offset=0.1:linear=true:print_format=summary" \
  -ar 48000 -c:a pcm_s24le out/master_48k.wav
```

**Verify final muxed MP4:**
```bash
ffmpeg -hide_banner -i out/final_video.mp4 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 15
```
Confirm `I` is between **−14.5 and −13.5 LUFS**, and True Peak is **≤ −1.0 dBFS**.

## 6. Beat & Onset Extraction (Python / librosa)

Extract a track's exact beat grid and onset timestamps before locking your edit:
```python
import json, librosa, numpy as np

y, sr = librosa.load("audio/bed_48k.wav", sr=48000, mono=True)
tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
beats = librosa.frames_to_time(beat_frames, sr=sr).tolist()
onset_frames = librosa.onset.onset_detect(y=y, sr=sr, delta=0.07, wait=2)
onsets = librosa.frames_to_time(onset_frames, sr=sr).tolist()

out = {
    "bpm": round(float(np.atleast_1d(tempo)[0]), 2),
    "beat_interval_s": round(float(np.median(np.diff(beats))), 3) if len(beats) > 1 else 0,
    "beats": [round(t, 3) for t in beats],
    "onsets": [round(t, 3) for t in onsets],
}
with open("audio_grid.json", "w") as f:
    json.dump(out, f, indent=2)
print(f"BPM={out['bpm']}, beats={len(beats)}, onsets={len(onsets)}")
```

## 7. Layering Blueprints: Impacts, Risers & Sidechain Ducking

### A. Anatomy of a Commercial Hero Impact (3-Layer Stack)
Stack three short stems around the exact cut/drop timestamp `T`:

| Layer | Offset vs. `T` | Frequency Band | Duration | Role |
|---|---:|---|---|---|
| **Reverse Whoosh / Breath** | **`T − 180 ms`** | 1.5–10 kHz | 150–220 ms | Pulls attention into the cut; peaks right at `T − 20 ms` |
| **Transient Snap / Click** | **`T + 0 ms`** | 2–8 kHz | 15–40 ms | Cuts through tiny phone speakers so the hit feels razor-sharp |
| **Sub-Drop / Low Boom** | **`T + 0 ms`** | 35–80 Hz | 200–450 ms | Adds cinematic chest weight on headphones and studio monitors |

### B. Automated Music Ducking Under Voiceover (FFmpeg `sidechaincompress`)
When a piece includes narration, duck the music bed automatically whenever speech is active instead of hand-drawing 40 volume keyframes:
```bash
ffmpeg -hide_banner -y \
  -i audio/bed_48k.wav -i audio/vo_48k.wav \
  -filter_complex "
    [0:a]highpass=f=40,equalizer=f=3000:t=q:w=1.2:g=-2.5[bed_eq];
    [1:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=10:release=80[vo_clean];
    [bed_eq][vo_clean]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=250:makeup=1[bed_ducked];
    [bed_ducked][vo_clean]amix=inputs=2:duration=longest:normalize=0[out]
  " \
  -map "[out]" -ar 48000 -c:a pcm_s24le out/mix_with_vo.wav
```

### C. Frequency Separation Cheat Sheet (Zero Masking)
- **Sub & Kick (30–100 Hz):** Reserve exclusively for the music kick and hero sub-drops; high-pass all UI foley and whooshes above **120 Hz**.
- **Body & Warmth (150–600 Hz):** Keep sparse — muddy whooshes pile up here fast; cut −3 dB around 250–350 Hz if the mix feels boxy.
- **Presence & Clarity (1.5–5 kHz):** Voiceover and UI clicks live here; dip the music bed gently at 3 kHz when narration speaks.
- **Air & Speed (6–14 kHz):** High-frequency whooshes, shimmer swells, and crisp hats — keep peaks controlled below −6 dBFS to prevent ear fatigue.

## 8. Anti-Patterns (Never Do)

- **Synthesized beep/click spam:** Generating raw sine/square blips in Python or WebAudio for every letter or UI card. It sounds like a cheap template and fatigues ears within 3 seconds.
- **Cutting every single move on the kick:** Turns a 30-second launch film into a robotic PowerPoint slideshow. Reserve kick downbeats for hero arrivals and CTA reveals; cut travel moves on off-grid whooshes.
- **Single-pass `loudnorm` on final delivery:** Dynamic single-pass mode pumps quiet intros and crushes transients. Always run two-pass linear `loudnorm`.
- **Hot mastering at −11 LUFS / −0.1 dBFS:** Triggers harsh platform limiting and AAC inter-sample clipping on mobile speakers.
- **Unvaried duplicate SFX:** Repeating the exact same unmodified whoosh 12 times in a row. Always rotate 3–5 samples or shift pitch/trim.
- **Dead-air gaps mid-promo:** Unintended silence (>150 ms) kills momentum unless it is a deliberate pre-drop breath (≤400 ms).
- **Forgetting `normalize=0` in FFmpeg `amix`:** Silently crushes bed loudness whenever you add more SFX inputs.

## 9. Pre-Ship Audio QA Checklist

- [ ] Integrated loudness verified via `ebur128`: **−14.0 LUFS (±0.5 LU)**.
- [ ] True Peak verified on the final AAC-muxed MP4: **≤ −1.0 dBTP** (zero clipping).
- [ ] Mix auditioned in mono: zero vanishing whooshes or hollow phase cancellation.
- [ ] Every hero payoff / logo reveal lands within **±1 frame (±33 ms at 30 fps)** of its cue/kick.
- [ ] Every travel whoosh peaks **0–60 ms before** its cut, never late.
- [ ] Zero raw synthesized beeps; all SFX are real, varied, royalty-free 48 kHz WAV samples.
- [ ] Music bed holds cleanly under the end card and fades smoothly over the final 0.5–1.0 s.
