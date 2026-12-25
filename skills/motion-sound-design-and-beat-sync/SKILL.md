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


### Action-Tied SFX Cutting Rules (GitHub Unwrapped / Duskbot / Trovart)
- **Attach SFX directly to each action's `<Sequence>`:** Keep a named project SFX bank (`whoosh_1/2/3`, `flyby`, `impact`, `landing`, `decelerate`) and place each sound inside the scene/action `<Sequence>` it belongs to, leading transition cuts by **3–6 frames (100–200 ms)** so motion and sound lock together even if scene lengths change.
- **Duskbot pacing discipline:** Open with a sparse Foley cold open, dip briefly (**200–400 ms breath**), then hit the drop. Use **70–210 ms micro-whooshes** for travel cuts — **zero cheesy 2–3 s EDM risers** on fast edits. Travel on the whoosh; land hero arrivals on the kick.
- **Cut music to film length:** Select or edit the music stem so its natural ending matches the exact film duration (never abruptly fade a random track 3 s early). Keep the music running smoothly under the final withheld logo/end card (Trovart rule).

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

## 4A. Intelligent Video-to-Sound Decision Matrix

Before touching FFmpeg or choosing a single file, classify the video's **Visual World** and follow this exact mapping. Never cross-pollinate forbidden families.

| Visual World | Music Bed Family | Primary Foley Family | Ambience Layer | FORBIDDEN MISMATCHES (Never Use) |
|---|---|---|---|---|
| **2D Sumi-Ink / Watercolor / Quiet Anime Storytelling** | `02_zen_acoustic_piano_koto_beds/` | `01_paper_ink_brush_foley/` + `05_air_silk_wind_whooshes/` (soft air/silk) + `06_glass_crystal_ceramic_shimmers/` (delicate crystal chime) + `10_cinematic_impacts_risers_resolves/` (harp resolve) | `09_nature_room_ambience/` (gentle mountain breeze / stream / rain) | Sci-fi synth scores, EDM, heavy sub-bass drops, digital glitches, harsh metallic clicks, cartoon boings |
| **3D Narrative / Fantasy / Architectural Worldbuilding** | `03_cinematic_orchestral_epic_beds/` | `06_glass_crystal_ceramic_shimmers/` (crystal/metallic resonance) + `05_air_silk_wind_whooshes/` (deep spatial pass-by) + `10_cinematic_impacts_risers_resolves/` (warm orchestral swells & resonant gong/bowl resolve) | `09_nature_room_ambience/` (deep cavernous space/obsidian drone + warm temple stillness) | Cartoon pops/boings, lo-fi beats, generic sci-fi loop reuse, tiny UI clicks |
| **Apple / Nothing Minimalist Hardware Product Reveal** | `04_modern_editorial_tech_beds/` (sleek percussive minimal) | `07_tactile_ui_hardware_clicks/` (camera shutters, metallic detents) + `06_glass_crystal_ceramic_shimmers/` (pure glass/metal) + `05_air_silk_wind_whooshes/` (clean air swish) | Subtle studio room tone or clean silence between hits | Fantasy orchestration, comic boings, busy folk guitar |
| **UI / App / SaaS Showcase (Linear Style)** | `04_modern_editorial_tech_beds/` (minimal pulse / clean editorial) | `07_tactile_ui_hardware_clicks/` (clean UI taps, laptop typing, modern switch) + `05_air_silk_wind_whooshes/` (soft swish / fast whip) | None (clean modern mix) | Heavy movie trailer booms, dark horror drones, orchestral swells |
| **2D Playful / Explainer / Duolingo-Style** | `04_modern_editorial_tech_beds/` (upbeat groove / warm lo-fi) | `08_2d_playful_pop_cartoon_foley/` (cork pops, bubble bloops, marimba dings, comic swishes) + `07_tactile_ui_hardware_clicks/` | None or light airy room tone | Dark cavernous drones, somber solo cello, dramatic trailer risers |

## 4B. Mandatory Zero-Repetition Rotation Rule

1. **Track Every Used Asset:** Always log every music bed, ambience, and SFX file used in `/workspace/motion-lab/audio-library/usage_log.json`.
2. **Zero Consecutive or Batch Reuse:** Never reuse the same music bed across consecutive videos or across deliverables in the same batch. Two shorts delivered together (e.g., a 2D ink short and a 3D narrative short) must have **zero overlapping audio files** (`len(set_a & set_b) == 0`).
3. **Zero Legacy Recycling & Zero AI/Synth Beeps:** Never pull recycled stems from `/workspace/opensea-mobile-video/assets/audio/src/` and never synthesize sine/square/noise beeps in Python/FFmpeg. Always use real, human-recorded or real-instrument royalty-free files verified with `ffprobe` + `volumedetect`.
4. **Never Copy-Paste Audio Scripts:** Every new project gets a fresh cue sheet written from its own visual contact sheet and cut timestamps.

## 4C. Verified Local Royalty-Free Audio Library (60 Real Files)

All files live in `/workspace/motion-lab/audio-library/` with full metadata, SHA256 hashes, durations, and loudness metrics in `/workspace/motion-lab/audio-library/manifest.json`.

### 1. Paper, Ink & Brush Foley (`01_paper_ink_brush_foley/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/ink_water_drop_cave.mp3` | sfx | 2.04s | Pure resonant liquid drop blooming into stillness | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3179/3179-preview.mp3) |
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/page_turn_single.mp3` | sfx | 0.5s | Crisp single page turn on heavy matte stock | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1104/1104-preview.mp3) |
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/paper_quick_movement.mp3` | sfx | 0.94s | Light crisp paper flutter like origami wings catching air | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2380/2380-preview.mp3) |
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/paper_slide.mp3` | sfx | 1.12s | Tactile archival paper sliding smoothly across a wooden desk | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1530/1530-preview.mp3) |
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/writing_pencil_stroke.mp3` | sfx | 1.91s | Organic dry graphite/brush stroke texture across textured paper | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3194/3194-preview.mp3) |
| `/workspace/motion-lab/audio-library/01_paper_ink_brush_foley/writing_scribble_paper.mp3` | sfx | 1.23s | Expressive calligraphy/sketch stroke movement on paper | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2369/2369-preview.mp3) |

### 2. Zen Acoustic, Piano & Meditative Beds (`02_zen_acoustic_piano_koto_beds/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/forest_mist_whispers.mp3` | music_bed | 150.94s | Meditative zen ambient acoustic soundscape with airy calm | [Mixkit](https://assets.mixkit.co/music/148/148.mp3) |
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/piano_reflections.mp3` | music_bed | 198.9s | Serene solo acoustic piano with warm natural room decay | [Mixkit](https://assets.mixkit.co/music/22/22.mp3) |
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/relaxing_in_nature.mp3` | music_bed | 97.07s | Soft acoustic guitar and warm pastoral harmonic bed | [Mixkit](https://assets.mixkit.co/music/522/522.mp3) |
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/secret_garden.mp3` | music_bed | 153.05s | Delicate acoustic strings and harp with gentle organic phrasing | [Mixkit](https://assets.mixkit.co/music/595/595.mp3) |
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/serene_view.mp3` | music_bed | 113.97s | Warm tranquil acoustic melody with unhurried breathing room | [Mixkit](https://assets.mixkit.co/music/443/443.mp3) |
| `/workspace/motion-lab/audio-library/02_zen_acoustic_piano_koto_beds/spirit_in_the_woods.mp3` | music_bed | 113.21s | Peaceful contemplative eastern-tinged nature ambient bed | [Mixkit](https://assets.mixkit.co/music/139/139.mp3) |

### 3. Cinematic Orchestral & Epic Beds (`03_cinematic_orchestral_epic_beds/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/discover_orchestra.mp3` | music_bed | 144.04s | Warm uplifting orchestral strings building from quiet wonder to golden light | [Mixkit](https://assets.mixkit.co/music/587/587.mp3) |
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/drawing_the_sky.mp3` | music_bed | 206.58s | Expansive golden cinematic orchestra with soaring strings and noble warmth | [Mixkit](https://assets.mixkit.co/music/606/606.mp3) |
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/possible_dreams.mp3` | music_bed | 159.35s | Noble emotional strings with hopeful cinematic swell | [Mixkit](https://assets.mixkit.co/music/599/599.mp3) |
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/silent_descent.mp3` | music_bed | 160.42s | Atmospheric dark piano and brooding strings for obsidian-to-light arcs | [Mixkit](https://assets.mixkit.co/music/614/614.mp3) |
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/skyline_orchestral.mp3` | music_bed | 205.9s | Lush classical orchestral strings with refined architectural grandeur | [Mixkit](https://assets.mixkit.co/music/601/601.mp3) |
| `/workspace/motion-lab/audio-library/03_cinematic_orchestral_epic_beds/vastness_cinema.mp3` | music_bed | 229.85s | Deep minimalist atmospheric cinema score with wide spatial resonance | [Mixkit](https://assets.mixkit.co/music/184/184.mp3) |

### 4. Modern Editorial, Tech & Lo-Fi Beds (`04_modern_editorial_tech_beds/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/cat_walk_groove.mp3` | music_bed | 124.03s | Upbeat crisp percussive groove for playful 2D explainers and social ads | [Mixkit](https://assets.mixkit.co/music/371/371.mp3) |
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/close_up_tech.mp3` | music_bed | 95.14s | Refined modern product-launch rhythmic pulse with clean transients | [Mixkit](https://assets.mixkit.co/music/1167/1167.mp3) |
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/deep_urban.mp3` | music_bed | 288.73s | Crisp modern rhythmic editorial groove with clean low-end focus | [Mixkit](https://assets.mixkit.co/music/623/623.mp3) |
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/hazy_after_hours.mp3` | music_bed | 127.22s | Clean lo-fi editorial beat with warm Rhodes/keys texture | [Mixkit](https://assets.mixkit.co/music/132/132.mp3) |
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/minimal_emotion.mp3` | music_bed | 120.08s | Sleek minimalist modern pulse suited for Apple/Linear UI & hardware showcases | [Mixkit](https://assets.mixkit.co/music/160/160.mp3) |
| `/workspace/motion-lab/audio-library/04_modern_editorial_tech_beds/sleepy_cat_lofi.mp3` | music_bed | 119.16s | Warm chill lo-fi beat for approachable explainers and tutorials | [Mixkit](https://assets.mixkit.co/music/135/135.mp3) |

### 5. Air, Silk & Wind Whooshes (`05_air_silk_wind_whooshes/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/air_woosh_soft.mp3` | sfx | 2.35s | Soft natural air swish with smooth high-frequency taper | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3) |
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/cinematic_tunnel_reverb_woosh.mp3` | sfx | 6.79s | Deep resonant spatial sweep for dark-to-light 3D reveals | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1486/1486-preview.mp3) |
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/cinematic_wind_swoosh.mp3` | sfx | 1.49s | Deep atmospheric wind pass-by for large-scale 3D camera moves | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1471/1471-preview.mp3) |
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/fast_whoosh_transition.mp3` | sfx | 1.8s | Crisp fast editorial whip-pan whoosh for snappy cuts | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3) |
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/short_wind_swoosh.mp3` | sfx | 1.44s | Delicate silk/ink ribbon breeze sweep for graceful 2D transitions | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1461/1461-preview.mp3) |
| `/workspace/motion-lab/audio-library/05_air_silk_wind_whooshes/transition_windy_swoosh.mp3` | sfx | 3.24s | Organic wind gust sweep carrying motion across overlapping scene cuts | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1474/1474-preview.mp3) |

### 6. Glass, Crystal & Ceramic Shimmers (`06_glass_crystal_ceramic_shimmers/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/ceramic_bowl_placed.mp3` | sfx | 1.15s | Grounded tactile ceramic/stone contact sound | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1799/1799-preview.mp3) |
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/crystal_chime.mp3` | sfx | 2.04s | Delicate pure crystal shimmer for light glints on glasses or gold | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3108/3108-preview.mp3) |
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/glass_hitting_metal.mp3` | sfx | 0.6s | Crisp metallic-glass micro-clink for floating obsidian/metallic shards | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2183/2183-preview.mp3) |
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/relaxing_bell_chime.mp3` | sfx | 1.72s | Warm serene harmonic bell chime with gentle decay | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3109/3109-preview.mp3) |
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/wind_chimes_delicate.mp3` | sfx | 2.48s | Airy shimmering wind chimes for golden light and serene studio reveals | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2014/2014-preview.mp3) |
| `/workspace/motion-lab/audio-library/06_glass_crystal_ceramic_shimmers/wine_glass_clink.mp3` | sfx | 1.23s | Pure resonant glass harmonic clink for crystal/optics highlights | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2936/2936-preview.mp3) |

### 7. Tactile UI & Hardware Clicks (`07_tactile_ui_hardware_clicks/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/camera_shutter_click.mp3` | sfx | 0.39s | Precision mechanical camera shutter snap for hardware & frame locks | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1133/1133-preview.mp3) |
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/cool_interface_click.mp3` | sfx | 0.24s | Subtle damped interface click tone for modern web apps | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2568/2568-preview.mp3) |
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/laptop_keyboard_typing.mp3` | sfx | 19.67s | Authentic laptop keystrokes for live coding & prompt-bar UI demos | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2531/2531-preview.mp3) |
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/modern_tech_select.mp3` | sfx | 0.55s | Sleek modern hardware/UI switch confirmation | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3124/3124-preview.mp3) |
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/select_click_clean.mp3` | sfx | 1.15s | Clean minimalist tactile UI tap for buttons and cursor selections | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1109/1109-preview.mp3) |
| `/workspace/motion-lab/audio-library/07_tactile_ui_hardware_clicks/vintage_camera_shutter.mp3` | sfx | 1.2s | Rich tactile mechanical shutter with metallic spring detent | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1438/1438-preview.mp3) |

### 8. 2D Playful Pop & Explainer Foley (`08_2d_playful_pop_cartoon_foley/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/boing_hit_playful.mp3` | sfx | 1.28s | Elastic cartoon bounce for exaggerated squash-and-stretch 2D gags | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2894/2894-preview.mp3) |
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/bubble_pop_alert.mp3` | sfx | 0.42s | Crisp playful bubble bloop for chat/notification explainers | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2357/2357-preview.mp3) |
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/explainer_pop_whoosh.mp3` | sfx | 0.21s | Snappy light comic swish + pop for 2D motion graphics | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3005/3005-preview.mp3) |
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/long_cork_pop.mp3` | sfx | 0.52s | Playful organic pop for 2D badge/icon/character entrances | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2358/2358-preview.mp3) |
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/magic_marimba_ding.mp3` | sfx | 3.37s | Bright real wooden marimba flourish for rewarding explainer beats | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2820/2820-preview.mp3) |
| `/workspace/motion-lab/audio-library/08_2d_playful_pop_cartoon_foley/soap_bubble_bloop.mp3` | sfx | 1.18s | Soft organic bubble bloop for playful 2D shape morphs | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2925/2925-preview.mp3) |

### 9. Nature & Room Ambience (`09_nature_room_ambience/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/breeze_through_trees.mp3` | ambience | 14.37s | Soft organic outdoor breeze rustling leaves for peaceful stillness | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2427/2427-preview.mp3) |
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/deep_space_soundscape.mp3` | ambience | 66.09s | Deep cavernous obsidian room/space atmosphere for dark 3D worldbuilding | [Mixkit](https://assets.mixkit.co/active_storage/sfx/653/653-preview.mp3) |
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/light_rain_loop.mp3` | ambience | 15.05s | Quiet steady light rainfall for contemplative mood beds | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2393/2393-preview.mp3) |
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/morning_birds_air.mp3` | ambience | 209.76s | Gentle dawn stillness with distant birds for warm studio/temple scenes | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2472/2472-preview.mp3) |
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/mountain_wind_top.mp3` | ambience | 31.84s | Gentle high-altitude mountain air for serene ink & landscape worlds | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1267/1267-preview.mp3) |
| `/workspace/motion-lab/audio-library/09_nature_room_ambience/water_flowing_ambience.mp3` | ambience | 51.04s | Calm continuous stream trickle for zen garden and nature storytelling | [Mixkit](https://assets.mixkit.co/active_storage/sfx/3126/3126-preview.mp3) |

### 10. Cinematic Impacts, Risers & Resolves (`10_cinematic_impacts_risers_resolves/`)

| Local Path | Type | Duration | Sonic Character | Source |
|---|---|---|---|---|
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/cinematic_trailer_riser.mp3` | sfx | 2.61s | Building cinematic tension riser leading into a major visual reveal | [Mixkit](https://assets.mixkit.co/active_storage/sfx/790/790-preview.mp3) |
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/cinematic_whoosh_deep_impact.mp3` | sfx | 4.1s | Deep sub-bass boom impact with controlled air sweep | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3) |
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/epic_orchestra_transition.mp3` | sfx | 7.16s | Warm sweeping orchestral swell for golden-light 3D act transitions | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2290/2290-preview.mp3) |
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/long_clock_gong_resolve.mp3` | sfx | 9.69s | Deep dignified resonant gong tail for dark obsidian finale lockups | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1067/1067-preview.mp3) |
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/metal_bowl_resonant_hit.mp3` | sfx | 1.07s | Organic singing-bowl / resonant metal strike for contemplative punctuation | [Mixkit](https://assets.mixkit.co/active_storage/sfx/1842/1842-preview.mp3) |
| `/workspace/motion-lab/audio-library/10_cinematic_impacts_risers_resolves/relaxing_harp_sweep_resolve.mp3` | sfx | 6.37s | Delicate warm acoustic harp harmonic sweep for serene 2D/ink resolves | [Mixkit](https://assets.mixkit.co/active_storage/sfx/2628/2628-preview.mp3) |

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

## 8. Complete 120-Cue Motion Design Sound Effects Reference

## Verified Royalty-Free & CC0 Source Libraries

| Library | URL | License | Commercial Use | Attribution | Best Categories |
|---|---|---|---|---|---|
| **Mixkit Sound Effects** | `https://mixkit.co/free-sound-effects/` | Mixkit Sound Effects Free License | Yes (in End Products; no standalone redistribution) | Not required | Whooshes, transitions, UI clicks, pops, risers, stingers |
| **Pixabay Sound Effects** | `https://pixabay.com/sound-effects/` | Pixabay Content License (130,000+ SFX) | Yes (check individual Content ID flags) | Not required | Impacts, sub-drops, foley, paper/pencil, ambience, glitches |
| **Freesound (CC0 filter)** | `https://freesound.org/` (filter: `Creative Commons 0`) | CC0 1.0 Public Domain | Yes | Not required (CC0 only) | Organic foley, camera shutters, ink/paper, room tone, glass/metal |
| **Sonniss GDC Game Audio Bundles** | `https://sonniss.com/gameaudiogdc/` & `https://gdc.sonniss.com/` | Sonniss GDC Royalty-Free License (7+ GB/yr, 2015–2026 archives) | Yes (unlimited projects, lifetime) | Not required | Cinema impacts, 3D servos, mechanical gears, glass/crystal, risers, studio foley |
| **Wyzowl SFX Kit (GitHub)** | `https://github.com/wyzowl/sfx-kit` | Open / Free for video production | Yes (verify repo LICENSE) | Check repo | Curated motion whooshes, UI taps, foley, sub-drops with pre-measured sync points |
| **Zapsplat** | `https://www.zapsplat.com/` | Standard Free (attribution) / Pro (no attribution) | Yes | Required on free tier | Cartoon pops/boings, UI haptics, shutters, countdown ticks |
| **BBC Sound Effects Archive** | `https://sound-effects.bbcrewind.co.uk/` | **BBC RemArc License (non-commercial / personal / educational only)** | **No** (commercial requires Pro Sound Effects license) | Required | Reference study, personal/educational foley, room tones, mechanical beds |
| **Epidemic Sound / Artlist** | `https://www.epidemicsound.com/` / `https://artlist.io/` | Paid subscription commercial license | Yes (while subscribed) | Not required | Broadcast-ready risers, modern Apple/Linear UI haptics, trailer hits |

> **Licensing rule:** For commercial client work and public templates, pull exclusively from **CC0 (Freesound CC0)**, **Sonniss GDC Bundles**, **Mixkit Free SFX**, **Pixabay SFX**, or a paid **Epidemic/Artlist/Zapsplat Pro** license. Never ship BBC RemArc files in commercial ads without clearing through Pro Sound Effects.

---

## Global Sync & Mixing Conventions

- **Visual Sync Offset:** Negative values (`-120 ms`) mean the audio cue **starts before** the visual cut or keyframe peak so the sound's transient crest lands *on* the cut. `0 ms` means the sound's attack locks directly to frame 0 of the visual contact/impact.
- **SFX-Led Cutting (Duskbot / GitHub Unwrapped rule):** On high-velocity edits, use **70–210 ms micro-whooshes** to *carry* motion across the cut (travel on the whoosh, land on the kick/impact). Avoid cheesy 3-second EDM risers on short cuts.
- **Mixing dBFS Range:** Pre-master cue levels relative to a **-20 to -16 dBFS** music bed, targeting a final two-pass EBU R128 master of **-14.0 LUFS (±0.5 LU)** and **≤ -1.0 dBTP**.

---

## 1. Whooshes & Air Sweeps (12 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| W01 | **Micro Whip Pan** (`whoosh_micro_whip`) | 400 Hz – 6.0 kHz | 70 – 130 ms | -14 to -10 dBFS | -60 ms pre-cut (peak at cut) | `"fast whip pan" OR "short whoosh"` — Mixkit, Wyzowl SFX Kit, Pixabay |
| W02 | **Silk Air Swoosh** (`whoosh_silk_air`) | 250 Hz – 5.0 kHz | 140 – 240 ms | -16 to -12 dBFS | -100 ms pre-cut | `"soft air whoosh" OR "silk swoosh"` — Mixkit, Freesound CC0, Sonniss GDC |
| W03 | **Sub-Weighted Whoosh** (`whoosh_sub_heavy`) | 45 Hz – 1.8 kHz | 220 – 400 ms | -12 to -8 dBFS | -160 ms pre-cut | `"deep cinematic whoosh" OR "bass swoosh"` — Pixabay, Sonniss GDC, Epidemic |
| W04 | **Metallic Blade Swipe** (`whoosh_metal_swipe`) | 800 Hz – 9.0 kHz | 120 – 220 ms | -15 to -11 dBFS | -80 ms pre-cut | `"metallic whoosh" OR "blade swipe"` — Sonniss GDC, Freesound CC0, Zapsplat |
| W05 | **Paper / Card Flip Whoosh** (`whoosh_paper_flip`) | 500 Hz – 7.5 kHz | 90 – 180 ms | -16 to -12 dBFS | -50 ms pre-cut | `"paper whoosh" OR "card flip swipe"` — Freesound CC0, Wyzowl SFX Kit, Pixabay |
| W06 | **Reverse Suction Pull** (`whoosh_reverse_pull`) | 150 Hz – 4.5 kHz | 180 – 350 ms | -14 to -10 dBFS | -250 ms pre-cut (cuts dry at 0 ms) | `"reverse whoosh" OR "suction transition"` — Mixkit, Pixabay, Sonniss GDC |
| W07 | **Doppler Camera Flyby** (`whoosh_doppler_flyby`) | 90 Hz – 4.0 kHz | 300 – 550 ms | -13 to -9 dBFS | -220 ms pre-pass (crest at camera) | `"flyby whoosh" OR "doppler pass by"` — Sonniss GDC, Freesound CC0, Pixabay |
| W08 | **Zoom-Through Portal Sweep** (`whoosh_portal_zoom`) | 60 Hz – 6.5 kHz | 260 – 480 ms | -12 to -8 dBFS | -200 ms pre-cut | `"zoom transition whoosh" OR "portal sweep"` — Mixkit, Pixabay, Artlist |
| W09 | **Cloth / Fabric Flick** (`whoosh_cloth_flick`) | 300 Hz – 5.5 kHz | 110 – 190 ms | -17 to -13 dBFS | -70 ms pre-cut | `"cloth whoosh" OR "fabric flick"` — Freesound CC0, Sonniss GDC, Wyzowl |
| W10 | **Liquid / Glassy Glide** (`whoosh_glass_glide`) | 600 Hz – 8.5 kHz | 180 – 320 ms | -16 to -12 dBFS | -120 ms pre-cut | `"airy glass swoosh" OR "smooth ui glide"` — Pixabay, Epidemic, Mixkit |
| W11 | **Double-Tap Whip Cut** (`whoosh_double_whip`) | 350 Hz – 6.0 kHz | 180 – 280 ms | -14 to -10 dBFS | -90 ms pre-cut (2nd peak on arrival) | `"double whoosh" OR "quick swipe transition"` — Mixkit, Zapsplat, Pixabay |
| W12 | **Decelerate Air Brake** (`whoosh_decelerate`) | 120 Hz – 2.8 kHz | 250 – 420 ms | -15 to -11 dBFS | 0 ms on ease-out settle | `"slow down whoosh" OR "air brake settle"` — Sonniss GDC, Freesound CC0 |

---

## 2. Risers, Swells & Tension Builders (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| R01 | **Short Breath Swell** (`riser_breath_short`) | 300 Hz – 5.0 kHz | 400 – 800 ms | -16 to -12 dBFS | -600 ms pre-cut (mute at 0 ms) | `"short airy riser" OR "breath swell"` — Mixkit, Pixabay, Freesound CC0 |
| R02 | **Reverse Cymbal Wash** (`riser_rev_cymbal`) | 1.2 kHz – 12.0 kHz | 800 – 1,800 ms | -15 to -11 dBFS | -1,200 ms pre-drop | `"reverse cymbal swell" OR "cymbal riser"` — Freesound CC0, Mixkit, Pixabay |
| R03 | **Sub-Bass Pitch Climb** (`riser_sub_climb`) | 35 Hz – 250 Hz | 1,000 – 2,200 ms | -13 to -9 dBFS | -1,500 ms pre-impact | `"sub bass riser" OR "low tension build"` — Sonniss GDC, Pixabay, Epidemic |
| R04 | **String / Pad Harmonic Swell** (`riser_string_swell`) | 200 Hz – 4.5 kHz | 1,200 – 2,500 ms | -16 to -12 dBFS | -1,800 ms pre-reveal | `"cinematic string riser" OR "orchestral swell"` — Pixabay, Sonniss GDC, Artlist |
| R05 | **Filtered White-Noise Sweep** (`riser_noise_filter`) | 400 Hz – 10.0 kHz | 600 – 1,400 ms | -18 to -14 dBFS | -1,000 ms pre-drop | `"white noise sweep" OR "uplifter short"` — Mixkit, Pixabay, Zapsplat |
| R06 | **Metallic Scrape Tension** (`riser_metal_scrape`) | 700 Hz – 8.0 kHz | 900 – 2,000 ms | -17 to -13 dBFS | -1,400 ms pre-cut | `"metallic tension riser" OR "bowed metal swell"` — Sonniss GDC, Freesound CC0 |
| R07 | **Reverse Piano Chord** (`riser_rev_piano`) | 180 Hz – 3.8 kHz | 900 – 1,600 ms | -15 to -11 dBFS | -1,200 ms pre-title | `"reverse piano swell" OR "piano transition"` — Freesound CC0, Pixabay, Mixkit |
| R08 | **Shepard / Synth Pitch Ramp** (`riser_synth_ramp`) | 120 Hz – 6.0 kHz | 800 – 1,800 ms | -15 to -11 dBFS | -1,200 ms pre-drop | `"synth pitch riser" OR "tech build up"` — Mixkit, Pixabay, Epidemic |
| R09 | **Vacuum Cutout Dip** (`riser_vacuum_dip`) | 80 Hz – 3.0 kHz | 250 – 500 ms | -14 to -10 dBFS | -350 ms pre-drop (2-frame silence before hit) | `"suck back riser" OR "pre-drop vacuum"` — Sonniss GDC, Pixabay, Artlist |
| R10 | **Accelerating Pulse Riser** (`riser_pulse_accel`) | 200 Hz – 4.0 kHz | 1,000 – 2,000 ms | -14 to -10 dBFS | -1,500 ms pre-launch | `"accelerating riser" OR "heartbeat tension build"` — Sonniss GDC, Pixabay |

---

## 3. Sub-Drops, Hits & Cinema Impacts (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| I01 | **Clean 808 Sub-Drop** (`impact_sub_drop`) | 30 Hz – 110 Hz | 600 – 1,400 ms | -10 to -6 dBFS | 0 ms on hero arrival | `"sub bass drop" OR "808 sub drop"` — Mixkit, Pixabay, Wyzowl SFX Kit |
| I02 | **Cinema Braam / Low Boom** (`impact_cinema_boom`) | 35 Hz – 600 Hz | 900 – 2,200 ms | -9 to -5 dBFS | 0 ms on title lock | `"cinematic boom" OR "trailer impact"` — Sonniss GDC, Pixabay, Mixkit |
| I03 | **Tight Kick-Thud Hit** (`impact_kick_thud`) | 50 Hz – 350 Hz | 120 – 260 ms | -10 to -7 dBFS | 0 ms on beat cut | `"punchy thud" OR "tight bass hit"` — Wyzowl SFX Kit, Freesound CC0, Pixabay |
| I04 | **Metallic Anvil / Clang Slam** (`impact_metal_slam`) | 120 Hz – 7.5 kHz | 400 – 1,100 ms | -11 to -7 dBFS | 0 ms on 3D metal lock | `"metallic impact" OR "heavy metal hit"` — Sonniss GDC, Freesound CC0, Pixabay |
| I05 | **Organic Wood / Desk Thump** (`impact_wood_thump`) | 70 Hz – 900 Hz | 110 – 240 ms | -13 to -9 dBFS | 0 ms on card land | `"wooden thump" OR "table knock foley"` — Freesound CC0, Sonniss GDC, Zapsplat |
| I06 | **Dry Snare / Whip Crack Hit** (`impact_whip_crack`) | 250 Hz – 9.0 kHz | 90 – 200 ms | -11 to -8 dBFS | 0 ms on sharp flash cut | `"sharp impact crack" OR "snappy hit"` — Sonniss GDC, Pixabay, Mixkit |
| I07 | **Deep Taiko / War Drum** (`impact_taiko_hit`) | 45 Hz – 1.2 kHz | 450 – 1,100 ms | -10 to -6 dBFS | 0 ms on chapter change | `"taiko drum hit" OR "epic drum impact"` — Freesound CC0, Pixabay, Sonniss GDC |
| I08 | **Soft Pillow / Matte Drop** (`impact_matte_drop`) | 60 Hz – 500 Hz | 140 – 280 ms | -14 to -10 dBFS | 0 ms on UI card settle | `"soft thud" OR "muted drop"` — Wyzowl SFX Kit, Freesound CC0, Mixkit |
| I09 | **3-Layer Hero Impact Stack** (`impact_hero_stack`) | 35 Hz – 8.0 kHz | 700 – 1,600 ms | -8 to -5 dBFS | 0 ms (transient + body + sub) | `"layered trailer hit" OR "mega impact"` — Sonniss GDC, Pixabay, Epidemic |
| I10 | **Damped Glass / Stone Settle** (`impact_stone_settle`) | 90 Hz – 2.5 kHz | 180 – 380 ms | -13 to -9 dBFS | 0 ms on monolith land | `"heavy stone thud" OR "monolith land"` — Sonniss GDC, Freesound CC0 |

---

## 4. UI, Clicks, Taps & Haptics (12 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| U01 | **Apple-Style Taptic Tick** (`ui_taptic_tick`) | 800 Hz – 4.5 kHz | 15 – 45 ms | -16 to -12 dBFS | 0 ms on toggle/snap | `"haptic tick" OR "subtle ui tap"` — Wyzowl SFX Kit, Mixkit, Freesound CC0 |
| U02 | **Crisp Mouse Click** (`ui_mouse_click`) | 1.2 kHz – 8.0 kHz | 25 – 60 ms | -15 to -11 dBFS | 0 ms on cursor press | `"mouse click clean" OR "single click"` — Freesound CC0, Mixkit, Pixabay |
| U03 | **Soft Silicone Button Tap** (`ui_silicone_tap`) | 400 Hz – 3.2 kHz | 35 – 75 ms | -16 to -12 dBFS | 0 ms on button depress | `"soft button press" OR "ui tap muted"` — Wyzowl SFX Kit, Pixabay, Mixkit |
| U04 | **Toggle Switch On/Off** (`ui_toggle_switch`) | 600 Hz – 5.5 kHz | 45 – 95 ms | -15 to -11 dBFS | 0 ms on state flip | `"ui toggle switch" OR "interface switch"` — Mixkit, Wyzowl SFX Kit, Zapsplat |
| U05 | **Mechanical Keycap Thock** (`ui_keycap_thock`) | 220 Hz – 4.2 kHz | 40 – 85 ms | -16 to -12 dBFS | 0 ms per typed char | `"mechanical keyboard thock" OR "single key press"` — Freesound CC0, Pixabay |
| U06 | **Hover Micro-Blop** (`ui_hover_blop`) | 500 Hz – 2.8 kHz | 30 – 65 ms | -20 to -16 dBFS | 0 ms on hover highlight | `"subtle hover sound" OR "minimal ui blip"` — Mixkit, Wyzowl SFX Kit |
| U07 | **Modal Card Slide-In** (`ui_modal_slide`) | 350 Hz – 4.0 kHz | 90 – 160 ms | -17 to -13 dBFS | -40 ms pre-settle | `"ui slide transition" OR "soft card pop"` — Mixkit, Pixabay, Epidemic |
| U08 | **Success Checkmark Ping** (`ui_success_ping`) | 900 Hz – 6.5 kHz | 160 – 340 ms | -14 to -10 dBFS | 0 ms on check stroke end | `"minimal success chime" OR "ui confirm ping"` — Mixkit, Pixabay, Zapsplat |
| U09 | **Notification Bubble Pop** (`ui_notif_pop`) | 450 Hz – 4.5 kHz | 80 – 150 ms | -15 to -11 dBFS | 0 ms on toast appear | `"message notification pop" OR "bubble pop ui"` — Mixkit, Pixabay, Freesound CC0 |
| U10 | **Scroll Wheel Ratchet** (`ui_scroll_ratchet`) | 700 Hz – 5.0 kHz | 20 – 45 ms | -19 to -15 dBFS | 0 ms per detent tick | `"scroll wheel click" OR "dial ratchet"` — Freesound CC0, Sonniss GDC, Wyzowl |
| U11 | **Drag-and-Drop Snap** (`ui_drop_snap`) | 300 Hz – 3.8 kHz | 50 – 110 ms | -15 to -11 dBFS | 0 ms on magnetic lock | `"ui snap" OR "magnetic click lock"` — Wyzowl SFX Kit, Mixkit, Pixabay |
| U12 | **Soft Error / Reject Buzz** (`ui_reject_double`) | 180 Hz – 1.6 kHz | 110 – 190 ms | -15 to -11 dBFS | 0 ms on shake frame 1 | `"subtle ui error" OR "muted double thud"` — Mixkit, Pixabay, Zapsplat |

---

## 5. Mechanical, Camera Shutters, Gears & 3D Servos (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| M01 | **DSLR Mechanical Shutter** (`mech_camera_shutter`) | 400 Hz – 9.5 kHz | 90 – 180 ms | -13 to -9 dBFS | 0 ms on freeze-frame cut | `"camera shutter click" OR "dslr shutter"` — Freesound CC0, Mixkit, Pixabay |
| M02 | **35mm Film Advance / Gate** (`mech_film_advance`) | 300 Hz – 6.5 kHz | 150 – 320 ms | -16 to -12 dBFS | -60 ms pre-cut | `"film camera wind" OR "35mm projector click"` — Freesound CC0, Sonniss GDC |
| M03 | **Precision Lens Focus Whir** (`mech_lens_focus`) | 250 Hz – 3.8 kHz | 180 – 420 ms | -18 to -14 dBFS | 0 ms on DoF rack start | `"camera lens motor" OR "autofocus whir"` — Freesound CC0, Sonniss GDC |
| M04 | **Micro 3D Servo Whir** (`mech_servo_micro`) | 300 Hz – 5.5 kHz | 160 – 380 ms | -16 to -12 dBFS | 0 ms on robotic hinge move | `"small servo motor" OR "robotic actuator"` — Sonniss GDC, Freesound CC0, Pixabay |
| M05 | **Heavy Hydraulic Lock** (`mech_hydraulic_lock`) | 70 Hz – 3.5 kHz | 220 – 480 ms | -13 to -9 dBFS | 0 ms on 3D chassis seat | `"hydraulic latch" OR "heavy mechanical lock"` — Sonniss GDC, Pixabay |
| M06 | **Watch Escapement Gear** (`mech_watch_gear`) | 1.5 kHz – 10.0 kHz | 80 – 220 ms | -18 to -14 dBFS | 0 ms on micro rotation | `"watch mechanism" OR "clockwork gears"` — Freesound CC0, Sonniss GDC |
| M07 | **Aluminum Latch Snap** (`mech_metal_latch`) | 600 Hz – 8.5 kHz | 60 – 130 ms | -14 to -10 dBFS | 0 ms on lid/bezel close | `"metal latch click" OR "precision snap"` — Sonniss GDC, Freesound CC0 |
| M08 | **Pneumatic Air Release** (`mech_air_hiss`) | 900 Hz – 11.0 kHz | 180 – 420 ms | -17 to -13 dBFS | +20 ms post-lock settle | `"pneumatic hiss" OR "air valve release"` — Sonniss GDC, Freesound CC0, Pixabay |
| M09 | **Rotary Dial Detent Series** (`mech_rotary_dial`) | 500 Hz – 6.0 kHz | 150 – 400 ms | -16 to -12 dBFS | 0 ms synced to rotation | `"rotary switch" OR "metal dial turn"` — Freesound CC0, Sonniss GDC |
| M10 | **Magnetic Chassis Clack** (`mech_magnet_clack`) | 350 Hz – 6.5 kHz | 55 – 115 ms | -13 to -9 dBFS | 0 ms on MagSafe/module snap | `"magnet snap" OR "magnetic click"` — Freesound CC0, Wyzowl SFX Kit |

---

## 6. Paper, Pencil, Ink Brush & Editorial Foley (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| F01 | **Graphite Pencil Sketch Stroke** (`foley_pencil_stroke`) | 1.0 kHz – 10.0 kHz | 180 – 520 ms | -17 to -13 dBFS | 0 ms on SVG draw-on start | `"pencil writing paper" OR "graphite sketch"` — Freesound CC0, Pixabay, Zapsplat |
| F02 | **Fountain / Ink Nib Scratch** (`foley_ink_nib`) | 1.5 kHz – 11.5 kHz | 140 – 380 ms | -18 to -14 dBFS | 0 ms on ink line reveal | `"fountain pen scratch" OR "ink pen draw"` — Freesound CC0, Sonniss GDC |
| F03 | **Sumi / Wet Brush Sweep** (`foley_brush_sweep`) | 450 Hz – 6.5 kHz | 200 – 460 ms | -16 to -12 dBFS | -40 ms pre-stroke crest | `"paint brush stroke" OR "calligraphy brush"` — Freesound CC0, Pixabay |
| F04 | **Highlighter Marker Swipe** (`foley_marker_swipe`) | 600 Hz – 7.0 kHz | 220 – 420 ms | -15 to -11 dBFS | 0 ms on highlight wipe | `"marker on paper" OR "highlighter swipe"` — Freesound CC0, Mixkit, Pixabay |
| F05 | **Heavy Stock Page Turn** (`foley_page_turn`) | 350 Hz – 8.0 kHz | 240 – 500 ms | -15 to -11 dBFS | -90 ms pre-scene flip | `"page turn paper" OR "book page flip"` — Freesound CC0, Mixkit, Pixabay |
| F06 | **Paper Tear / Collage Rip** (`foley_paper_rip`) | 500 Hz – 9.5 kHz | 160 – 380 ms | -14 to -10 dBFS | 0 ms on cutout reveal | `"paper rip" OR "cardboard tear"` — Freesound CC0, Pixabay, Zapsplat |
| F07 | **Paper Crumple / Texture** (`foley_paper_crumple`) | 600 Hz – 10.0 kHz | 200 – 450 ms | -17 to -13 dBFS | 0 ms on paper morph | `"paper crumple" OR "crinkle foley"` — Freesound CC0, Pixabay |
| F08 | **Cardstock Desk Slide** (`foley_card_slide`) | 300 Hz – 5.5 kHz | 140 – 300 ms | -16 to -12 dBFS | -50 ms pre-card settle | `"card slide table" OR "paper slide"` — Freesound CC0, Wyzowl SFX Kit |
| F09 | **Rubber Stamp Thump** (`foley_stamp_thump`) | 120 Hz – 2.8 kHz | 90 – 180 ms | -13 to -9 dBFS | 0 ms on badge/label stamp | `"rubber stamp" OR "ink stamp hit"` — Freesound CC0, Mixkit, Zapsplat |
| F10 | **Chalk / Charcoal Shade** (`foley_chalk_shade`) | 900 Hz – 8.5 kHz | 200 – 480 ms | -18 to -14 dBFS | 0 ms on shading pass | `"chalk on board" OR "charcoal drawing"` — Freesound CC0, Pixabay |

---

## 7. Glass, Crystal, Ceramic & Metal Shimmers (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| G01 | **Crystal Glass Clink** (`glass_crystal_clink`) | 2.0 kHz – 12.0 kHz | 180 – 450 ms | -16 to -12 dBFS | 0 ms on specular flash | `"crystal glass clink" OR "delicate glass ping"` — Freesound CC0, Sonniss GDC |
| G02 | **Frosted Glass Slide** (`glass_frosted_slide`) | 800 Hz – 7.0 kHz | 160 – 320 ms | -17 to -13 dBFS | -60 ms pre-panel settle | `"glass slide smooth" OR "frosted glass foley"` — Sonniss GDC, Freesound CC0 |
| G03 | **Prism Refraction Shimmer** (`glass_prism_shimmer`) | 1.8 kHz – 14.0 kHz | 400 – 950 ms | -17 to -13 dBFS | -80 ms pre-caustic peak | `"glass shimmer" OR "crystal sparkle"` — Pixabay, Mixkit, Sonniss GDC |
| G04 | **Ceramic Tile Tap** (`glass_ceramic_tap`) | 900 Hz – 7.5 kHz | 60 – 140 ms | -15 to -11 dBFS | 0 ms on 3D object tap | `"ceramic tap" OR "porcelain click"` — Freesound CC0, Sonniss GDC |
| G05 | **Brushed Titanium Ring** (`glass_titanium_ring`) | 1.2 kHz – 10.5 kHz | 300 – 750 ms | -16 to -12 dBFS | 0 ms on bevel highlight | `"metallic resonance" OR "titanium ping"` — Sonniss GDC, Freesound CC0 |
| G06 | **Singing Bowl Harmonic** (`glass_bowl_harmonic`) | 400 Hz – 6.0 kHz | 800 – 2,200 ms | -18 to -14 dBFS | 0 ms on calm reveal | `"glass harp" OR "singing bowl tone"` — Freesound CC0, Pixabay |
| G07 | **Subtle Ice / Crystal Crack** (`glass_micro_crack`) | 1.5 kHz – 12.0 kHz | 90 – 220 ms | -15 to -11 dBFS | 0 ms on fracture frame | `"ice crack small" OR "glass stress crack"` — Sonniss GDC, Freesound CC0 |
| G08 | **Metallic Sheen Sweep** (`glass_metal_sheen`) | 1.4 kHz – 11.0 kHz | 260 – 520 ms | -17 to -13 dBFS | -100 ms pre-glint peak | `"metallic shimmer sweep" OR "chrome glint"` — Sonniss GDC, Pixabay, Epidemic |
| G09 | **Water Drop / Liquid Bead** (`glass_liquid_drop`) | 500 Hz – 4.5 kHz | 70 – 160 ms | -16 to -12 dBFS | 0 ms on liquid morph | `"single water drop" OR "clean droplet"` — Freesound CC0, Mixkit, Pixabay |
| G10 | **Wind Chime / Air Sparkle** (`glass_air_sparkle`) | 2.5 kHz – 14.0 kHz | 350 – 800 ms | -19 to -15 dBFS | 0 ms on magic/AI reveal | `"subtle sparkle chime" OR "high shimmer"` — Mixkit, Pixabay, Freesound CC0 |

---

## 8. Glitch, Data, Static & Digital Micro-Bursts (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| D01 | **Digital Micro-Glitch Burst** (`data_micro_glitch`) | 600 Hz – 12.0 kHz | 50 – 140 ms | -15 to -11 dBFS | 0 ms on RGB split frame | `"short digital glitch" OR "micro glitch"` — Mixkit, Pixabay, Sonniss GDC |
| D02 | **VHS / Tape Tracking Tear** (`data_tape_tear`) | 250 Hz – 8.5 kHz | 110 – 260 ms | -16 to -12 dBFS | -30 ms pre-cut | `"vhs glitch" OR "tape static burst"` — Freesound CC0, Pixabay, Mixkit |
| D03 | **Data Stream Telemetry** (`data_telemetry_burst`) | 1.2 kHz – 9.0 kHz | 180 – 450 ms | -18 to -14 dBFS | 0 ms on number roll-up | `"data processing sound" OR "computer telemetry"` — Pixabay, Sonniss GDC |
| D04 | **CRT Power-On Zap** (`data_crt_poweron`) | 150 Hz – 11.0 kHz | 140 – 320 ms | -15 to -11 dBFS | 0 ms on screen flash | `"crt tv turn on" OR "screen static zap"` — Freesound CC0, Pixabay |
| D05 | **Bitcrush Frame Stutter** (`data_bitcrush_stutter`) | 400 Hz – 9.5 kHz | 80 – 200 ms | -15 to -11 dBFS | 0 ms on 2-frame stutter | `"bitcrush glitch" OR "digital stutter"` — Sonniss GDC, Pixabay, Mixkit |
| D06 | **Radio Dial Static Flick** (`data_radio_flick`) | 700 Hz – 8.0 kHz | 60 – 150 ms | -17 to -13 dBFS | -20 ms pre-cut | `"radio static short" OR "white noise flick"` — Freesound CC0, Mixkit |
| D07 | **Barcode / Laser Scan Beep** (`data_laser_scan`) | 1.5 kHz – 7.0 kHz | 90 – 220 ms | -17 to -13 dBFS | 0 ms on scanline sweep | `"scanner sweep" OR "sci-fi scan"` — Mixkit, Pixabay, Sonniss GDC |
| D08 | **Electric Arc Micro-Spark** (`data_arc_spark`) | 1.0 kHz – 12.0 kHz | 70 – 180 ms | -15 to -11 dBFS | 0 ms on energy flash | `"electric spark short" OR "short zap"` — Sonniss GDC, Freesound CC0, Pixabay |
| D09 | **Terminal / Code Cascade** (`data_code_cascade`) | 800 Hz – 6.5 kHz | 220 – 600 ms | -19 to -15 dBFS | 0 ms on text decode | `"matrix text decode" OR "rapid typing data"` — Pixabay, Freesound CC0 |
| D10 | **Signal Drop / Power-Down** (`data_power_down`) | 90 Hz – 4.0 kHz | 250 – 550 ms | -15 to -11 dBFS | 0 ms on shutdown fade | `"power down synth" OR "machine shut off"` — Mixkit, Pixabay, Sonniss GDC |

---

## 9. Cartoon / 2D Explainer Pops, Boings & Plucks (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| C01 | **Clean Bubble Pop** (`pop_clean_bubble`) | 350 Hz – 3.5 kHz | 55 – 115 ms | -14 to -10 dBFS | 0 ms on scale-in peak | `"bubble pop" OR "clean pop sound"` — Mixkit, Pixabay, Wyzowl SFX Kit |
| C02 | **Cork / Plop Pop** (`pop_cork_plop`) | 250 Hz – 2.8 kHz | 65 – 130 ms | -14 to -10 dBFS | 0 ms on icon overshoot | `"mouth pop" OR "cork plop"` — Freesound CC0, Zapsplat, Mixkit |
| C03 | **Marimba / Woodblock Pluck** (`pop_marimba_pluck`) | 300 Hz – 4.0 kHz | 90 – 200 ms | -15 to -11 dBFS | 0 ms per staggered node | `"woodblock pop" OR "marimba note short"` — Freesound CC0, Pixabay, Mixkit |
| C04 | **Pizzicato String Pluck** (`pop_pizzicato`) | 220 Hz – 3.8 kHz | 110 – 240 ms | -15 to -11 dBFS | 0 ms on infographic bullet | `"pizzicato pluck" OR "playful string pluck"` — Freesound CC0, Pixabay |
| C05 | **Subtle Elastic Boing** (`pop_elastic_boing`) | 180 Hz – 2.5 kHz | 140 – 300 ms | -15 to -11 dBFS | 0 ms on squash-and-stretch | `"soft boing" OR "elastic bounce"` — Zapsplat, Mixkit, Pixabay |
| C06 | **Ascending Pop Cascade** (`pop_cascade_up`) | 400 Hz – 4.8 kHz | 220 – 450 ms | -15 to -11 dBFS | 0 ms on 3-item stagger | `"rising pops" OR "ascending blips"` — Mixkit, Wyzowl SFX Kit, Pixabay |
| C07 | **Descending Shrinking Blop** (`pop_shrink_down`) | 250 Hz – 3.0 kHz | 100 – 190 ms | -16 to -12 dBFS | 0 ms on scale-to-zero exit | `"downward pop" OR "disappear blop"` — Mixkit, Zapsplat, Pixabay |
| C08 | **Cartoon Zip / Fast Slide** (`pop_zip_slide`) | 500 Hz – 6.0 kHz | 100 – 200 ms | -15 to -11 dBFS | -40 ms pre-move | `"cartoon zip" OR "fast slide whistle"` — Zapsplat, Pixabay, Freesound CC0 |
| C09 | **Lightbulb / Idea Ding** (`pop_idea_ding`) | 1.2 kHz – 8.5 kHz | 220 – 500 ms | -14 to -10 dBFS | 0 ms on insight reveal | `"idea ding" OR "bright bell ping"` — Mixkit, Pixabay, Zapsplat |
| C10 | **Playful Finger Snap** (`pop_finger_snap`) | 600 Hz – 8.0 kHz | 60 – 120 ms | -13 to -9 dBFS | 0 ms on instant swap | `"finger snap clean" OR "dry snap"` — Freesound CC0, Pixabay, Mixkit |

---

## 10. Ambient Beds, Room Tones & Studio Atmospheres (8 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| A01 | **Warm Studio Room Tone** (`amb_studio_room`) | 40 Hz – 1.2 kHz | 10,000+ ms (loop) | -34 to -28 dBFS | Continuous bed (-inf fade 300ms) | `"studio room tone" OR "quiet indoor ambience"` — Freesound CC0, Sonniss GDC |
| A02 | **Deep Obsidian Sub-Drone** (`amb_obsidian_drone`) | 35 Hz – 320 Hz | 10,000+ ms (loop) | -28 to -22 dBFS | Continuous under 3D intro | `"dark minimal drone" OR "low ambient pad"` — Pixabay, Sonniss GDC, Freesound CC0 |
| A03 | **Airy High-Tech Hum** (`amb_clean_tech`) | 80 Hz – 2.2 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under UI demo | `"clean lab ambience" OR "subtle tech hum"` — Sonniss GDC, Freesound CC0 |
| A04 | **Analog Vinyl / Film Crackle** (`amb_film_crackle`) | 800 Hz – 10.0 kHz | 10,000+ ms (loop) | -32 to -26 dBFS | Continuous under editorial 2D | `"subtle vinyl crackle" OR "35mm film grain audio"` — Freesound CC0, Pixabay |
| A05 | **Soft Wind / Outdoor Air** (`amb_soft_wind`) | 100 Hz – 3.0 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under narrative world | `"gentle wind ambience" OR "soft breeze"` — Freesound CC0, Pixabay, BBC (non-comm) |
| A06 | **Distant Rain / Quiet Cafe** (`amb_rain_window`) | 200 Hz – 6.0 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under storytelling | `"soft rain window" OR "quiet studio rain"` — Freesound CC0, Pixabay |
| A07 | **3D Space / Void Atmosphere** (`amb_space_void`) | 45 Hz – 1.8 kHz | 10,000+ ms (loop) | -28 to -22 dBFS | Continuous under 3D camera flight | `"deep space ambience" OR "ethereal void"` — Sonniss GDC, Pixabay, Freesound CC0 |
| A08 | **Tension Heartbeat Bed** (`amb_tension_pulse`) | 40 Hz – 240 Hz | 8,000+ ms (loop) | -26 to -20 dBFS | Synced to BPM under cold open | `"subtle pulse drone" OR "minimal tension bed"` — Pixabay, Sonniss GDC, Epidemic |

---

## 11. Stingers, Chimes & Logo Resolve Tones (9 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| S01 | **Warm Analog Synth Resolve** (`sting_warm_resolve`) | 120 Hz – 5.0 kHz | 1,200 – 2,600 ms | -12 to -8 dBFS | 0 ms on logo lockup | `"warm logo sting" OR "minimal brand resolve"` — Mixkit, Pixabay, Epidemic |
| S02 | **Two-Note Piano Brand Mark** (`sting_piano_duo`) | 180 Hz – 4.5 kHz | 1,400 – 2,800 ms | -13 to -9 dBFS | 0 ms on wordmark settle | `"minimal piano logo" OR "two note piano sting"` — Pixabay, Mixkit, Artlist |
| S03 | **Glass Chord Harmonic Tail** (`sting_glass_chord`) | 350 Hz – 8.0 kHz | 1,500 – 3,000 ms | -14 to -10 dBFS | 0 ms on Apple/Linear end card | `"glass chord logo" OR "ethereal chime resolve"` — Pixabay, Sonniss GDC |
| S04 | **Low Sub-Chord Authority** (`sting_sub_authority`) | 40 Hz – 1.8 kHz | 1,200 – 2,400 ms | -11 to -7 dBFS | 0 ms on dark monolith ident | `"cinematic logo hit" OR "deep brand sting"` — Sonniss GDC, Pixabay, Mixkit |
| S05 | **Crisp Bell / Mallet Ident** (`sting_mallet_ident`) | 500 Hz – 7.0 kHz | 900 – 1,800 ms | -13 to -9 dBFS | 0 ms on playful 2D logo | `"marimba logo sting" OR "clean chime ident"` — Mixkit, Pixabay, Zapsplat |
| S06 | **Plucked Acoustic Chord** (`sting_acoustic_chord`) | 160 Hz – 5.5 kHz | 1,200 – 2,500 ms | -14 to -10 dBFS | 0 ms on warm editorial outro | `"acoustic guitar logo" OR "warm harp chord"` — Pixabay, Freesound CC0 |
| S07 | **Futuristic Synth Shimmer** (`sting_tech_shimmer`) | 200 Hz – 9.0 kHz | 1,000 – 2,200 ms | -13 to -9 dBFS | 0 ms on AI/product lockup | `"modern tech logo" OR "clean synth ident"` — Mixkit, Pixabay, Epidemic |
| S08 | **Percussive Snap + Tail** (`sting_snap_tail`) | 150 Hz – 8.0 kHz | 700 – 1,500 ms | -12 to -8 dBFS | 0 ms on fast social outro | `"short percussive logo" OR "snappy brand sting"` — Mixkit, Pixabay, Zapsplat |
| S09 | **Silent-Drop Single Ping** (`sting_solo_ping`) | 900 Hz – 6.5 kHz | 800 – 1,800 ms | -14 to -10 dBFS | +60 ms after music cuts dry | `"single minimalist ping" OR "clean bell note"` — Freesound CC0, Mixkit |

---

## 12. Rhythmic Percussion, Ticks & Countdown Pulses (9 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| P01 | **Analog Clock Second Tick** (`perc_clock_tick`) | 800 Hz – 7.5 kHz | 25 – 60 ms | -16 to -12 dBFS | 0 ms on beat / counter step | `"clock tick clean" OR "minimal metronome"` — Freesound CC0, Mixkit, Pixabay |
| P02 | **Countdown Sonar Pulse** (`perc_countdown_pulse`) | 500 Hz – 3.5 kHz | 120 – 240 ms | -14 to -10 dBFS | 0 ms on 3-2-1 numerals | `"countdown beep minimal" OR "sonar pulse"` — Mixkit, Pixabay, Zapsplat |
| P03 | **Dry Rimshot / Stick Click** (`perc_rimshot_dry`) | 400 Hz – 8.0 kHz | 45 – 95 ms | -13 to -9 dBFS | 0 ms on kinetic word pop | `"dry rimshot" OR "drumstick click"` — Freesound CC0, Pixabay, Sonniss GDC |
| P04 | **Tight Closed Hi-Hat Tick** (`perc_hihat_tick`) | 3.0 kHz – 14.0 kHz | 30 – 75 ms | -17 to -13 dBFS | 0 ms on 16th-note motion | `"tight closed hihat" OR "crisp hat tick"` — Freesound CC0, Pixabay |
| P05 | **Muted Wood Metronome** (`perc_wood_metro`) | 450 Hz – 3.8 kHz | 35 – 80 ms | -16 to -12 dBFS | 0 ms on KPI / timeline tick | `"wood metronome" OR "claves click"` — Freesound CC0, Mixkit |
| P06 | **Sub-Kick Heartbeat Pulse** (`perc_heartbeat_sub`) | 40 Hz – 180 Hz | 180 – 340 ms | -12 to -8 dBFS | 0 ms on suspense cut | `"deep heartbeat" OR "low bass pulse"` — Pixabay, Mixkit, Sonniss GDC |
| P07 | **Fast Typewriter / Counter Ratchet** (`perc_counter_ratchet`) | 900 Hz – 7.0 kHz | 250 – 800 ms | -17 to -13 dBFS | 0 ms across KPI roll-up | `"counter roll ticks" OR "odometer click"` — Freesound CC0, Wyzowl SFX Kit |
| P08 | **Crisp Clap / Group Snap** (`perc_crisp_clap`) | 500 Hz – 9.0 kHz | 80 – 170 ms | -12 to -8 dBFS | 0 ms on beat-flip cut | `"tight hand clap" OR "dry clap"` — Freesound CC0, Pixabay, Mixkit |
| P09 | **Brush Snare Swish Accent** (`perc_brush_accent`) | 1.0 kHz – 11.0 kHz | 120 – 260 ms | -16 to -12 dBFS | -30 ms pre-editorial cut | `"jazz brush snare" OR "soft snare swish"` — Freesound CC0, Pixabay |

---

## 9. Anti-Patterns (Never Do)

- **Synthesized beep/click spam:** Generating raw sine/square blips in Python or WebAudio for every letter or UI card. It sounds like a cheap template and fatigues ears within 3 seconds.
- **Cutting every single move on the kick:** Turns a 30-second launch film into a robotic PowerPoint slideshow. Reserve kick downbeats for hero arrivals and CTA reveals; cut travel moves on off-grid whooshes.
- **Single-pass `loudnorm` on final delivery:** Dynamic single-pass mode pumps quiet intros and crushes transients. Always run two-pass linear `loudnorm`.
- **Hot mastering at −11 LUFS / −0.1 dBFS:** Triggers harsh platform limiting and AAC inter-sample clipping on mobile speakers.
- **Unvaried duplicate SFX:** Repeating the exact same unmodified whoosh 12 times in a row. Always rotate 3–5 samples or shift pitch/trim.
- **Dead-air gaps mid-promo:** Unintended silence (>150 ms) kills momentum unless it is a deliberate pre-drop breath (≤400 ms).
- **Forgetting `normalize=0` in FFmpeg `amix`:** Silently crushes bed loudness whenever you add more SFX inputs.

## 10. Pre-Ship Audio QA Checklist

- [ ] Integrated loudness verified via `ebur128`: **−14.0 LUFS (±0.5 LU)**.
- [ ] True Peak verified on the final AAC-muxed MP4: **≤ −1.0 dBTP** (zero clipping).
- [ ] Mix auditioned in mono: zero vanishing whooshes or hollow phase cancellation.
- [ ] Every hero payoff / logo reveal lands within **±1 frame (±33 ms at 30 fps)** of its cue/kick.
- [ ] Every travel whoosh peaks **0–60 ms before** its cut, never late.
- [ ] Zero raw synthesized beeps; all SFX are real, varied, royalty-free 48 kHz WAV samples.
- [ ] Music bed holds cleanly under the end card and fades smoothly over the final 0.5–1.0 s.
- [ ] SFX are attached per-action (leading transition cuts by 3–6 frames) and the music stem is fitted to the film length, running cleanly under the end card.
