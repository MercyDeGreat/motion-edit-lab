# Motion Edit Lab

**18 tool-agnostic professional motion design and 2D/3D animation skills for product launch videos, YouTube explainers, UI showcases, and viral social ads.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat).

Motion Edit Lab is a complete skill library for AI assistants and motion designers. Drop in your product screenshots, logo, or photos with 1–2 prompts and get studio-grade storyboards, shot lists, sound cue sheets, code-rendered videos, or animation recipes, built from measured benchmarks across Apple, Google, Anthropic, Linear, Raycast, Stripe, Figma, Spotify, Duolingo, Vox, Kurzgesagt, Johnny Harris, Fireship, and viral X/TikTok motion studios.

The skills teach **craft, physics, and timing, not one app's buttons**. Springs, cubic-bezier curves, 3D camera rigs, safe zones, beat-synced audio, and visual QA apply in any tool.

## Install

**skills.sh CLI (Cursor, Codex, Claude Code, Copilot, Gemini CLI, and other agents):**

```bash
npx skills add MercyDeGreat/motion-edit-lab
```

Add `-g` to install globally, or `--skill <folder-name>` to install one skill, for example `--skill motion-kinetic-typography`. List the skills without installing:

```bash
npx skills add MercyDeGreat/motion-edit-lab --list
```

**Claude Code plugin:**

```text
/plugin marketplace add MercyDeGreat/motion-edit-lab
/plugin install motion-edit-lab@motion-edit-lab
```

**Codex plugin:**

```bash
codex plugin marketplace add MercyDeGreat/motion-edit-lab
codex plugin add motion-edit-lab@motion-edit-lab
```

**Manual clone:**

```bash
git clone https://github.com/MercyDeGreat/motion-edit-lab.git
cp -r motion-edit-lab/skills/* ~/.claude/skills/   # Claude Code
cp -r motion-edit-lab/skills/* ~/.agents/skills/   # Codex and other agents
```

The repository ships `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, and a root `plugin.json` (Agent Plugins 1.0 manifest), so each installer finds the 18 skills in `skills/`.

**One-command pipeline** (brief to storyboard, render, sound mix, and QA report):

```bash
pip install -r scripts/requirements.txt
python3 scripts/run_pipeline.py --brief scripts/sample_brief.json --out-dir out/sample
```

## Tool-agnostic by design

All 18 skills work with:

- **Remotion & Motion (Framer Motion)**: direct code-based 2D/3D video and web rendering
- **Adobe After Effects**: keyframes, graph editor, expressions, 3D cameras
- **Blender, Cinema 4D & Spline**: 3D product reveals, studio lighting, floating UI stages
- **Rive & Lottie**: interactive 60 fps web and app motion
- **AI Video Generators (Veo, Kling, Runway, Luma, Sora)**: hybrid directorial prompting and shot chaining

## What's inside

- **2D & 3D craft:** Disney principles for modern motion, spring/bezier physics, 3D lighting and camera choreography, kinetic typography, seamless transitions, and cohesive brand visual systems.
- **Format blueprints:** Flagship product launch videos, YouTube explainers, real-UI app showcases, 9:16 viral social ads with exact 2026 safe zones, and animated data/infographic storytelling.
- **Sound, production & QA:** **108 verified real royalty-free sounds across 14 categories** with zero-repetition rotation, SFX-led cutting, -14 LUFS mastering, **83 reverse-engineered technique families** across **48 analyzed reference videos**, Remotion anti-CSS-slop architecture, `drei`/HDR 3D + scripted Blender hero plates, AI-hybrid motion workflows, interactive web motion, and a mandatory pre-ship visual QA gate.

## The 18 skills

### Setup

| # | Skill | What it covers |
|---|---|---|
| 00 | [Motion Edit Lab Onboarding](skills/motion-edit-lab-onboarding/SKILL.md) | Use this on the first conversation with a new owner to set up Motion Edit Lab and route them effortlessly into its 18-skill 2D/3D motion design and animation suite. |

### Core 2D & 3D Motion Craft

| # | Skill | What it covers |
|---|---|---|
| 01 | [Motion 2D Animation Fundamentals](skills/motion-2d-animation-fundamentals/SKILL.md) | Use when animating 2D shapes, UI elements, icons, illustrations, or vector graphics in Remotion, CSS, Framer Motion, Lottie, or After Effects to achieve studio-grade timing, easing, weight, and physicality. |
| 02 | [Motion 3D Animation Craft](skills/motion-3d-animation-craft/SKILL.md) | Build 3D product reveals, brand idents, floating UI stages, and Blender 5.x headless/MCP pipelines with Geometry Nodes, Grease Pencil 3.0 hybrid cel, pre-render frustum margin checks, AgX, and studio HDRI lighting. |
| 03 | [Motion Kinetic Typography](skills/motion-kinetic-typography/SKILL.md) | Use when designing or animating headlines, beat-synced word reveals, launch-film copy, variable fonts, or sound-off captions in the style of Apple, Spotify, Linear, Nike, or Anthropic. |
| 04 | [Motion Transitions and Camera](skills/motion-transitions-and-camera/SKILL.md) | Use when choreographing scene-to-scene transitions, virtual 2D/3D camera rigs, match cuts, whip pans, speed ramps, parallax depth planes, or UI-to-world continuity in motion videos. |
| 05 | [Motion Brand Visual Systems](skills/motion-brand-visual-systems/SKILL.md) | Use when establishing a cohesive visual and motion identity across an entire video or campaign, covering palettes, accent/glow discipline, modular grids, card elevation, motion design tokens, and multi-aspect-ratio adaptation. |

### Format-Specific Motion Blueprints

| # | Skill | What it covers |
|---|---|---|
| 06 | [Product Launch Video Motion Blueprint](skills/product-launch-video-motion-blueprint/SKILL.md) | Use when storyboarding, directing, animating, or editing a flagship product, app, or feature launch video (15s–90s) for web, social, or keynote release. |
| 07 | [YouTube Explainer Motion Design](skills/youtube-explainer-motion-design/SKILL.md) | Use when planning, storyboarding, or animating high-retention YouTube explainer, documentary, or educational videos (3–20+ min) in Vox, Kurzgesagt, Johnny Harris, Cleo Abram, or Fireship styles. |
| 08 | [UI and App Motion Showcase](skills/ui-and-app-motion-showcase/SKILL.md) | Use when turning real software, mobile apps, or web dashboards into cinematic motion graphics, product demos, 3D device showcases, or interactive UI walkthroughs. |
| 09 | [Short-Form Vertical & Social Viral Motion Ads](skills/short-form-vertical-social-viral-motion-ads/SKILL.md) | Use when designing, pacing, captioning, or animating 9:16 vertical or feed-native short-form motion ads (10s–30s) for TikTok, Instagram Reels, YouTube Shorts, and X. |
| 10 | [Animated Data & Infographic Storytelling](skills/animated-data-infographic-storytelling/SKILL.md) | Use when animating charts, KPI roll-up counters, comparison bars, financial, SaaS, climate, or product metrics, timelines, or turning raw CSV/JSON datasets into clear visual stories. |

### Sound, Production Pipelines & QA

| # | Skill | What it covers |
|---|---|---|
| 11 | [Motion Sound Design and Beat Sync](skills/motion-sound-design-and-beat-sync/SKILL.md) | Design, layer, sync, and master audio for motion graphics and narrated launch/explainer videos with 108 verified real royalty-free stems, zero-repetition rotation, TTS/VO sidechain ducking, word-timestamp sync, and -14 LUFS mastering. |
| 12 | [Remotion Programmatic Video Production](skills/remotion-programmatic-video-production/SKILL.md) | Build, animate, sync, and render 2D/3D motion graphics and narrated product videos in Remotion, with multi-engine routing (Manim, Motion Canvas, Apache-2.0 HyperFrames) and Whisper word-synced captions. |
| 13 | [AI Video Prompting and Hybrid Motion Workflows](skills/ai-video-prompting-and-hybrid-motion-workflows/SKILL.md) | Direct 2026 AI video generators (Veo 3, Kling 2.5, Runway Gen-4.5, Seedance, Wan 2.2) with Blender previs camera-lock, SAM2/MatAnyone alpha matting, and Depth-Anything-V2 depth-occluded 2D typography. |
| 14 | [Interactive Web Motion, Lottie, and Rive](skills/interactive-web-motion-lottie-and-rive/SKILL.md) | Design and implement 60fps interactive web motion using dotLottie v2.0 (Rust/WASM with themes and state machines), Rive View Models and Data Binding, scroll-linked storytelling, and WCAG 2.2 AA reduced motion. |
| 15 | [Motion QA, Measurement, and Critique Protocol](skills/motion-qa-measurement-and-critique-protocol/SKILL.md) | Pre-delivery visual and technical QA combining contact-sheet audits, per-frame bounding-box edge-margin sweeps, frozen-frame and SSIM flicker detection, WCAG 2.2 AA pixel contrast checks, and -14 LUFS verification. |

### Reference Analysis & Storyboarding

| # | Skill | What it covers |
|---|---|---|
| 16 | [motion-video-analysis](skills/motion-video-analysis/SKILL.md) | Use when asked to study, break down, or learn from motion design / ad / explainer / launch videos (TikTok, YouTube, X): download, measure cuts and loudness, write shot-by-shot breakdowns, and add patterns to the motion technique library. |
| 17 | [motion-storyboard-from-brief](skills/motion-storyboard-from-brief/SKILL.md) | Use when given a motion design / animation / launch video / social ad brief and asked for a storyboard, shot list, or generation prompts (video AI, image sequence, or code-based motion like Remotion/Motion). |

## Runnable tools, audio pack, and tests

| Folder | What it contains |
|---|---|
| [`scripts/`](scripts/) | Runnable Python CLIs: [`run_pipeline.py`](scripts/run_pipeline.py) for the one-command brief-to-MP4 pipeline (storyboard, optional voiceover and word-timed captions, zero-repetition audio, render, -14 LUFS master, QA gate), [`qa_audit.py`](scripts/qa_audit.py) for pre-delivery visual and audio QA (probe, edge-margin sweep, frozen and empty-frame streaks, SSIM flicker, WCAG contrast, EBU R128 loudness, contact sheet), [`analyze_video.py`](scripts/analyze_video.py) for reverse-engineering reference videos (cuts, shot lengths, loudness, onsets, cut-to-onset sync, contact sheet), and [`audio_picker.py`](scripts/audio_picker.py) for zero-repetition stem selection. See [`scripts/README.md`](scripts/README.md). |
| [`audio/`](audio/) | Starter pack of 87 real royalty-free Mixkit stems across all 14 categories under `audio/stems/`, with repo-relative [`audio/manifest.json`](audio/manifest.json), the full 108-stem [`audio/catalog.json`](audio/catalog.json), and [`audio/usage_log.json`](audio/usage_log.json). See [`audio/README.md`](audio/README.md). |
| [`library/techniques.json`](library/techniques.json) | Public, machine-readable export of the 83 reverse-engineered technique families: id, name, category, cluster, description, why it works, timing and pacing notes, when to use, when to avoid, a ready-to-paste prompt, and public reference links. |
| [`gallery/index.html`](gallery/index.html) | Self-contained, offline technique gallery generated by [`scripts/build_gallery.py`](scripts/build_gallery.py). Instant search, cluster filter pills, an "83 technique families" count badge, light and dark mode, and a live animated CSS/SVG motion preview for every family with replay, plus expandable details, references, and a copyable prompt. Open it directly in a browser or through the review studio at `/gallery/`. |
| [`studio/index.html`](studio/index.html) | UI for the local click-the-frame review studio served by [`scripts/review_studio.py`](scripts/review_studio.py). Play, frame-step, and scrub a video, see QA flags on the timeline, click any frame to drop a numbered revision pin, and copy a timestamped Markdown revision prompt for your AI assistant. |
| [`tests/`](tests/) | Automated tests that run the scripts against the bundled audio pack and the showcase videos in `examples/`. |

```bash
pip install -r scripts/requirements.txt
python3 scripts/qa_audit.py examples/03-3d-animation-optica-lens.mp4 --contact-sheet qa_optica.jpg
python3 scripts/analyze_video.py examples/05-launch-video-arc-studio-9x16.mp4 --out-dir analysis/arc
python3 scripts/audio_picker.py --verify
python3 -m unittest discover -s tests -v
```

**Review studio and technique gallery:**

```bash
python3 scripts/review_studio.py examples/03-3d-animation-optica-lens.mp4 --qa qa_report.json
python3 scripts/review_studio.py            # opens on the first example, switch videos in the UI
python3 scripts/build_gallery.py            # rebuild gallery/index.html from library/techniques.json
```

## Quick start

1. Clone this repository or copy the `skills/` folder into your AI assistant's skills directory.
2. Drop in your real product screenshots, logo, or photos plus 1–2 sentences describing the format, tone, and runtime.
3. Let the assistant route to the matching skills, enforce real-asset and audio standards, and run the contact-sheet QA check before final delivery.

## Flagship examples

Five brand-new flagship films, one per category, are in [`examples/`](examples/). Each has its own real royalty-free soundtrack, with no music or sound effect reused across films (33 stems in total, 0 repeats), and each is mastered to about -14 LUFS. See the [examples showcase](examples/README.md) for specs and the audio stems used in each film.

| Motion Graphics | 2D Character Animation | 3D Studio Hardware |
|---|---|---|
| [![Tokyo Rail](examples/posters/01-motion-graphics-tokyo-rail.jpg)](examples/01-motion-graphics-tokyo-rail.mp4) | [![The Last Train and the Red Umbrella](examples/posters/02-2d-animation-rainy-station.jpg)](examples/02-2d-animation-rainy-station.mp4) | [![OPTICA 50mm f/1.2](examples/posters/03-3d-animation-optica-lens.jpg)](examples/03-3d-animation-optica-lens.mp4) |
| [Tokyo Rail: 40 Million Daily](examples/01-motion-graphics-tokyo-rail.mp4), 16:9, 18 s, 7.83 MB, -14.1 LUFS | [The Last Train and the Red Umbrella](examples/02-2d-animation-rainy-station.mp4), 16:9, 18 s, 12.61 MB, -13.7 LUFS | [OPTICA 50mm f/1.2](examples/03-3d-animation-optica-lens.mp4), 16:9, 18 s, 12.92 MB, -14.0 LUFS |

| Visual-Metaphor Explainer | 9:16 Product Launch Film |
|---|---|
| [![Why Space Is Silent](examples/posters/04-explainer-why-space-is-silent.jpg)](examples/04-explainer-why-space-is-silent.mp4) | [![Arc Studio](examples/posters/05-launch-video-arc-studio-9x16.jpg)](examples/05-launch-video-arc-studio-9x16.mp4) |
| [Why Space Is Silent](examples/04-explainer-why-space-is-silent.mp4), 16:9, 18 s, 8.58 MB, -14.1 LUFS | [Arc Studio: One Canvas. Zero Friction.](examples/05-launch-video-arc-studio-9x16.mp4), 9:16, 15 s, 4.37 MB, -13.9 LUFS |

## License

MIT. See [LICENSE](LICENSE).
