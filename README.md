# Motion Edit Lab

**Turn your AI assistant into a motion design and 2D/3D animation studio.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat).

Motion Edit Lab is a library of 18 motion design skills built from measured benchmarks across Apple, Google, Anthropic, Linear, Raycast, Stripe, Figma, Spotify, Duolingo, Vox, Kurzgesagt, Johnny Harris, Fireship, and top social motion studios. Drop in your product screenshots, logo, or photos, write a short prompt in plain English, and get studio-grade storyboards, shot lists, sound cues, or rendered videos.

---

## Start in 30 seconds

**1. Install with one command** (works in Cursor, Claude Code, Codex, Copilot, Gemini CLI, and other AI assistants):

```bash
npx skills add MercyDeGreat/motion-edit-lab
```

**2. Prompt your AI in plain English:**

> "Make a 15-second 9:16 product launch video for my app using these screenshots. Keep the pacing crisp, use real sound design, and run a visual check before finishing."

That is it. You never have to touch Python, scripts, or config files unless you want to.

---

## What it makes

Five flagship films built with these skills, one per category. Each uses its own real royalty-free soundtrack with zero repeated sounds across films, mastered to -14 LUFS. See the [full showcase](examples/README.md) for specs and audio credits.

| Motion Graphics | 2D Character Animation | 3D Studio Hardware |
|---|---|---|
| [![Tokyo Rail](examples/posters/01-motion-graphics-tokyo-rail.jpg)](examples/01-motion-graphics-tokyo-rail.mp4) | [![The Last Train and the Red Umbrella](examples/posters/02-2d-animation-rainy-station.jpg)](examples/02-2d-animation-rainy-station.mp4) | [![OPTICA 50mm f/1.2](examples/posters/03-3d-animation-optica-lens.jpg)](examples/03-3d-animation-optica-lens.mp4) |
| [Tokyo Rail: 40 Million Daily](examples/01-motion-graphics-tokyo-rail.mp4) (16:9, 18s) | [The Last Train and the Red Umbrella](examples/02-2d-animation-rainy-station.mp4) (16:9, 18s) | [OPTICA 50mm f/1.2](examples/03-3d-animation-optica-lens.mp4) (16:9, 18s) |

| Visual-Metaphor Explainer | 9:16 Product Launch Film |
|---|---|
| [![Why Space Is Silent](examples/posters/04-explainer-why-space-is-silent.jpg)](examples/04-explainer-why-space-is-silent.mp4) | [![Arc Studio](examples/posters/05-launch-video-arc-studio-9x16.jpg)](examples/05-launch-video-arc-studio-9x16.mp4) |
| [Why Space Is Silent](examples/04-explainer-why-space-is-silent.mp4) (16:9, 18s) | [Arc Studio: One Canvas. Zero Friction.](examples/05-launch-video-arc-studio-9x16.mp4) (9:16, 15s) |

---

## Works with any motion tool

The skills teach **craft, physics, and timing, not one app's buttons**, so they work everywhere:

- **Remotion & Motion (Framer Motion):** code-based 2D/3D videos and web animations
- **Adobe After Effects:** keyframes, graph editor, expressions, 3D cameras
- **Blender, Cinema 4D & Spline:** 3D product reveals, studio lighting, floating UI stages
- **Rive & Lottie:** interactive 60 fps web and app motion
- **AI Video Generators (Veo, Kling, Runway, Seedance, Wan):** directorial prompting and hybrid workflows

## What is included

- **18 specialized skills** covering 2D/3D craft, kinetic typography, camera transitions, launch videos, YouTube explainers, UI showcases, 9:16 social ads, animated charts, sound design, and visual QA.
- **83 reverse-engineered technique families** from 48 analyzed reference videos (open [`gallery/index.html`](gallery/index.html) in any browser to search and preview them offline).
- **87 real royalty-free audio stems** bundled across 14 categories in [`audio/`](audio/) (part of the full 108-stem catalog) with zero-repeat tracking.

<details>
<summary><strong>Browse all 18 skills</strong></summary>

### Setup

| # | Skill | What it covers |
|---|---|---|
| 00 | [Motion Edit Lab Onboarding](skills/motion-edit-lab-onboarding/SKILL.md) | First-time setup and routing across the 18-skill suite. |

### Core 2D & 3D Motion Craft

| # | Skill | What it covers |
|---|---|---|
| 01 | [Motion 2D Animation Fundamentals](skills/motion-2d-animation-fundamentals/SKILL.md) | Timing, easing, weight, and physicality for 2D shapes, UI, and vector graphics. |
| 02 | [Motion 3D Animation Craft](skills/motion-3d-animation-craft/SKILL.md) | 3D product reveals, brand idents, floating UI stages, Blender 5.x headless/MCP, Geometry Nodes, Grease Pencil 3.0, and studio lighting. |
| 03 | [Motion Kinetic Typography](skills/motion-kinetic-typography/SKILL.md) | Beat-synced headlines, word reveals, variable fonts, and sound-off captions. |
| 04 | [Motion Transitions and Camera](skills/motion-transitions-and-camera/SKILL.md) | Overlapping transitions, speed-ramped 2D/3D camera rigs, match cuts, and parallax depth. |
| 05 | [Motion Brand Visual Systems](skills/motion-brand-visual-systems/SKILL.md) | Palettes, grids, card elevation, motion tokens, and multi-aspect adaptation. |

### Format Blueprints

| # | Skill | What it covers |
|---|---|---|
| 06 | [Product Launch Video Motion Blueprint](skills/product-launch-video-motion-blueprint/SKILL.md) | Flagship product, app, or feature launch videos (15s to 90s). |
| 07 | [YouTube Explainer Motion Design](skills/youtube-explainer-motion-design/SKILL.md) | High-retention YouTube explainers and visual-metaphor storytelling (Vox, Kurzgesagt, Fireship styles). |
| 08 | [UI and App Motion Showcase](skills/ui-and-app-motion-showcase/SKILL.md) | Turning real software, mobile apps, and dashboards into cinematic demos. |
| 09 | [Short-Form Vertical & Social Viral Motion Ads](skills/short-form-vertical-social-viral-motion-ads/SKILL.md) | 9:16 vertical ads (10s to 30s) for TikTok, Reels, Shorts, and X with safe zones. |
| 10 | [Animated Data & Infographic Storytelling](skills/animated-data-infographic-storytelling/SKILL.md) | Animated charts, KPI counters, timelines, and CSV/JSON visual stories. |

### Sound, Production Pipelines & QA

| # | Skill | What it covers |
|---|---|---|
| 11 | [Motion Sound Design and Beat Sync](skills/motion-sound-design-and-beat-sync/SKILL.md) | Real royalty-free stems, zero-repeat rotation, voiceover sidechain ducking, word-timestamp sync, and -14 LUFS mastering. |
| 12 | [Remotion Programmatic Video Production](skills/remotion-programmatic-video-production/SKILL.md) | Remotion 2D/3D production, multi-engine routing (Manim, Motion Canvas, HyperFrames), and Whisper captions. |
| 13 | [AI Video Prompting and Hybrid Motion Workflows](skills/ai-video-prompting-and-hybrid-motion-workflows/SKILL.md) | Directing 2026 AI video models (Veo 3, Kling 2.5, Runway Gen-4.5, Seedance, Wan 2.2) with Blender previs and depth compositing. |
| 14 | [Interactive Web Motion, Lottie, and Rive](skills/interactive-web-motion-lottie-and-rive/SKILL.md) | 60 fps web motion with dotLottie v2.0, Rive View Models, scroll storytelling, and WCAG reduced motion. |
| 15 | [Motion QA, Measurement, and Critique Protocol](skills/motion-qa-measurement-and-critique-protocol/SKILL.md) | Contact-sheet audits, edge-margin sweeps, frozen/flicker detection, contrast checks, and -14 LUFS verification. |

### Reference Analysis & Storyboarding

| # | Skill | What it covers |
|---|---|---|
| 16 | [motion-video-analysis](skills/motion-video-analysis/SKILL.md) | Reverse-engineering reference videos (cuts, loudness, shot-by-shot breakdowns). |
| 17 | [motion-storyboard-from-brief](skills/motion-storyboard-from-brief/SKILL.md) | Turning a brief into a storyboard, shot list, and generation prompts. |

</details>

<details>
<summary><strong>Other ways to install (Claude Code plugin, Codex plugin, manual copy)</strong></summary>

**Install one skill or list skills with skills.sh:**

```bash
npx skills add MercyDeGreat/motion-edit-lab --list
npx skills add MercyDeGreat/motion-edit-lab -g
npx skills add MercyDeGreat/motion-edit-lab --skill motion-kinetic-typography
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

</details>

<details>
<summary><strong>Optional tools for developers and power users (CLI pipeline, QA audit, review studio, tests)</strong></summary>

You do not need any of these to use the skills. They are included for automated pipelines, local QA, and visual review.

| Folder | What it contains |
|---|---|
| [`scripts/`](scripts/) | Python CLIs: [`run_pipeline.py`](scripts/run_pipeline.py) (one-command brief to MP4), [`qa_audit.py`](scripts/qa_audit.py) (pre-delivery visual and audio QA), [`analyze_video.py`](scripts/analyze_video.py) (reference video breakdown), [`audio_picker.py`](scripts/audio_picker.py) (zero-repeat stem selector), [`review_studio.py`](scripts/review_studio.py) (local review server), and [`build_gallery.py`](scripts/build_gallery.py) (offline gallery generator). See [`scripts/README.md`](scripts/README.md). |
| [`audio/`](audio/) | 87 real royalty-free Mixkit stems across 14 categories, repo-relative [`audio/manifest.json`](audio/manifest.json), full 108-stem [`audio/catalog.json`](audio/catalog.json), and [`audio/usage_log.json`](audio/usage_log.json). |
| [`library/techniques.json`](library/techniques.json) | Machine-readable export of all 83 technique families. |
| [`gallery/index.html`](gallery/index.html) | Self-contained offline technique gallery with live animated previews. |
| [`studio/index.html`](studio/index.html) | Click-the-frame local review studio UI with QA timeline markers and copyable revision prompts. |
| [`tests/`](tests/) | Automated test suite (33 tests). |

```bash
pip install -r scripts/requirements.txt

# One-command brief to MP4 + QA report
python3 scripts/run_pipeline.py --brief scripts/sample_brief.json --out-dir out/sample

# Pre-delivery QA audit
python3 scripts/qa_audit.py examples/03-3d-animation-optica-lens.mp4 --contact-sheet qa_optica.jpg

# Open local click-the-frame review studio and technique gallery
python3 scripts/review_studio.py

# Run all 33 automated tests
python3 -m unittest discover -s tests -v
```

</details>

## License

MIT. See [LICENSE](LICENSE).
