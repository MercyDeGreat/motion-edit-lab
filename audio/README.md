# Motion Edit Lab audio pack

Real royalty-free music beds, ambience, and Foley for motion videos, organized into 14 categories.

## What is bundled

The full Motion Edit Lab library holds **108 verified stems**. Together they weigh about 163 MB, which is above the practical size for a lightweight repository, so this repository ships a **starter pack of 87 stems** (about 59 MB) under `audio/stems/<category>/`. The starter pack covers all 14 categories and includes every Foley, whoosh, click, chime, impact, and ambience stem except one large ambience file, plus two music beds in each of the five music categories.

| File | Purpose |
|---|---|
| `audio/manifest.json` | Index of the bundled stems. Every `path` is repo-relative, for example `audio/stems/05_air_silk_wind_whooshes/short_wind_swoosh.mp3`. |
| `audio/catalog.json` | All 108 stems with `bundled: true/false`, category, type, duration, sonic character, best-for and never-use-for tags, SHA256, and source URL. |
| `audio/usage_log.json` | Which stems each finished project used. Used by the picker to enforce zero repetition. |
| `audio/stems/` | The audio files, one folder per category. |

## Categories

1. `01_paper_ink_brush_foley`: paper, ink, brush, and liquid Foley
2. `02_zen_acoustic_piano_koto_beds`: zen acoustic, piano, and meditative beds
3. `03_cinematic_orchestral_epic_beds`: cinematic orchestral and epic beds
4. `04_modern_editorial_tech_beds`: modern editorial and tech beds
5. `05_air_silk_wind_whooshes`: air, silk, and wind whooshes
6. `06_glass_crystal_ceramic_shimmers`: glass, crystal, and ceramic shimmers
7. `07_tactile_ui_hardware_clicks`: tactile UI and hardware clicks
8. `08_2d_playful_pop_cartoon_foley`: playful 2D pop and cartoon Foley
9. `09_nature_room_ambience`: nature and room ambience
10. `10_cinematic_impacts_risers_resolves`: cinematic impacts, risers, and resolves
11. `11_vintage_vinyl_projector_analog`: vintage vinyl, projector, and analog texture
12. `12_wood_cloth_leather_organic_foley`: wood, cloth, and organic Foley
13. `13_acoustic_guitar_flute_warm_beds`: warm acoustic guitar and flute beds
14. `14_upbeat_motion_synth_groove_beds`: upbeat synth and groove beds

## License and source

Every stem comes from Mixkit (`assets.mixkit.co`) and is provided under the Mixkit Stock Free License: free for commercial and personal use in videos and projects. Check the current Mixkit license terms before redistributing the raw files on their own. Each entry keeps its `source_url`.

## Zero-repetition rule

Never reuse the same music bed or a small recycled sound pool across different videos. Pick stems with the CLI:

```bash
python3 scripts/audio_picker.py --verify
python3 scripts/audio_picker.py --category 13 --type music_bed --exclude-used --log-project my_new_film
```

## Expanding to the full 108 stems

1. Open `audio/catalog.json` and find entries with `"bundled": false`.
2. Download each one from its `source_url`.
3. Save it at the listed `path` (for example `audio/stems/02_zen_acoustic_piano_koto_beds/piano_reflections.mp3`).
4. Copy the entry into `audio/manifest.json`, set `"bundled": true`, and update `total_files` and `categories`.
5. Run `python3 scripts/audio_picker.py --verify`.

To confirm a download matches the verified original, compare `sha256sum <file>` with the entry's `sha256`.
