---
name: Motion Sound Design and Beat Sync
description: Design, layer, sync, and master audio for motion graphics and narrated launch/explainer videos with 108 verified real royalty-free stems, zero-repetition rotation, TTS/VO sidechain ducking, word-timestamp sync, and -14 LUFS mastering.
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
- **Duskbot pacing discipline:** Open with a sparse Foley cold open, dip briefly (**200–400 ms breath**), then hit the drop. Use **70–210 ms micro-whooshes** for travel cuts: **zero cheesy 2–3 s EDM risers** on fast edits. Travel on the whoosh; land hero arrivals on the kick.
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

Use real recorded or professionally designed samples: never raw oscillator beeps.
- **Commercial-safe free libraries:** Mixkit (free SFX & stock music), Freesound (filter strictly by `CC0` license for zero-attribution commercial use), Pixabay Audio, Sonniss GDC Game Audio bundles (annual royalty-free packs).
- **Asset hygiene:** Batch-convert all stems to **48 kHz, 24-bit stereo PCM WAV** before mixing so sample-rate mismatches never cause clicks or timing drift:
  ```bash
  ffmpeg -hide_banner -y -i input.mp3 -ar 48000 -ac 2 -c:a pcm_s24le sfx/clean_48k.wav
  ```
- **Phone-first mono compatibility:** Top-performing mobile promos run tight stereo (**side/mid RMS ratio ~0.18–0.35**). Always audition the mix summed to mono (`-af "pan=mono|c0=0.5*c0+0.5*c1"`) so wide stereo whooshes don't phase-cancel on phone speakers.

## 4A. Intelligent Video-to-Sound Decision Matrix

Before placing a single audio clip, classify the video's visual world and lock its matching categories from the **14-category, 108-file verified library** - never cross-contaminate genres:

| Visual Style / Video Type | Primary Music Bed Categories | Required Foley / SFX / Ambience Categories | Strictly Forbidden |
|---|---|---|---|
| **2D Sumi-Ink / Watercolor / Quiet Anime** | `02_zen_acoustic_piano_koto_beds` or `13_acoustic_guitar_flute_warm_beds` (flute) | `01_paper_ink_brush_foley`, `05_air_silk_wind_whooshes`, `06_glass_crystal_ceramic_shimmers`, `09_nature_room_ambience` | `03_` heavy trailers, `07_` digital UI clicks, `14_` tech-house synth |
| **Warm 2D Character / Storybook / Gouache** | `13_acoustic_guitar_flute_warm_beds` | `12_wood_cloth_leather_organic_foley`, `09_nature_room_ambience` (campfire/river), `08_2d_playful_pop_cartoon_foley`, `05_` soft wind/fire whooshes | `03_` dark sci-fi drones, harsh metallic impacts |
| **3D Studio Hardware / Watch / Industrial Macro** | `03_cinematic_orchestral_epic_beds` or `14_upbeat_motion_synth_groove_beds` (staccato strings / Valley Sunset) | `07_tactile_ui_hardware_clicks` (mechanical switches + `camera_lens_autofocus_servo.mp3`), `06_` glass/metal resonance, `10_` deep drum/editorial impacts | `08_` cartoon boings/pops, `11_` lo-fi vinyl scratch |
| **SaaS / Linear / Stripe UI Showcase & Launch** | `04_modern_editorial_tech_beds` or `14_upbeat_motion_synth_groove_beds` (synth) | `07_tactile_ui_hardware_clicks` (micro-switches), `06_` (`clean_confirmation_chime.mp3`, `software_interface_chime.mp3`), `10_` (`short_bass_thump.mp3`) | `02_` zen forest beds, `08_` cartoon boings |
| **Vox / Documentary / Editorial Data Explainer** | `14_` (`upbeat_jazz_editorial.mp3`, `digital_clouds_synth.mp3`) or `13_` (`smooth_like_jazz_flute.mp3`) | `11_vintage_vinyl_projector_analog` (projector/room tone/rewind), `01_` paper turns, `12_` wood knocks, `06_` confirmation chimes | `03_` heavy trailer risers, `08_` slapstick boings |
| **Kurzgesagt / Science Concept Explainer** | Quiet non-pulsing tonal bed (`02_` / `04_minimal_emotion`) under 170–185 wpm VO | `01_` (`water_bubble_organic.mp3`), `08_` soft pops, `06_` clean chimes, `05_` soft air whooshes | Loud steady kick-drum beds competing with narration |
| **9:16 Vertical Flagship Product Launch Ad** | `14_upbeat_motion_synth_groove_beds` (`tech_house_vibes_synth.mp3`, `driving_ambition_strings.mp3`) | `07_` camera shutter/servo/switches, `10_` (`short_bass_thump.mp3`, `editorial_trailer_impact.mp3`), `05_` fast whooshes | Slow `02_` meditative beds, `12_` creaky floorboards |

### Dynamic Commitment-Moment Lift Rule (Reverse-Engineered from Linear Diffs 2026)
- Hold the music bed flat and restrained during guided explanatory beats so viewers absorb the UI/data.
- On the single hero commitment press (e.g., `Submit review`, hardware power-on, KPI milestone climax), fire a deliberate **+4 to +6 dB loudness lift** (Linear measured **+5.1 dB at 25.0s**) layered with a tight mechanical switch (`07_`) + clean sub-bass thump (`10_short_bass_thump.mp3`).

## 4B. Mandatory Zero-Repetition Rotation Rule

- Always inspect `audio/usage_log.json` before selecting tracks for any new video, or let the picker do it: `python3 scripts/audio_picker.py --category 05 --exclude-used --count 2`.
- **Never reuse a music bed** from the previous 5 videos, and **never share the same SFX set** across parallel showcase pieces.
- Log every file used for a finished render into `usage_log.json` with the project slug and date.

## 4C. Verified Local Royalty-Free Audio Library (108 Real Files Across 14 Categories)

All bundled files live under `audio/stems/<category>/` and are indexed in `audio/manifest.json` with repo-relative paths (each verified by `ffprobe` codec/duration, `ffmpeg volumedetect` non-silence, and unique SHA256). The repository ships a starter pack of 87 stems covering all 14 categories; `audio/catalog.json` lists all 108 verified stems with their Mixkit source URLs so the pack can be expanded (see `audio/README.md`).

Pick stems with the bundled CLI, which resolves paths relative to the repository root:

```bash
python3 scripts/audio_picker.py --verify
python3 scripts/audio_picker.py --list-categories
python3 scripts/audio_picker.py --category 02 --type music_bed --exclude-used
python3 scripts/audio_picker.py --mood 2d_sumi_ink --query paper --count 3 --exclude-used --log-project my_new_film
```

`--exclude-used` skips every stem already recorded in `audio/usage_log.json`, and `--log-project <name>` writes the selection back so no stem is reused by a later project.

### 1. Paper, Ink, Brush & Liquid Foley (`01_paper_ink_brush_foley/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `ink_water_drop_cave.mp3` | sfx | 2.04s | Pure resonant liquid drop blooming into stillness | 2d_sumi_ink, watercolor, zen_nature |
| `page_turn_single.mp3` | sfx | 0.5s | Crisp single page turn on heavy matte stock | 2d_sumi_ink, editorial_print, documentary |
| `paper_quick_movement.mp3` | sfx | 0.94s | Light crisp paper flutter like origami wings catching air | 2d_sumi_ink, origami, watercolor |
| `paper_slide.mp3` | sfx | 1.12s | Tactile archival paper sliding smoothly across a wooden desk | 2d_sumi_ink, watercolor, editorial_print |
| `writing_pencil_stroke.mp3` | sfx | 1.91s | Organic dry graphite/brush stroke texture across textured paper | 2d_sumi_ink, sketch_animation, explainer_handdrawn |
| `writing_scribble_paper.mp3` | sfx | 1.23s | Expressive calligraphy/sketch stroke movement on paper | 2d_sumi_ink, sketch_animation, editorial_print |
| `papers_wind_flutter.mp3` | sfx | 5.25s | Layered flurry of paper sheets lifting in wind for multi-page collage or origami swarm | 2d_sumi_ink, origami, editorial_collage |
| `water_bubble_organic.mp3` | sfx | 0.47s | Soft organic liquid bubble pop for ink bloom, science explainer, or gentle 2D accent | science_explainer, 2d_character, watercolor |

### 2. Zen Acoustic, Piano & Meditative Beds (`02_zen_acoustic_piano_koto_beds/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `forest_mist_whispers.mp3` | music_bed | 150.94s | Meditative zen ambient acoustic soundscape with airy calm | 2d_sumi_ink, quiet_anime, zen_nature |
| `piano_reflections.mp3` | music_bed | 198.9s | Serene solo acoustic piano with warm natural room decay | 2d_sumi_ink, watercolor, quiet_anime |
| `relaxing_in_nature.mp3` | music_bed | 97.07s | Soft acoustic guitar and warm pastoral harmonic bed | lifestyle_editorial, documentary, watercolor |
| `secret_garden.mp3` | music_bed | 153.05s | Delicate acoustic strings and harp with gentle organic phrasing | watercolor, 2d_sumi_ink, illustrated_story |
| `serene_view.mp3` | music_bed | 113.97s | Warm tranquil acoustic melody with unhurried breathing room | 2d_sumi_ink, watercolor, lifestyle_editorial |
| `spirit_in_the_woods.mp3` | music_bed | 113.21s | Peaceful contemplative eastern-tinged nature ambient bed | 2d_sumi_ink, quiet_anime, folklore_2d |

### 3. Cinematic Orchestral & Epic Beds (`03_cinematic_orchestral_epic_beds/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `discover_orchestra.mp3` | music_bed | 144.04s | Warm uplifting orchestral strings building from quiet wonder to golden light | 3d_narrative, architectural_worldbuilding, flagship_launch |
| `drawing_the_sky.mp3` | music_bed | 206.58s | Expansive golden cinematic orchestra with soaring strings and noble warmth | 3d_narrative, fantasy_worldbuilding, brand_anthem |
| `possible_dreams.mp3` | music_bed | 159.35s | Noble emotional strings with hopeful cinematic swell | 3d_narrative, brand_story, flagship_launch |
| `silent_descent.mp3` | music_bed | 160.42s | Atmospheric dark piano and brooding strings for obsidian-to-light arcs | 3d_narrative, dark_luxury_reveal, dramatic_doc |
| `skyline_orchestral.mp3` | music_bed | 205.9s | Lush classical orchestral strings with refined architectural grandeur | luxury_3d, architectural_worldbuilding, keynote_opener |
| `vastness_cinema.mp3` | music_bed | 229.85s | Deep minimalist atmospheric cinema score with wide spatial resonance | 3d_narrative, dark_luxury_reveal, space_architectural |

### 4. Modern Editorial, Tech & Lo-Fi Beds (`04_modern_editorial_tech_beds/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `cat_walk_groove.mp3` | music_bed | 124.03s | Upbeat crisp percussive groove for playful 2D explainers and social ads | 2d_playful_explainer, social_ad, duolingo_style |
| `close_up_tech.mp3` | music_bed | 95.14s | Refined modern product-launch rhythmic pulse with clean transients | apple_hardware_reveal, saas_ui_demo, keynote_demo |
| `deep_urban.mp3` | music_bed | 288.73s | Crisp modern rhythmic editorial groove with clean low-end focus | saas_ui_demo, social_ad, brand_sizzle |
| `hazy_after_hours.mp3` | music_bed | 127.22s | Clean lo-fi editorial beat with warm Rhodes/keys texture | youtube_explainer, saas_ui_demo, creator_editorial |
| `minimal_emotion.mp3` | music_bed | 120.08s | Sleek minimalist modern pulse suited for Apple/Linear UI & hardware showcases | saas_ui_demo, apple_hardware_reveal, linear_product_demo |
| `sleepy_cat_lofi.mp3` | music_bed | 119.16s | Warm chill lo-fi beat for approachable explainers and tutorials | youtube_explainer, 2d_playful_explainer, creator_vlog |

### 5. Air, Silk, Wind & Thermal Whooshes (`05_air_silk_wind_whooshes/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `air_woosh_soft.mp3` | sfx | 2.35s | Soft natural air swish with smooth high-frequency taper | 2d_sumi_ink, saas_ui_demo, editorial_transition |
| `cinematic_tunnel_reverb_woosh.mp3` | sfx | 6.79s | Deep resonant spatial sweep for dark-to-light 3D reveals | 3d_narrative, dark_luxury_reveal, architectural_3d |
| `cinematic_wind_swoosh.mp3` | sfx | 1.49s | Deep atmospheric wind pass-by for large-scale 3D camera moves | 3d_narrative, architectural_worldbuilding, flagship_launch |
| `fast_whoosh_transition.mp3` | sfx | 1.8s | Crisp fast editorial whip-pan whoosh for snappy cuts | social_ad, saas_ui_demo, youtube_explainer |
| `short_wind_swoosh.mp3` | sfx | 1.44s | Delicate silk/ink ribbon breeze sweep for graceful 2D transitions | 2d_sumi_ink, watercolor, origami |
| `transition_windy_swoosh.mp3` | sfx | 3.24s | Organic wind gust sweep carrying motion across overlapping scene cuts | 2d_sumi_ink, nature_doc, 3d_narrative |
| `fire_swoosh_burst.mp3` | sfx | 3.68s | Rich organic thermal swoosh for glowing light-bloom transitions | 3d_storytelling, 2d_character, clean_energy |
| `short_fire_whoosh.mp3` | sfx | 3.21s | Crisp warm flame-air whoosh for lantern ignition, solar energy burst, or bold wipe | clean_energy, lantern_story, 2d_character |

### 6. Glass, Crystal, Ceramic & Confirmation Chimes (`06_glass_crystal_ceramic_shimmers/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `ceramic_bowl_placed.mp3` | sfx | 1.15s | Grounded tactile ceramic/stone contact sound | 2d_sumi_ink, architectural_3d, luxury_craft |
| `crystal_chime.mp3` | sfx | 2.04s | Delicate pure crystal shimmer for light glints on glasses or gold | 2d_sumi_ink, quiet_anime, luxury_3d |
| `glass_hitting_metal.mp3` | sfx | 0.6s | Crisp metallic-glass micro-clink for floating obsidian/metallic shards | 3d_narrative, apple_hardware_reveal, dark_luxury_reveal |
| `relaxing_bell_chime.mp3` | sfx | 1.72s | Warm serene harmonic bell chime with gentle decay | 2d_sumi_ink, zen_nature, 3d_narrative |
| `wind_chimes_delicate.mp3` | sfx | 2.48s | Airy shimmering wind chimes for golden light and serene studio reveals | 3d_narrative, zen_nature, watercolor |
| `wine_glass_clink.mp3` | sfx | 1.23s | Pure resonant glass harmonic clink for crystal/optics highlights | apple_hardware_reveal, luxury_3d, 3d_narrative |
| `clean_confirmation_chime.mp3` | sfx | 2.01s | Pure musical two-note confirmation tone for KPI milestone or UI task completion | ui_showcase, data_infographic, saas_launch |
| `positive_chime_resolve.mp3` | sfx | 2.85s | Bright harmonic positive chime for clean logo lockup or feature unlock | consumer_app, saas_launch, explainer |
| `soft_bell_notification.mp3` | sfx | 3.4s | Warm resonant bell ping for subtle callout badge or message reveal | ui_showcase, explainer, consumer_app |
| `software_interface_chime.mp3` | sfx | 2.38s | Modern crystalline OS boot harmonic for app launch and dashboard power-up | saas_launch, ui_showcase, ai_product |

### 7. Tactile UI, Mechanical Switches & Camera Servo Clicks (`07_tactile_ui_hardware_clicks/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `camera_shutter_click.mp3` | sfx | 0.39s | Precision mechanical camera shutter snap for hardware & frame locks | apple_hardware_reveal, editorial_print, saas_ui_demo |
| `cool_interface_click.mp3` | sfx | 0.24s | Subtle damped interface click tone for modern web apps | saas_ui_demo, social_ad, youtube_explainer |
| `laptop_keyboard_typing.mp3` | sfx | 19.67s | Authentic laptop keystrokes for live coding & prompt-bar UI demos | saas_ui_demo, youtube_explainer, linear_product_demo |
| `modern_tech_select.mp3` | sfx | 0.55s | Sleek modern hardware/UI switch confirmation | saas_ui_demo, apple_hardware_reveal, linear_product_demo |
| `select_click_clean.mp3` | sfx | 1.15s | Clean minimalist tactile UI tap for buttons and cursor selections | saas_ui_demo, linear_product_demo, youtube_explainer |
| `vintage_camera_shutter.mp3` | sfx | 1.2s | Rich tactile mechanical shutter with metallic spring detent | apple_hardware_reveal, documentary, editorial_print |
| `camera_lens_autofocus_servo.mp3` | sfx | 9.64s | Subtle precision optical lens servo whir for macro rack-focus and 3D camera lock-in | 3d_hardware, macro_focus, product_launch |
| `camera_shutter_hard_click.mp3` | sfx | 0.68s | Authoritative SLR mechanical mirror snap for freeze-frame proof or hero still lock | editorial_cut, product_launch, receipts_montage |
| `classic_camera_click.mp3` | sfx | 1.04s | Clean rangefinder shutter click for crisp photo-frame beat accents | editorial_motion, ui_showcase, portfolio_reel |
| `mechanical_light_switch_tap.mp3` | sfx | 1.15s | Crisp tactile mechanical toggle switch snap for dark/light mode or hardware power-on | hardware_reveal, ui_toggle, 3d_product |
| `quick_switch_click.mp3` | sfx | 1.07s | Tight precision micro-switch detent click for rotary dial, bezel, or UI tab snap | 3d_hardware, watch_macro, ui_showcase |
| `tape_deck_switch.mp3` | sfx | 2.04s | Chunky analog hardware button latch with satisfying mechanical weight | hardware_reveal, retro_editorial, tactile_ui |

### 8. 2D Playful Pop & Explainer Foley (`08_2d_playful_pop_cartoon_foley/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `boing_hit_playful.mp3` | sfx | 1.28s | Elastic cartoon bounce for exaggerated squash-and-stretch 2D gags | 2d_playful_explainer, duolingo_style, cartoon_comedy |
| `bubble_pop_alert.mp3` | sfx | 0.42s | Crisp playful bubble bloop for chat/notification explainers | 2d_playful_explainer, duolingo_style, saas_ui_demo |
| `explainer_pop_whoosh.mp3` | sfx | 0.21s | Snappy light comic swish + pop for 2D motion graphics | 2d_playful_explainer, youtube_explainer, social_ad |
| `long_cork_pop.mp3` | sfx | 0.52s | Playful organic pop for 2D badge/icon/character entrances | 2d_playful_explainer, duolingo_style, social_ad |
| `magic_marimba_ding.mp3` | sfx | 3.37s | Bright real wooden marimba flourish for rewarding explainer beats | 2d_playful_explainer, duolingo_style, youtube_explainer |
| `soap_bubble_bloop.mp3` | sfx | 1.18s | Soft organic bubble bloop for playful 2D shape morphs | 2d_playful_explainer, duolingo_style, kids_animation |

### 9. Nature, Fire, Water & Room Ambience (`09_nature_room_ambience/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `breeze_through_trees.mp3` | ambience | 14.37s | Soft organic outdoor breeze rustling leaves for peaceful stillness | 2d_sumi_ink, zen_nature, lifestyle_editorial |
| `deep_space_soundscape.mp3` | ambience | 66.09s | Deep cavernous obsidian room/space atmosphere for dark 3D worldbuilding | 3d_narrative, dark_luxury_reveal, architectural_3d |
| `light_rain_loop.mp3` | ambience | 15.05s | Quiet steady light rainfall for contemplative mood beds | quiet_anime, lofi_explainer, watercolor |
| `morning_birds_air.mp3` | ambience | 209.76s | Gentle dawn stillness with distant birds for warm studio/temple scenes | zen_nature, lifestyle_editorial, watercolor |
| `mountain_wind_top.mp3` | ambience | 31.84s | Gentle high-altitude mountain air for serene ink & landscape worlds | 2d_sumi_ink, watercolor, quiet_anime |
| `water_flowing_ambience.mp3` | ambience | 51.04s | Calm continuous stream trickle for zen garden and nature storytelling | 2d_sumi_ink, zen_nature, watercolor |
| `campfire_burning_bed.mp3` | ambience | 14.11s | Rich steady woodfire ember ambience with subtle organic pops | 2d_storytelling, documentary, warm_editorial |
| `campfire_crackles_warm.mp3` | ambience | 24.08s | Cozy intimate hearth fire crackle for lantern, evening, or warm storybook scenes | 2d_character, lantern_story, cozy_brand |
| `campfire_night_wind.mp3` | ambience | 30.8s | Atmospheric outdoor night breeze over distant embers for nocturnal storytelling | 2d_storytelling, quiet_anime, cinematic_intro |
| `river_birds_morning.mp3` | ambience | 90.17s | Gentle babbling river stream with bright morning birdsong | 2d_character, nature_explainer, wellness_brand |
| `sea_waves_birds_loop.mp3` | ambience | 38.09s | Expansive coastal ocean surf and distant seabirds for climate, travel, or zen opens | clean_energy, nature_explainer, travel_brand |

### 10. Cinematic & Editorial Impacts, Risers & Resolves (`10_cinematic_impacts_risers_resolves/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `cinematic_trailer_riser.mp3` | sfx | 2.61s | Building cinematic tension riser leading into a major visual reveal | 3d_narrative, flagship_launch, dark_luxury_reveal |
| `cinematic_whoosh_deep_impact.mp3` | sfx | 4.1s | Deep sub-bass boom impact with controlled air sweep | 3d_narrative, flagship_launch, hardware_reveal |
| `epic_orchestra_transition.mp3` | sfx | 7.16s | Warm sweeping orchestral swell for golden-light 3D act transitions | 3d_narrative, flagship_launch, architectural_worldbuilding |
| `long_clock_gong_resolve.mp3` | sfx | 9.69s | Deep dignified resonant gong tail for dark obsidian finale lockups | 3d_narrative, architectural_3d, dark_luxury_reveal |
| `metal_bowl_resonant_hit.mp3` | sfx | 1.07s | Organic singing-bowl / resonant metal strike for contemplative punctuation | 2d_sumi_ink, 3d_narrative, zen_nature |
| `relaxing_harp_sweep_resolve.mp3` | sfx | 6.37s | Delicate warm acoustic harp harmonic sweep for serene 2D/ink resolves | 2d_sumi_ink, watercolor, quiet_anime |
| `drum_deep_impact.mp3` | sfx | 5.54s | Resonant taiko/orchestral drum hit for act transitions and flagship reveals | 3d_hardware, brand_anthem, keynote_launch |
| `editorial_trailer_impact.mp3` | sfx | 6.03s | Tight punchy cinematic hit with controlled low-end decay for hero title lock-in | product_launch, 3d_hardware, kinetic_typography |
| `heartbeat_swoosh_transition.mp3` | sfx | 8.15s | Dramatic pulse-and-swoosh bridge for tension release into a hero product shot | product_launch, keynote_launch, 3d_storytelling |
| `mystery_heartbeat_pulse.mp3` | sfx | 67.32s | Controlled low-end rhythmic heartbeat swell for dramatic pause before reveal | documentary, explainer_hook, 3d_storytelling |
| `short_bass_thump.mp3` | sfx | 1.15s | Clean sub-bass editorial thump that anchors stat cards and bold word slams without mud | kinetic_typography, data_infographic, vertical_social_ad |

### 11. Vintage Vinyl, Film Projector & Analog Tape (`11_vintage_vinyl_projector_analog/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `antique_movie_projector_spin.mp3` | sfx | 21.76s | Warm mechanical 16mm/35mm film projector reel spinning with tactile shutter flutter | retro_editorial, documentary, analog_collage |
| `cinematic_room_tone_analog.mp3` | ambience | 12.41s | Subtle warm studio film-room air tone that glues cuts without digital sterility | documentary, editorial_print, 3d_studio |
| `reel_to_reel_rewind.mp3` | sfx | 3.87s | Fast analog magnetic tape rewind whir for timeline scrub or flashback cut | timeline_scrub, flashback_cut, retro_editorial |
| `vintage_film_projector_loop.mp3` | sfx | 25.03s | Steady vintage cinema projector hum and sprocket click cadence | retro_editorial, documentary, vox_explainer |
| `vinyl_needle_drop.mp3` | sfx | 0.37s | Authentic turntable stylus dropping onto vinyl groove with warm crackle onset | lofi_editorial, retro_intro, lifestyle_brand |
| `vinyl_small_scratch_flick.mp3` | sfx | 1.23s | Short tactile vinyl record flick for rhythmic beat-switch or visual gag | pattern_interrupt, lofi_editorial, social_ad |

### 12. Wood, Cloth & Organic Tactile Foley (`12_wood_cloth_leather_organic_foley/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `cloth_fabric_slide.mp3` | sfx | 1.78s | Soft woven fabric sliding briskly for organic curtain wipe or cloak motion | 2d_character, fashion_brand, tactile_wipe |
| `water_clean_splash.mp3` | sfx | 1.52s | Natural crisp water splash for liquid reveal or organic impact transition | nature_explainer, fluid_metaphor, lifestyle_brand |
| `water_pour_glass.mp3` | sfx | 8.05s | Crisp liquid pouring into clear glass for lifestyle, beverage, or fluid-metaphor shots | lifestyle_editorial, fluid_metaphor, 2d_sumi_ink |
| `wood_floorboard_creak.mp3` | sfx | 1.07s | Intimate aged wood creak adding lived-in atmosphere to quiet illustrated interiors | 2d_storytelling, quiet_anime, folklore_2d |
| `wood_hard_knock.mp3` | sfx | 0.44s | Solid resonant hardwood knock for tactile card landing or physical object stop | tactile_2d, stop_motion, editorial_data |
| `wood_planks_settle.mp3` | sfx | 1.75s | Dry wooden blocks settling together like modular physical tiles snapping in | modular_grid, stop_motion, craft_brand |

### 13. Acoustic Guitar & Flute Warm Storytelling Beds (`13_acoustic_guitar_flute_warm_beds/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `beautiful_dream_guitar.mp3` | music_bed | 97.02s | Warm fingerpicked acoustic guitar bed with sunlit, human storytelling feel | 2d_character, warm_explainer, lifestyle_brand |
| `just_keep_walking_acoustic.mp3` | music_bed | 124.71s | Forward-moving acoustic guitar groove ideal for upbeat explainers and creator intros | youtube_explainer, 2d_motion, lifestyle_product |
| `relaxation_flute_air.mp3` | music_bed | 117.73s | Airy contemplative flute and soft pad texture for calm atmospheric narratives | 2d_sumi_ink, zen_nature, quiet_anime |
| `smile_warm_acoustic.mp3` | music_bed | 96.63s | Bright friendly acoustic guitar melody with clean rhythmic clarity | playful_2d, consumer_app, explainer |
| `smooth_like_jazz_flute.mp3` | music_bed | 158.3s | Sophisticated warm jazz-flute groove for editorial typography and design reels | editorial_motion, kinetic_typography, design_studio |
| `tears_of_joy_guitar.mp3` | music_bed | 140.17s | Emotional acoustic guitar and soft strings building gentle heartfelt momentum | brand_story, 2d_storytelling, documentary |

### 14. Upbeat Motion-Graphics Synth, Editorial Jazz & Staccato Strings (`14_upbeat_motion_synth_groove_beds/`)
| Filename | Type | Dur | Sonic Character | Best For |
|---|---|---:|---|---|
| `digital_clouds_synth.mp3` | music_bed | 101.02s | Clean buoyant modern synth-pop pulse for SaaS explainers and animated data charts | data_infographic, saas_explainer, ui_showcase |
| `dreaming_big_strings.mp3` | music_bed | 110.42s | Uplifting modern strings and warm percussion for visionary tech and climate stories | brand_anthem, data_infographic, keynote_launch |
| `driving_ambition_strings.mp3` | music_bed | 102.19s | Propulsive staccato orchestral strings driving high-stakes keynote and launch momentum | keynote_launch, flagship_3d, brand_anthem |
| `tech_house_vibes_synth.mp3` | music_bed | 102.37s | Crisp kinetic modern electronic pulse built for 9:16 product launches and fast UI cuts | product_launch, vertical_social_ad, 3d_hardware |
| `upbeat_jazz_editorial.mp3` | music_bed | 110.24s | Snappy modern editorial jazz-hop bounce for Vox-style explainers and kinetic headlines | vox_explainer, kinetic_typography, editorial_data |
| `valley_sunset_synth.mp3` | music_bed | 133.78s | Warm analog-synth horizon groove with polished modern Apple/Linear sheen | saas_launch, ui_showcase, data_infographic |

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
**Pass 1: Measure:**
```bash
ffmpeg -hide_banner -i out/raw_mix.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=4:print_format=json" \
  -f null -
```

**Pass 2: Apply linear gain (plug Pass 1 JSON values):**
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
- **Body & Warmth (150–600 Hz):** Keep sparse: muddy whooshes pile up here fast; cut −3 dB around 250–350 Hz if the mix feels boxy.
- **Presence & Clarity (1.5–5 kHz):** Voiceover and UI clicks live here; dip the music bed gently at 3 kHz when narration speaks.
- **Air & Speed (6–14 kHz):** High-frequency whooshes, shimmer swells, and crisp hats: keep peaks controlled below −6 dBFS to prevent ear fatigue.

## 8. Complete 120-Cue Motion Design Sound Effects Taxonomy

> **Live Local Library Alignment:** For production renders, always pull real audio files from the **108 verified royalty-free files across 14 categories** indexed in `audio/manifest.json` (starter pack under `audio/stems/`, full 108-stem catalog in `audio/catalog.json`), selected with `python3 scripts/audio_picker.py --exclude-used --log-project <name>` and logged in `audio/usage_log.json` for zero-repetition rotation. Use the 120-cue taxonomy below as the acoustic reference for frequency bands, target dBFS ranges, and visual sync offsets.

### Verified Royalty-Free & CC0 Source Libraries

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

### Global Sync & Mixing Conventions

- **Visual Sync Offset:** Negative values (`-120 ms`) mean the audio cue **starts before** the visual cut or keyframe peak so the sound's transient crest lands *on* the cut. `0 ms` means the sound's attack locks directly to frame 0 of the visual contact/impact.
- **SFX-Led Cutting (Duskbot / GitHub Unwrapped rule):** On high-velocity edits, use **70–210 ms micro-whooshes** to *carry* motion across the cut (travel on the whoosh, land on the kick/impact). Avoid cheesy 3-second EDM risers on short cuts.
- **Mixing dBFS Range:** Pre-master cue levels relative to a **-20 to -16 dBFS** music bed, targeting a final two-pass EBU R128 master of **-14.0 LUFS (±0.5 LU)** and **≤ -1.0 dBTP**.

---

### 1. Whooshes & Air Sweeps (12 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| W01 | **Micro Whip Pan** (`whoosh_micro_whip`) | 400 Hz – 6.0 kHz | 70 – 130 ms | -14 to -10 dBFS | -60 ms pre-cut (peak at cut) | `"fast whip pan" OR "short whoosh"`: Mixkit, Wyzowl SFX Kit, Pixabay |
| W02 | **Silk Air Swoosh** (`whoosh_silk_air`) | 250 Hz – 5.0 kHz | 140 – 240 ms | -16 to -12 dBFS | -100 ms pre-cut | `"soft air whoosh" OR "silk swoosh"`: Mixkit, Freesound CC0, Sonniss GDC |
| W03 | **Sub-Weighted Whoosh** (`whoosh_sub_heavy`) | 45 Hz – 1.8 kHz | 220 – 400 ms | -12 to -8 dBFS | -160 ms pre-cut | `"deep cinematic whoosh" OR "bass swoosh"`: Pixabay, Sonniss GDC, Epidemic |
| W04 | **Metallic Blade Swipe** (`whoosh_metal_swipe`) | 800 Hz – 9.0 kHz | 120 – 220 ms | -15 to -11 dBFS | -80 ms pre-cut | `"metallic whoosh" OR "blade swipe"`: Sonniss GDC, Freesound CC0, Zapsplat |
| W05 | **Paper / Card Flip Whoosh** (`whoosh_paper_flip`) | 500 Hz – 7.5 kHz | 90 – 180 ms | -16 to -12 dBFS | -50 ms pre-cut | `"paper whoosh" OR "card flip swipe"`: Freesound CC0, Wyzowl SFX Kit, Pixabay |
| W06 | **Reverse Suction Pull** (`whoosh_reverse_pull`) | 150 Hz – 4.5 kHz | 180 – 350 ms | -14 to -10 dBFS | -250 ms pre-cut (cuts dry at 0 ms) | `"reverse whoosh" OR "suction transition"`: Mixkit, Pixabay, Sonniss GDC |
| W07 | **Doppler Camera Flyby** (`whoosh_doppler_flyby`) | 90 Hz – 4.0 kHz | 300 – 550 ms | -13 to -9 dBFS | -220 ms pre-pass (crest at camera) | `"flyby whoosh" OR "doppler pass by"`: Sonniss GDC, Freesound CC0, Pixabay |
| W08 | **Zoom-Through Portal Sweep** (`whoosh_portal_zoom`) | 60 Hz – 6.5 kHz | 260 – 480 ms | -12 to -8 dBFS | -200 ms pre-cut | `"zoom transition whoosh" OR "portal sweep"`: Mixkit, Pixabay, Artlist |
| W09 | **Cloth / Fabric Flick** (`whoosh_cloth_flick`) | 300 Hz – 5.5 kHz | 110 – 190 ms | -17 to -13 dBFS | -70 ms pre-cut | `"cloth whoosh" OR "fabric flick"`: Freesound CC0, Sonniss GDC, Wyzowl |
| W10 | **Liquid / Glassy Glide** (`whoosh_glass_glide`) | 600 Hz – 8.5 kHz | 180 – 320 ms | -16 to -12 dBFS | -120 ms pre-cut | `"airy glass swoosh" OR "smooth ui glide"`: Pixabay, Epidemic, Mixkit |
| W11 | **Double-Tap Whip Cut** (`whoosh_double_whip`) | 350 Hz – 6.0 kHz | 180 – 280 ms | -14 to -10 dBFS | -90 ms pre-cut (2nd peak on arrival) | `"double whoosh" OR "quick swipe transition"`: Mixkit, Zapsplat, Pixabay |
| W12 | **Decelerate Air Brake** (`whoosh_decelerate`) | 120 Hz – 2.8 kHz | 250 – 420 ms | -15 to -11 dBFS | 0 ms on ease-out settle | `"slow down whoosh" OR "air brake settle"`: Sonniss GDC, Freesound CC0 |

---

### 2. Risers, Swells & Tension Builders (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| R01 | **Short Breath Swell** (`riser_breath_short`) | 300 Hz – 5.0 kHz | 400 – 800 ms | -16 to -12 dBFS | -600 ms pre-cut (mute at 0 ms) | `"short airy riser" OR "breath swell"`: Mixkit, Pixabay, Freesound CC0 |
| R02 | **Reverse Cymbal Wash** (`riser_rev_cymbal`) | 1.2 kHz – 12.0 kHz | 800 – 1,800 ms | -15 to -11 dBFS | -1,200 ms pre-drop | `"reverse cymbal swell" OR "cymbal riser"`: Freesound CC0, Mixkit, Pixabay |
| R03 | **Sub-Bass Pitch Climb** (`riser_sub_climb`) | 35 Hz – 250 Hz | 1,000 – 2,200 ms | -13 to -9 dBFS | -1,500 ms pre-impact | `"sub bass riser" OR "low tension build"`: Sonniss GDC, Pixabay, Epidemic |
| R04 | **String / Pad Harmonic Swell** (`riser_string_swell`) | 200 Hz – 4.5 kHz | 1,200 – 2,500 ms | -16 to -12 dBFS | -1,800 ms pre-reveal | `"cinematic string riser" OR "orchestral swell"`: Pixabay, Sonniss GDC, Artlist |
| R05 | **Filtered White-Noise Sweep** (`riser_noise_filter`) | 400 Hz – 10.0 kHz | 600 – 1,400 ms | -18 to -14 dBFS | -1,000 ms pre-drop | `"white noise sweep" OR "uplifter short"`: Mixkit, Pixabay, Zapsplat |
| R06 | **Metallic Scrape Tension** (`riser_metal_scrape`) | 700 Hz – 8.0 kHz | 900 – 2,000 ms | -17 to -13 dBFS | -1,400 ms pre-cut | `"metallic tension riser" OR "bowed metal swell"`: Sonniss GDC, Freesound CC0 |
| R07 | **Reverse Piano Chord** (`riser_rev_piano`) | 180 Hz – 3.8 kHz | 900 – 1,600 ms | -15 to -11 dBFS | -1,200 ms pre-title | `"reverse piano swell" OR "piano transition"`: Freesound CC0, Pixabay, Mixkit |
| R08 | **Shepard / Synth Pitch Ramp** (`riser_synth_ramp`) | 120 Hz – 6.0 kHz | 800 – 1,800 ms | -15 to -11 dBFS | -1,200 ms pre-drop | `"synth pitch riser" OR "tech build up"`: Mixkit, Pixabay, Epidemic |
| R09 | **Vacuum Cutout Dip** (`riser_vacuum_dip`) | 80 Hz – 3.0 kHz | 250 – 500 ms | -14 to -10 dBFS | -350 ms pre-drop (2-frame silence before hit) | `"suck back riser" OR "pre-drop vacuum"`: Sonniss GDC, Pixabay, Artlist |
| R10 | **Accelerating Pulse Riser** (`riser_pulse_accel`) | 200 Hz – 4.0 kHz | 1,000 – 2,000 ms | -14 to -10 dBFS | -1,500 ms pre-launch | `"accelerating riser" OR "heartbeat tension build"`: Sonniss GDC, Pixabay |

---

### 3. Sub-Drops, Hits & Cinema Impacts (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| I01 | **Clean 808 Sub-Drop** (`impact_sub_drop`) | 30 Hz – 110 Hz | 600 – 1,400 ms | -10 to -6 dBFS | 0 ms on hero arrival | `"sub bass drop" OR "808 sub drop"`: Mixkit, Pixabay, Wyzowl SFX Kit |
| I02 | **Cinema Braam / Low Boom** (`impact_cinema_boom`) | 35 Hz – 600 Hz | 900 – 2,200 ms | -9 to -5 dBFS | 0 ms on title lock | `"cinematic boom" OR "trailer impact"`: Sonniss GDC, Pixabay, Mixkit |
| I03 | **Tight Kick-Thud Hit** (`impact_kick_thud`) | 50 Hz – 350 Hz | 120 – 260 ms | -10 to -7 dBFS | 0 ms on beat cut | `"punchy thud" OR "tight bass hit"`: Wyzowl SFX Kit, Freesound CC0, Pixabay |
| I04 | **Metallic Anvil / Clang Slam** (`impact_metal_slam`) | 120 Hz – 7.5 kHz | 400 – 1,100 ms | -11 to -7 dBFS | 0 ms on 3D metal lock | `"metallic impact" OR "heavy metal hit"`: Sonniss GDC, Freesound CC0, Pixabay |
| I05 | **Organic Wood / Desk Thump** (`impact_wood_thump`) | 70 Hz – 900 Hz | 110 – 240 ms | -13 to -9 dBFS | 0 ms on card land | `"wooden thump" OR "table knock foley"`: Freesound CC0, Sonniss GDC, Zapsplat |
| I06 | **Dry Snare / Whip Crack Hit** (`impact_whip_crack`) | 250 Hz – 9.0 kHz | 90 – 200 ms | -11 to -8 dBFS | 0 ms on sharp flash cut | `"sharp impact crack" OR "snappy hit"`: Sonniss GDC, Pixabay, Mixkit |
| I07 | **Deep Taiko / War Drum** (`impact_taiko_hit`) | 45 Hz – 1.2 kHz | 450 – 1,100 ms | -10 to -6 dBFS | 0 ms on chapter change | `"taiko drum hit" OR "epic drum impact"`: Freesound CC0, Pixabay, Sonniss GDC |
| I08 | **Soft Pillow / Matte Drop** (`impact_matte_drop`) | 60 Hz – 500 Hz | 140 – 280 ms | -14 to -10 dBFS | 0 ms on UI card settle | `"soft thud" OR "muted drop"`: Wyzowl SFX Kit, Freesound CC0, Mixkit |
| I09 | **3-Layer Hero Impact Stack** (`impact_hero_stack`) | 35 Hz – 8.0 kHz | 700 – 1,600 ms | -8 to -5 dBFS | 0 ms (transient + body + sub) | `"layered trailer hit" OR "mega impact"`: Sonniss GDC, Pixabay, Epidemic |
| I10 | **Damped Glass / Stone Settle** (`impact_stone_settle`) | 90 Hz – 2.5 kHz | 180 – 380 ms | -13 to -9 dBFS | 0 ms on monolith land | `"heavy stone thud" OR "monolith land"`: Sonniss GDC, Freesound CC0 |

---

### 4. UI, Clicks, Taps & Haptics (12 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| U01 | **Apple-Style Taptic Tick** (`ui_taptic_tick`) | 800 Hz – 4.5 kHz | 15 – 45 ms | -16 to -12 dBFS | 0 ms on toggle/snap | `"haptic tick" OR "subtle ui tap"`: Wyzowl SFX Kit, Mixkit, Freesound CC0 |
| U02 | **Crisp Mouse Click** (`ui_mouse_click`) | 1.2 kHz – 8.0 kHz | 25 – 60 ms | -15 to -11 dBFS | 0 ms on cursor press | `"mouse click clean" OR "single click"`: Freesound CC0, Mixkit, Pixabay |
| U03 | **Soft Silicone Button Tap** (`ui_silicone_tap`) | 400 Hz – 3.2 kHz | 35 – 75 ms | -16 to -12 dBFS | 0 ms on button depress | `"soft button press" OR "ui tap muted"`: Wyzowl SFX Kit, Pixabay, Mixkit |
| U04 | **Toggle Switch On/Off** (`ui_toggle_switch`) | 600 Hz – 5.5 kHz | 45 – 95 ms | -15 to -11 dBFS | 0 ms on state flip | `"ui toggle switch" OR "interface switch"`: Mixkit, Wyzowl SFX Kit, Zapsplat |
| U05 | **Mechanical Keycap Thock** (`ui_keycap_thock`) | 220 Hz – 4.2 kHz | 40 – 85 ms | -16 to -12 dBFS | 0 ms per typed char | `"mechanical keyboard thock" OR "single key press"`: Freesound CC0, Pixabay |
| U06 | **Hover Micro-Blop** (`ui_hover_blop`) | 500 Hz – 2.8 kHz | 30 – 65 ms | -20 to -16 dBFS | 0 ms on hover highlight | `"subtle hover sound" OR "minimal ui blip"`: Mixkit, Wyzowl SFX Kit |
| U07 | **Modal Card Slide-In** (`ui_modal_slide`) | 350 Hz – 4.0 kHz | 90 – 160 ms | -17 to -13 dBFS | -40 ms pre-settle | `"ui slide transition" OR "soft card pop"`: Mixkit, Pixabay, Epidemic |
| U08 | **Success Checkmark Ping** (`ui_success_ping`) | 900 Hz – 6.5 kHz | 160 – 340 ms | -14 to -10 dBFS | 0 ms on check stroke end | `"minimal success chime" OR "ui confirm ping"`: Mixkit, Pixabay, Zapsplat |
| U09 | **Notification Bubble Pop** (`ui_notif_pop`) | 450 Hz – 4.5 kHz | 80 – 150 ms | -15 to -11 dBFS | 0 ms on toast appear | `"message notification pop" OR "bubble pop ui"`: Mixkit, Pixabay, Freesound CC0 |
| U10 | **Scroll Wheel Ratchet** (`ui_scroll_ratchet`) | 700 Hz – 5.0 kHz | 20 – 45 ms | -19 to -15 dBFS | 0 ms per detent tick | `"scroll wheel click" OR "dial ratchet"`: Freesound CC0, Sonniss GDC, Wyzowl |
| U11 | **Drag-and-Drop Snap** (`ui_drop_snap`) | 300 Hz – 3.8 kHz | 50 – 110 ms | -15 to -11 dBFS | 0 ms on magnetic lock | `"ui snap" OR "magnetic click lock"`: Wyzowl SFX Kit, Mixkit, Pixabay |
| U12 | **Soft Error / Reject Buzz** (`ui_reject_double`) | 180 Hz – 1.6 kHz | 110 – 190 ms | -15 to -11 dBFS | 0 ms on shake frame 1 | `"subtle ui error" OR "muted double thud"`: Mixkit, Pixabay, Zapsplat |

---

### 5. Mechanical, Camera Shutters, Gears & 3D Servos (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| M01 | **DSLR Mechanical Shutter** (`mech_camera_shutter`) | 400 Hz – 9.5 kHz | 90 – 180 ms | -13 to -9 dBFS | 0 ms on freeze-frame cut | `"camera shutter click" OR "dslr shutter"`: Freesound CC0, Mixkit, Pixabay |
| M02 | **35mm Film Advance / Gate** (`mech_film_advance`) | 300 Hz – 6.5 kHz | 150 – 320 ms | -16 to -12 dBFS | -60 ms pre-cut | `"film camera wind" OR "35mm projector click"`: Freesound CC0, Sonniss GDC |
| M03 | **Precision Lens Focus Whir** (`mech_lens_focus`) | 250 Hz – 3.8 kHz | 180 – 420 ms | -18 to -14 dBFS | 0 ms on DoF rack start | `"camera lens motor" OR "autofocus whir"`: Freesound CC0, Sonniss GDC |
| M04 | **Micro 3D Servo Whir** (`mech_servo_micro`) | 300 Hz – 5.5 kHz | 160 – 380 ms | -16 to -12 dBFS | 0 ms on robotic hinge move | `"small servo motor" OR "robotic actuator"`: Sonniss GDC, Freesound CC0, Pixabay |
| M05 | **Heavy Hydraulic Lock** (`mech_hydraulic_lock`) | 70 Hz – 3.5 kHz | 220 – 480 ms | -13 to -9 dBFS | 0 ms on 3D chassis seat | `"hydraulic latch" OR "heavy mechanical lock"`: Sonniss GDC, Pixabay |
| M06 | **Watch Escapement Gear** (`mech_watch_gear`) | 1.5 kHz – 10.0 kHz | 80 – 220 ms | -18 to -14 dBFS | 0 ms on micro rotation | `"watch mechanism" OR "clockwork gears"`: Freesound CC0, Sonniss GDC |
| M07 | **Aluminum Latch Snap** (`mech_metal_latch`) | 600 Hz – 8.5 kHz | 60 – 130 ms | -14 to -10 dBFS | 0 ms on lid/bezel close | `"metal latch click" OR "precision snap"`: Sonniss GDC, Freesound CC0 |
| M08 | **Pneumatic Air Release** (`mech_air_hiss`) | 900 Hz – 11.0 kHz | 180 – 420 ms | -17 to -13 dBFS | +20 ms post-lock settle | `"pneumatic hiss" OR "air valve release"`: Sonniss GDC, Freesound CC0, Pixabay |
| M09 | **Rotary Dial Detent Series** (`mech_rotary_dial`) | 500 Hz – 6.0 kHz | 150 – 400 ms | -16 to -12 dBFS | 0 ms synced to rotation | `"rotary switch" OR "metal dial turn"`: Freesound CC0, Sonniss GDC |
| M10 | **Magnetic Chassis Clack** (`mech_magnet_clack`) | 350 Hz – 6.5 kHz | 55 – 115 ms | -13 to -9 dBFS | 0 ms on MagSafe/module snap | `"magnet snap" OR "magnetic click"`: Freesound CC0, Wyzowl SFX Kit |

---

### 6. Paper, Pencil, Ink Brush & Editorial Foley (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| F01 | **Graphite Pencil Sketch Stroke** (`foley_pencil_stroke`) | 1.0 kHz – 10.0 kHz | 180 – 520 ms | -17 to -13 dBFS | 0 ms on SVG draw-on start | `"pencil writing paper" OR "graphite sketch"`: Freesound CC0, Pixabay, Zapsplat |
| F02 | **Fountain / Ink Nib Scratch** (`foley_ink_nib`) | 1.5 kHz – 11.5 kHz | 140 – 380 ms | -18 to -14 dBFS | 0 ms on ink line reveal | `"fountain pen scratch" OR "ink pen draw"`: Freesound CC0, Sonniss GDC |
| F03 | **Sumi / Wet Brush Sweep** (`foley_brush_sweep`) | 450 Hz – 6.5 kHz | 200 – 460 ms | -16 to -12 dBFS | -40 ms pre-stroke crest | `"paint brush stroke" OR "calligraphy brush"`: Freesound CC0, Pixabay |
| F04 | **Highlighter Marker Swipe** (`foley_marker_swipe`) | 600 Hz – 7.0 kHz | 220 – 420 ms | -15 to -11 dBFS | 0 ms on highlight wipe | `"marker on paper" OR "highlighter swipe"`: Freesound CC0, Mixkit, Pixabay |
| F05 | **Heavy Stock Page Turn** (`foley_page_turn`) | 350 Hz – 8.0 kHz | 240 – 500 ms | -15 to -11 dBFS | -90 ms pre-scene flip | `"page turn paper" OR "book page flip"`: Freesound CC0, Mixkit, Pixabay |
| F06 | **Paper Tear / Collage Rip** (`foley_paper_rip`) | 500 Hz – 9.5 kHz | 160 – 380 ms | -14 to -10 dBFS | 0 ms on cutout reveal | `"paper rip" OR "cardboard tear"`: Freesound CC0, Pixabay, Zapsplat |
| F07 | **Paper Crumple / Texture** (`foley_paper_crumple`) | 600 Hz – 10.0 kHz | 200 – 450 ms | -17 to -13 dBFS | 0 ms on paper morph | `"paper crumple" OR "crinkle foley"`: Freesound CC0, Pixabay |
| F08 | **Cardstock Desk Slide** (`foley_card_slide`) | 300 Hz – 5.5 kHz | 140 – 300 ms | -16 to -12 dBFS | -50 ms pre-card settle | `"card slide table" OR "paper slide"`: Freesound CC0, Wyzowl SFX Kit |
| F09 | **Rubber Stamp Thump** (`foley_stamp_thump`) | 120 Hz – 2.8 kHz | 90 – 180 ms | -13 to -9 dBFS | 0 ms on badge/label stamp | `"rubber stamp" OR "ink stamp hit"`: Freesound CC0, Mixkit, Zapsplat |
| F10 | **Chalk / Charcoal Shade** (`foley_chalk_shade`) | 900 Hz – 8.5 kHz | 200 – 480 ms | -18 to -14 dBFS | 0 ms on shading pass | `"chalk on board" OR "charcoal drawing"`: Freesound CC0, Pixabay |

---

### 7. Glass, Crystal, Ceramic & Metal Shimmers (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| G01 | **Crystal Glass Clink** (`glass_crystal_clink`) | 2.0 kHz – 12.0 kHz | 180 – 450 ms | -16 to -12 dBFS | 0 ms on specular flash | `"crystal glass clink" OR "delicate glass ping"`: Freesound CC0, Sonniss GDC |
| G02 | **Frosted Glass Slide** (`glass_frosted_slide`) | 800 Hz – 7.0 kHz | 160 – 320 ms | -17 to -13 dBFS | -60 ms pre-panel settle | `"glass slide smooth" OR "frosted glass foley"`: Sonniss GDC, Freesound CC0 |
| G03 | **Prism Refraction Shimmer** (`glass_prism_shimmer`) | 1.8 kHz – 14.0 kHz | 400 – 950 ms | -17 to -13 dBFS | -80 ms pre-caustic peak | `"glass shimmer" OR "crystal sparkle"`: Pixabay, Mixkit, Sonniss GDC |
| G04 | **Ceramic Tile Tap** (`glass_ceramic_tap`) | 900 Hz – 7.5 kHz | 60 – 140 ms | -15 to -11 dBFS | 0 ms on 3D object tap | `"ceramic tap" OR "porcelain click"`: Freesound CC0, Sonniss GDC |
| G05 | **Brushed Titanium Ring** (`glass_titanium_ring`) | 1.2 kHz – 10.5 kHz | 300 – 750 ms | -16 to -12 dBFS | 0 ms on bevel highlight | `"metallic resonance" OR "titanium ping"`: Sonniss GDC, Freesound CC0 |
| G06 | **Singing Bowl Harmonic** (`glass_bowl_harmonic`) | 400 Hz – 6.0 kHz | 800 – 2,200 ms | -18 to -14 dBFS | 0 ms on calm reveal | `"glass harp" OR "singing bowl tone"`: Freesound CC0, Pixabay |
| G07 | **Subtle Ice / Crystal Crack** (`glass_micro_crack`) | 1.5 kHz – 12.0 kHz | 90 – 220 ms | -15 to -11 dBFS | 0 ms on fracture frame | `"ice crack small" OR "glass stress crack"`: Sonniss GDC, Freesound CC0 |
| G08 | **Metallic Sheen Sweep** (`glass_metal_sheen`) | 1.4 kHz – 11.0 kHz | 260 – 520 ms | -17 to -13 dBFS | -100 ms pre-glint peak | `"metallic shimmer sweep" OR "chrome glint"`: Sonniss GDC, Pixabay, Epidemic |
| G09 | **Water Drop / Liquid Bead** (`glass_liquid_drop`) | 500 Hz – 4.5 kHz | 70 – 160 ms | -16 to -12 dBFS | 0 ms on liquid morph | `"single water drop" OR "clean droplet"`: Freesound CC0, Mixkit, Pixabay |
| G10 | **Wind Chime / Air Sparkle** (`glass_air_sparkle`) | 2.5 kHz – 14.0 kHz | 350 – 800 ms | -19 to -15 dBFS | 0 ms on magic/AI reveal | `"subtle sparkle chime" OR "high shimmer"`: Mixkit, Pixabay, Freesound CC0 |

---

### 8. Glitch, Data, Static & Digital Micro-Bursts (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| D01 | **Digital Micro-Glitch Burst** (`data_micro_glitch`) | 600 Hz – 12.0 kHz | 50 – 140 ms | -15 to -11 dBFS | 0 ms on RGB split frame | `"short digital glitch" OR "micro glitch"`: Mixkit, Pixabay, Sonniss GDC |
| D02 | **VHS / Tape Tracking Tear** (`data_tape_tear`) | 250 Hz – 8.5 kHz | 110 – 260 ms | -16 to -12 dBFS | -30 ms pre-cut | `"vhs glitch" OR "tape static burst"`: Freesound CC0, Pixabay, Mixkit |
| D03 | **Data Stream Telemetry** (`data_telemetry_burst`) | 1.2 kHz – 9.0 kHz | 180 – 450 ms | -18 to -14 dBFS | 0 ms on number roll-up | `"data processing sound" OR "computer telemetry"`: Pixabay, Sonniss GDC |
| D04 | **CRT Power-On Zap** (`data_crt_poweron`) | 150 Hz – 11.0 kHz | 140 – 320 ms | -15 to -11 dBFS | 0 ms on screen flash | `"crt tv turn on" OR "screen static zap"`: Freesound CC0, Pixabay |
| D05 | **Bitcrush Frame Stutter** (`data_bitcrush_stutter`) | 400 Hz – 9.5 kHz | 80 – 200 ms | -15 to -11 dBFS | 0 ms on 2-frame stutter | `"bitcrush glitch" OR "digital stutter"`: Sonniss GDC, Pixabay, Mixkit |
| D06 | **Radio Dial Static Flick** (`data_radio_flick`) | 700 Hz – 8.0 kHz | 60 – 150 ms | -17 to -13 dBFS | -20 ms pre-cut | `"radio static short" OR "white noise flick"`: Freesound CC0, Mixkit |
| D07 | **Barcode / Laser Scan Beep** (`data_laser_scan`) | 1.5 kHz – 7.0 kHz | 90 – 220 ms | -17 to -13 dBFS | 0 ms on scanline sweep | `"scanner sweep" OR "sci-fi scan"`: Mixkit, Pixabay, Sonniss GDC |
| D08 | **Electric Arc Micro-Spark** (`data_arc_spark`) | 1.0 kHz – 12.0 kHz | 70 – 180 ms | -15 to -11 dBFS | 0 ms on energy flash | `"electric spark short" OR "short zap"`: Sonniss GDC, Freesound CC0, Pixabay |
| D09 | **Terminal / Code Cascade** (`data_code_cascade`) | 800 Hz – 6.5 kHz | 220 – 600 ms | -19 to -15 dBFS | 0 ms on text decode | `"matrix text decode" OR "rapid typing data"`: Pixabay, Freesound CC0 |
| D10 | **Signal Drop / Power-Down** (`data_power_down`) | 90 Hz – 4.0 kHz | 250 – 550 ms | -15 to -11 dBFS | 0 ms on shutdown fade | `"power down synth" OR "machine shut off"`: Mixkit, Pixabay, Sonniss GDC |

---

## 9. Cartoon / 2D Explainer Pops, Boings & Plucks (10 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| C01 | **Clean Bubble Pop** (`pop_clean_bubble`) | 350 Hz – 3.5 kHz | 55 – 115 ms | -14 to -10 dBFS | 0 ms on scale-in peak | `"bubble pop" OR "clean pop sound"`: Mixkit, Pixabay, Wyzowl SFX Kit |
| C02 | **Cork / Plop Pop** (`pop_cork_plop`) | 250 Hz – 2.8 kHz | 65 – 130 ms | -14 to -10 dBFS | 0 ms on icon overshoot | `"mouth pop" OR "cork plop"`: Freesound CC0, Zapsplat, Mixkit |
| C03 | **Marimba / Woodblock Pluck** (`pop_marimba_pluck`) | 300 Hz – 4.0 kHz | 90 – 200 ms | -15 to -11 dBFS | 0 ms per staggered node | `"woodblock pop" OR "marimba note short"`: Freesound CC0, Pixabay, Mixkit |
| C04 | **Pizzicato String Pluck** (`pop_pizzicato`) | 220 Hz – 3.8 kHz | 110 – 240 ms | -15 to -11 dBFS | 0 ms on infographic bullet | `"pizzicato pluck" OR "playful string pluck"`: Freesound CC0, Pixabay |
| C05 | **Subtle Elastic Boing** (`pop_elastic_boing`) | 180 Hz – 2.5 kHz | 140 – 300 ms | -15 to -11 dBFS | 0 ms on squash-and-stretch | `"soft boing" OR "elastic bounce"`: Zapsplat, Mixkit, Pixabay |
| C06 | **Ascending Pop Cascade** (`pop_cascade_up`) | 400 Hz – 4.8 kHz | 220 – 450 ms | -15 to -11 dBFS | 0 ms on 3-item stagger | `"rising pops" OR "ascending blips"`: Mixkit, Wyzowl SFX Kit, Pixabay |
| C07 | **Descending Shrinking Blop** (`pop_shrink_down`) | 250 Hz – 3.0 kHz | 100 – 190 ms | -16 to -12 dBFS | 0 ms on scale-to-zero exit | `"downward pop" OR "disappear blop"`: Mixkit, Zapsplat, Pixabay |
| C08 | **Cartoon Zip / Fast Slide** (`pop_zip_slide`) | 500 Hz – 6.0 kHz | 100 – 200 ms | -15 to -11 dBFS | -40 ms pre-move | `"cartoon zip" OR "fast slide whistle"`: Zapsplat, Pixabay, Freesound CC0 |
| C09 | **Lightbulb / Idea Ding** (`pop_idea_ding`) | 1.2 kHz – 8.5 kHz | 220 – 500 ms | -14 to -10 dBFS | 0 ms on insight reveal | `"idea ding" OR "bright bell ping"`: Mixkit, Pixabay, Zapsplat |
| C10 | **Playful Finger Snap** (`pop_finger_snap`) | 600 Hz – 8.0 kHz | 60 – 120 ms | -13 to -9 dBFS | 0 ms on instant swap | `"finger snap clean" OR "dry snap"`: Freesound CC0, Pixabay, Mixkit |

---

## 10. Ambient Beds, Room Tones & Studio Atmospheres (8 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| A01 | **Warm Studio Room Tone** (`amb_studio_room`) | 40 Hz – 1.2 kHz | 10,000+ ms (loop) | -34 to -28 dBFS | Continuous bed (-inf fade 300ms) | `"studio room tone" OR "quiet indoor ambience"`: Freesound CC0, Sonniss GDC |
| A02 | **Deep Obsidian Sub-Drone** (`amb_obsidian_drone`) | 35 Hz – 320 Hz | 10,000+ ms (loop) | -28 to -22 dBFS | Continuous under 3D intro | `"dark minimal drone" OR "low ambient pad"`: Pixabay, Sonniss GDC, Freesound CC0 |
| A03 | **Airy High-Tech Hum** (`amb_clean_tech`) | 80 Hz – 2.2 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under UI demo | `"clean lab ambience" OR "subtle tech hum"`: Sonniss GDC, Freesound CC0 |
| A04 | **Analog Vinyl / Film Crackle** (`amb_film_crackle`) | 800 Hz – 10.0 kHz | 10,000+ ms (loop) | -32 to -26 dBFS | Continuous under editorial 2D | `"subtle vinyl crackle" OR "35mm film grain audio"`: Freesound CC0, Pixabay |
| A05 | **Soft Wind / Outdoor Air** (`amb_soft_wind`) | 100 Hz – 3.0 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under narrative world | `"gentle wind ambience" OR "soft breeze"`: Freesound CC0, Pixabay, BBC (non-comm) |
| A06 | **Distant Rain / Quiet Cafe** (`amb_rain_window`) | 200 Hz – 6.0 kHz | 10,000+ ms (loop) | -30 to -24 dBFS | Continuous under storytelling | `"soft rain window" OR "quiet studio rain"`: Freesound CC0, Pixabay |
| A07 | **3D Space / Void Atmosphere** (`amb_space_void`) | 45 Hz – 1.8 kHz | 10,000+ ms (loop) | -28 to -22 dBFS | Continuous under 3D camera flight | `"deep space ambience" OR "ethereal void"`: Sonniss GDC, Pixabay, Freesound CC0 |
| A08 | **Tension Heartbeat Bed** (`amb_tension_pulse`) | 40 Hz – 240 Hz | 8,000+ ms (loop) | -26 to -20 dBFS | Synced to BPM under cold open | `"subtle pulse drone" OR "minimal tension bed"`: Pixabay, Sonniss GDC, Epidemic |

---

## 11. Stingers, Chimes & Logo Resolve Tones (9 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| S01 | **Warm Analog Synth Resolve** (`sting_warm_resolve`) | 120 Hz – 5.0 kHz | 1,200 – 2,600 ms | -12 to -8 dBFS | 0 ms on logo lockup | `"warm logo sting" OR "minimal brand resolve"`: Mixkit, Pixabay, Epidemic |
| S02 | **Two-Note Piano Brand Mark** (`sting_piano_duo`) | 180 Hz – 4.5 kHz | 1,400 – 2,800 ms | -13 to -9 dBFS | 0 ms on wordmark settle | `"minimal piano logo" OR "two note piano sting"`: Pixabay, Mixkit, Artlist |
| S03 | **Glass Chord Harmonic Tail** (`sting_glass_chord`) | 350 Hz – 8.0 kHz | 1,500 – 3,000 ms | -14 to -10 dBFS | 0 ms on Apple/Linear end card | `"glass chord logo" OR "ethereal chime resolve"`: Pixabay, Sonniss GDC |
| S04 | **Low Sub-Chord Authority** (`sting_sub_authority`) | 40 Hz – 1.8 kHz | 1,200 – 2,400 ms | -11 to -7 dBFS | 0 ms on dark monolith ident | `"cinematic logo hit" OR "deep brand sting"`: Sonniss GDC, Pixabay, Mixkit |
| S05 | **Crisp Bell / Mallet Ident** (`sting_mallet_ident`) | 500 Hz – 7.0 kHz | 900 – 1,800 ms | -13 to -9 dBFS | 0 ms on playful 2D logo | `"marimba logo sting" OR "clean chime ident"`: Mixkit, Pixabay, Zapsplat |
| S06 | **Plucked Acoustic Chord** (`sting_acoustic_chord`) | 160 Hz – 5.5 kHz | 1,200 – 2,500 ms | -14 to -10 dBFS | 0 ms on warm editorial outro | `"acoustic guitar logo" OR "warm harp chord"`: Pixabay, Freesound CC0 |
| S07 | **Futuristic Synth Shimmer** (`sting_tech_shimmer`) | 200 Hz – 9.0 kHz | 1,000 – 2,200 ms | -13 to -9 dBFS | 0 ms on AI/product lockup | `"modern tech logo" OR "clean synth ident"`: Mixkit, Pixabay, Epidemic |
| S08 | **Percussive Snap + Tail** (`sting_snap_tail`) | 150 Hz – 8.0 kHz | 700 – 1,500 ms | -12 to -8 dBFS | 0 ms on fast social outro | `"short percussive logo" OR "snappy brand sting"`: Mixkit, Pixabay, Zapsplat |
| S09 | **Silent-Drop Single Ping** (`sting_solo_ping`) | 900 Hz – 6.5 kHz | 800 – 1,800 ms | -14 to -10 dBFS | +60 ms after music cuts dry | `"single minimalist ping" OR "clean bell note"`: Freesound CC0, Mixkit |

---

## 12. Rhythmic Percussion, Ticks & Countdown Pulses (9 Cues)

| ID | Cue Name | Frequency Band | Duration (ms) | Mix Level (dBFS) | Visual Sync Offset | Search Keywords & Verified Sources |
|---|---|---|---:|---|---|---|
| P01 | **Analog Clock Second Tick** (`perc_clock_tick`) | 800 Hz – 7.5 kHz | 25 – 60 ms | -16 to -12 dBFS | 0 ms on beat / counter step | `"clock tick clean" OR "minimal metronome"`: Freesound CC0, Mixkit, Pixabay |
| P02 | **Countdown Sonar Pulse** (`perc_countdown_pulse`) | 500 Hz – 3.5 kHz | 120 – 240 ms | -14 to -10 dBFS | 0 ms on 3-2-1 numerals | `"countdown beep minimal" OR "sonar pulse"`: Mixkit, Pixabay, Zapsplat |
| P03 | **Dry Rimshot / Stick Click** (`perc_rimshot_dry`) | 400 Hz – 8.0 kHz | 45 – 95 ms | -13 to -9 dBFS | 0 ms on kinetic word pop | `"dry rimshot" OR "drumstick click"`: Freesound CC0, Pixabay, Sonniss GDC |
| P04 | **Tight Closed Hi-Hat Tick** (`perc_hihat_tick`) | 3.0 kHz – 14.0 kHz | 30 – 75 ms | -17 to -13 dBFS | 0 ms on 16th-note motion | `"tight closed hihat" OR "crisp hat tick"`: Freesound CC0, Pixabay |
| P05 | **Muted Wood Metronome** (`perc_wood_metro`) | 450 Hz – 3.8 kHz | 35 – 80 ms | -16 to -12 dBFS | 0 ms on KPI / timeline tick | `"wood metronome" OR "claves click"`: Freesound CC0, Mixkit |
| P06 | **Sub-Kick Heartbeat Pulse** (`perc_heartbeat_sub`) | 40 Hz – 180 Hz | 180 – 340 ms | -12 to -8 dBFS | 0 ms on suspense cut | `"deep heartbeat" OR "low bass pulse"`: Pixabay, Mixkit, Sonniss GDC |
| P07 | **Fast Typewriter / Counter Ratchet** (`perc_counter_ratchet`) | 900 Hz – 7.0 kHz | 250 – 800 ms | -17 to -13 dBFS | 0 ms across KPI roll-up | `"counter roll ticks" OR "odometer click"`: Freesound CC0, Wyzowl SFX Kit |
| P08 | **Crisp Clap / Group Snap** (`perc_crisp_clap`) | 500 Hz – 9.0 kHz | 80 – 170 ms | -12 to -8 dBFS | 0 ms on beat-flip cut | `"tight hand clap" OR "dry clap"`: Freesound CC0, Pixabay, Mixkit |
| P09 | **Brush Snare Swish Accent** (`perc_brush_accent`) | 1.0 kHz – 11.0 kHz | 120 – 260 ms | -16 to -12 dBFS | -30 ms pre-editorial cut | `"jazz brush snare" OR "soft snare swish"`: Freesound CC0, Pixabay |

---

## 9. Anti-Patterns (Never Do)

- **Synthesized beep/click spam:** Generating raw sine/square blips in Python or WebAudio for every letter or UI card. It sounds like a cheap template and fatigues ears within 3 seconds.
- **Cutting every single move on the kick:** Turns a 30-second launch film into a robotic PowerPoint slideshow. Reserve kick downbeats for hero arrivals and CTA reveals; cut travel moves on off-grid whooshes.
- **Single-pass `loudnorm` on final delivery:** Dynamic single-pass mode pumps quiet intros and crushes transients. Always run two-pass linear `loudnorm`.
- **Hot mastering at −11 LUFS / −0.1 dBFS:** Triggers harsh platform limiting and AAC inter-sample clipping on mobile speakers.
- **Unvaried duplicate SFX:** Repeating the exact same unmodified whoosh 12 times in a row. Always rotate 3–5 samples or shift pitch/trim.
- **Dead-air gaps mid-promo:** Unintended silence (>150 ms) kills momentum unless it is a deliberate pre-drop breath (≤400 ms).
- **Forgetting `normalize=0` in FFmpeg `amix`:** Silently crushes bed loudness whenever you add more SFX inputs.

## 9A. Voiceover (TTS / Human VO) Integration, Sidechain Ducking & Word-Synced Pacing

When a motion video includes narration (YouTube explainers, product walkthroughs, narrated launch films), treat voiceover as the **primary rhythm anchor** above the music bed:

### 1. Voiceover Loudness & Clarity Targets
- Normalize and EQ the dry voiceover stem first: gentle high-pass at `80 Hz`, subtle presence lift (`+1.5 to +2.5 dB` around `3 kHz`), and de-ess if sibilant.
- Target **-16.0 LUFS** integrated for the isolated voiceover track, then sum with ducked music + Foley so the final mastered program hits **-14.0 LUFS (±0.5 LU)** and **<= -1.0 dBTP**.

### 2. Music Ducking Under Speech (-6 to -10 dB)
- Never leave a full-volume music bed fighting narration. Apply automatic sidechain compression (`ffmpeg sidechaincompress` with `threshold=0.04:ratio=4:attack=20:release=250`) or keyframed volume envelopes that duck the music bed **-6 to -10 dB** whenever voiceover is active, and swell back up cleanly during 1.0 to 1.5 s visual payoff holds and the end card.

### 3. Local & Cloud TTS Engines With Word-Boundary Alignment
- **Natural local English VO:** `kokoro-82m` or `kokoro-onnx` (fast, clean studio cadence, zero API latency).
- **Fast multilingual VO with word timestamps:** `edge-tts==7.2.8` (request explicit word boundaries) or **ElevenLabs** with timestamps API.
- **Forced alignment fallback:** When using human voiceover or raw audio, run Whisper (`@remotion/whisper-webgpu` or `faster-whisper`) to export word-level JSON timestamps and drive both kinetic caption highlights and cut timing from the same source of truth.
- **Breath-pause rule:** Insert **10 frames** (0.33 s) between sentences inside a paragraph and **30 frames** (1.0 s) at paragraph/scene boundaries so visual transitions breathe naturally instead of colliding with spoken words.

## 10. Pre-Ship Audio QA Checklist

- [ ] Integrated loudness verified via `ebur128`: **−14.0 LUFS (±0.5 LU)**.
- [ ] True Peak verified on the final AAC-muxed MP4: **≤ −1.0 dBTP** (zero clipping).
- [ ] Mix auditioned in mono: zero vanishing whooshes or hollow phase cancellation.
- [ ] Every hero payoff / logo reveal lands within **±1 frame (±33 ms at 30 fps)** of its cue/kick.
- [ ] Every travel whoosh peaks **0–60 ms before** its cut, never late.
- [ ] Zero raw synthesized beeps; all SFX are real, varied, royalty-free 48 kHz WAV samples.
- [ ] Music bed holds cleanly under the end card and fades smoothly over the final 0.5–1.0 s.
- [ ] SFX are attached per-action (leading transition cuts by 3–6 frames) and the music stem is fitted to the film length, running cleanly under the end card.
- [ ] When voiceover is present: VO normalized to -16 LUFS, music sidechain-ducked -6 to -10 dB under speech, and breath pauses (10f/30f) aligned to visual cuts.
