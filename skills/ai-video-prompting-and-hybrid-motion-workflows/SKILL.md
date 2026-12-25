---
name: AI Video Prompting and Hybrid Motion Workflows
description: Direct 2026 AI video generators (Veo 3, Kling 2.5, Runway Gen-4.5, Seedance, Wan 2.2) with Blender previs camera-lock, SAM2/MatAnyone alpha matting, and Depth-Anything-V2 depth-occluded 2D typography.
---

# AI Video Prompting and Hybrid Motion Workflows

AI video models generate striking 4–10 second cinematic plates, 3D materials, and macro textures: but they struggle with crisp UI, exact typography, and multi-shot continuity. Commercial-grade results come from **disciplined prompting + keyframe anchoring + hybrid compositing** (AI generates cinematic/3D B-roll; Remotion or After Effects owns typography, real brand UI, and frame-locked timing).

## 1. The 6-Part Commercial Prompt Anatomy

Every generation prompt must specify six concrete layers and **only ONE primary action per 5-second clip**:

1. **Subject:** Exact physical object or character, material finish, proportions, and color anchors.
2. **Action (Continuous):** One clear physical motion written as ongoing movement (never cram 3 sequential actions into 5 seconds).
3. **Camera Move + Anchor:** Explicit camera trajectory **and what stays still** (e.g., *"slow 10-degree dolly-in on motorized slider, studio background completely stationary"*).
4. **Lens & Lighting:** Focal length, depth of field, key/rim light direction, color temperature (e.g., *"85 mm macro, f/2.0 shallow DOF, cool cyan rim light from top-left on matte obsidian backdrop"*).
5. **Style & Texture:** Commercial finish, surface micro-detail, palette mood (e.g., *"studio hardware launch film, brushed anodized aluminum, subtle film grain, deep blacks"*).
6. **Motion Speed & Pacing:** Explicit temporal feel (*"deliberate slow motion 60 fps feel"*, *"brisk whip-pan"*, *"gentle 2-second settle"*).

## 2. Model-Specific Prompt Ordering (2026 Benchmarks)

Frontier video engines weight early tokens differently. Reorder the exact same six layers for the target model:

| Model | Optimal Token Order | Best Strength in Motion Design | Watch-Out |
|---|---|---|---|
| **Seedance 2.0** | **Action → Subject → Camera → Environment → Style** | Complex choreography, precise camera vocabulary (*low-angle hero tilt-up*, *dutch angle slow roll*) | Over-describing static scenery first dampens motion energy |
| **Kling 3.0 / 4.0** | **Environment → Subject → Action → Camera → Style** | Strong start+end keyframe interpolation, element/character reference locking, dramatic studio light | Needs explicit negative constraints to prevent edge/hand morphing |
| **Veo 3 / 3.1** | **Subject + Environment → Action → Camera → Style** | Photorealistic physics, natural glass/metal reflections, native ambient/foley audio | Can drift stylistically across cuts unless anchored by reference stills |
| **Runway Gen-4** | **Camera → Subject + Action → Lighting → Style** | Controlled studio product moves, clean reference-image & motion-brush adherence | Avoid competing camera verbs (e.g., dolly + pan + zoom in one clip) |
| **Sora 2** | **Narrative Intent + Subject → Action → Environment → Camera** | Multi-beat story intent and atmospheric transitions | Less rigid visual continuity than Kling/Seedance without keyframe stills |

## 3. Ready-to-Use Commercial Motion Prompt Templates

### A. Studio 3D Hardware Hero Spin (for 2D UI Overlay)
```text
Slow motorized dolly-in on a sleek matte-black smartphone floating at a 15-degree tilt in a dark obsidian studio. Chamfered titanium edges catch a crisp electric-blue rim light from the top-left; the screen is solid dark reflective glass with zero text and zero UI. The device rotates smoothly 25 degrees clockwise around its vertical axis and settles gently at a hero three-quarter angle. 85mm macro lens, f/2.0 shallow depth of field, soft overhead softbox reflection sweeping across the glass, deep #05070B negative space across the left third for typography, background completely still, luxury tech launch film aesthetic, no text, no watermarks.
```

### B. Abstract Brand Texture Loop (Background Plate)
```text
Continuous slow-motion flow of sculptural dark obsidian liquid glass ribbons rippling across a pitch-black void, subtle cobalt-blue subsurface rim glow along curved ridges. Locked-off 50mm lens, gentle hypnotic wave motion at steady speed, ultra-clean commercial 3D shader look, soft specular highlights, uncluttered dark edges for foreground typography, seamless ambient feel, no text, no logos.
```

### C. Match-Cut Whip-Pan Transition Plate
```text
Brisk horizontal whip-pan from left to right across a sunlit minimalist architectural concrete studio, motion blur streaking cleanly across the mid-frame, ending in a crisp lock-on to a frosted glass geometric prism catching warm golden-hour caustics. 35mm anamorphic lens, natural film grain, editorial design studio commercial, single continuous camera sweep, no text.
```

## 4. Start-Frame & End-Frame Keyframe Consistency

Every AI video call is **stateless**: five standalone text prompts produce five visual strangers. Impose sequence continuity externally:

1. **Lock a Master Style Bible first:** Generate 2–3 hero stills in Flux / Midjourney defining exact palette, lens, surface finish, and light direction.
2. **Generate Anchored Keyframe Stills per Shot:** Create `Shot1_Start`, `Shot1_End` (= `Shot2_Start`), etc., using image-to-image / style-reference / character-reference locks.
3. **Animate Between First-Frame + Last-Frame:** Feed both stills into Kling, Veo, Runway, or Seedance so the model solves only the *in-between physics* instead of inventing new props or lighting.
4. **Match-Cut Motion Vectors:** Keep the last 10–12 frames of Clip A and first 10–12 frames of Clip B moving along the **same screen-space vector** (e.g., both dollying forward), then bridge the seam with a 150 ms HF whoosh.
5. **Unify Grade in Post:** Apply a shared LUT or FFmpeg `eq`/`curves` pass so black levels and highlight tint match your 2D canvas.

## 5. The Hybrid Production Pipeline (AI Plate + Programmatic 2D)

Never ask a video diffusion model to render readable UI, exact prices, brand logos, or fine copy. Split responsibilities cleanly:

| Layer | Owner | Why |
|---|---|---|
| **Cinematic B-roll, liquid/glass/3D textures, studio hero rotations, atmospheric loops** | AI Video (Veo / Kling / Seedance / Runway) | Photorealistic lighting & organic physics in minutes instead of days in 3D software |
| **Typography, captions, real app screenshots, charts, vector logos, CTA lockups** | Programmatic 2D (Remotion / After Effects) | 100% razor-sharp vector edges, zero spelling hallucinations, exact brand hex codes |
| **Beat-locked edit & audio mix** | Cue Sheet + Remotion / FFmpeg | AI clips ignore 120 BPM grids; trim and speed-ramp plates to the cue sheet |

### Conform & Speed-Ramp AI Plates Before Import (FFmpeg)
Strip raw AI audio (`-an`), conform to exact project fps/resolution, and trim out slow start-up or late-clip morphing:
```bash
ffmpeg -hide_banner -y -ss 0.4 -t 2.2 -i ai_raw_clip.mp4 \
  -vf "fps=30,scale=3840:2160:flags=lanczos,format=yuv420p" \
  -an -c:v libx264 -crf 16 plates/shot01_4k30.mp4
```

## 6. Avoiding AI-Slop Artifacts

| Artifact | Root Cause | Concrete Fix |
|---|---|---|
| **Melting/warping text & logos** | Asking video model to render typography | Prompt *"blank glass surface, no text, no logos"*; composite real vector type in Remotion/AE |
| **Floating / drifting camera ("AI float")** | Missing camera anchor | State *"locked-off tripod"* or *"motorized slider dolly-in, background stays still"* |
| **Hyperactive morphing** | Cramming 2–3 actions into 5 s | Restrict to ONE continuous physical action per clip; split multi-beat stories into separate cuts |
| **Plastic over-saturated "AI neon" look** | Generic buzzwords (*"8K, masterpiece, hyperrealistic"*) | Replace buzzwords with physical specs: lens mm, light source, surface roughness, exact palette mood |
| **Flickering fine patterns** | Thin stripes, dense grids, tiny leaves | Favor broad sculptural forms, shallow DOF, and smooth studio gradients |

## 7. Camera Direction & Lens Vocabulary Reference

Use physical cinematography terms rather than vague adjectives. Every engine responds more reliably to concrete camera and lens language:

| Camera / Lens Term | Exact Visual Behavior | Best Motion Design Use |
|---|---|---|
| **Locked-off tripod** | Zero camera drift; subject moves cleanly in frame | Clean product UI plates, subtle texture loops |
| **Motorized slider dolly-in** | Smooth forward Z-axis glide with natural parallax | Hero hardware reveals, 3D logo approaches |
| **Tracking shot (lateral)** | Camera translates parallel to moving subject | Character/object showcase, continuous horizontal flow |
| **Low-angle hero tilt-up** | Camera starts low and tilts upward along subject | Monumental brand reveal, architectural/tech authority |
| **Whip-pan (left/right)** | Fast horizontal blur sweep into hard lock-on | High-energy match-cut bridges between scenes |
| **Rack focus (near → far)** | Depth plane shifts cleanly from foreground to hero | Guiding viewer attention before typography lands |
| **85 mm macro, f/2.0** | Compressed perspective, creamy background bokeh | Luxury studio product close-ups, glass & metal details |
| **35 mm anamorphic** | Wide cinematic frame, subtle horizontal lens flares | Editorial brand films, atmospheric B-roll |

## 8. Multi-Shot Keyframe Manifest & Compositing Spec

Track every generated plate in a lightweight manifest so multi-shot projects stay coherent across regenerations:

```json
{
  "project": "launch_film_v1",
  "styleLock": "obsidian #05070B cyclorama, cool cyan top-left rim light, 85mm macro, subtle 35mm grain",
  "shots": [
    {
      "id": "shot_01",
      "model": "kling-3.0",
      "startFrame": "keyframes/s01_start.png",
      "endFrame": "keyframes/s01_end.png",
      "trimWindowSec": [0.4, 2.6],
      "motionVectorExit": "dolly_in",
      "overlayLayer": "Scene01Headline + RealScreenshotA"
    },
    {
      "id": "shot_02",
      "model": "veo-3.1",
      "startFrame": "keyframes/s01_end.png",
      "endFrame": "keyframes/s02_end.png",
      "trimWindowSec": [0.3, 2.4],
      "motionVectorEntry": "dolly_in",
      "overlayLayer": "Scene02MetricCards"
    }
  ]
}
```

### Grounding 2D Overlays onto AI Plates
- **Match black floor:** Sample the darkest pixels of the AI plate (often `#07090F` rather than pure `#000000`) and set your 2D canvas background to match so seams vanish.
- **Unify film grain:** Apply a single subtle **1–2% luminance grain** pass over the *final composited* video (not only the AI plate) so razor-sharp vector text and AI footage feel shot through the same lens.
- **Negative prompt defaults (where supported):** `text, typography, letters, numbers, watermark, UI widgets, distorted hands, extra fingers, flickering edges, morphing geometry, oversaturated neon, camera jitter`.

## 9. Anti-Patterns (Never Do)

- **Shipping raw AI-generated text, UI, or brand logos:** Even 95% legible AI text instantly destroys commercial credibility.
- **Writing buzzword soup ("8K ultra realistic masterpiece trending on ArtStation"):** Dilutes token attention and triggers generic plastic lighting.
- **Chaining 5 text-to-video prompts without keyframe stills:** Guarantees jarring palette, lighting, and identity jumps between shots.
- **Leaving raw AI clip audio in the final master:** Strip AI audio (`-an`) unless isolating a verified foley stem, then master properly to −14 LUFS.
- **Letting AI clip length dictate edit pacing:** Never hold a 5-second AI clip uncut if the beat calls for a 1.8-second hit; harvest only the sharpest 1.5–2.5 s middle window.

## 9A. 2026 Model Routing, Blender Previs Control & Depth-Occluded Hybrid Compositing

Treat AI video generators as **specialized cinema-plate cameras**, never as end-to-end video editors. Never regenerate an entire timeline end-to-end just to fix a typo, logo, or timing beat.

### 2026 Model Selection Matrix
| Model | Best Commercial Role | Key Strength & Watch-Out |
|---|---|---|
| **Veo 3** | Hero live-action/cinematic plates with diegetic environmental sound | Strong physical lighting and native synchronized audio (still strip/re-master or stem-separate to hit -14 LUFS). |
| **Kling 2.5** | Complex human/object motion, start+end keyframe interpolation | High temporal coherence across start/end frame bridges; trim first/last 6 frames if motion eases awkwardly. |
| **Runway Gen-4 / Gen-4.5** | Commercial art-directed b-roll, consistent subject reference across shots | Strong visual-reference lock for brand worlds and controlled studio camera paths. |
| **Seedance** | Multi-shot previs-driven camera choreography | Pairs cleanly with Blender viewport previs plates for locked camera sweeps. |
| **Wan 2.2 (Open-Weights)** | Local/private reproducible motion plates, ComfyUI ControlNet / depth workflows | Zero cloud rate limits; ideal when exact depth-map or pose conditioning is required. |

### Production Hybrid Compositing Passes (Cinema Plate + Crisp 2D Motion)
1. **Blender Previs -> AI Plate:** Block exact camera speed and hero silhouette in Blender first, export a clay/depth reference video, and condition the AI pass so camera cuts match your 3D/2D edit grid to the frame.
2. **Alpha Matting & Subject Separation:** Run **SAM2** or **MatAnyone** on the trimmed AI plate to pull a clean foreground subject alpha matte.
3. **Depth-Occluded Kinetic Typography:** Generate a per-frame depth map (**Depth-Anything-V2**), then sandwich crisp Remotion/SVG vector headlines *between* the background plate and the foreground matte so typography physically passes behind moving talent or products.
4. **Black-Level & Grain Unification:** Match lifted shadows, color temperature, and subtle 35mm film grain (2 to 4% monochrome) across both the AI plate and the programmatic 2D overlay so they share one optical plane.

## 10. Pre-Ship AI & Hybrid QA Checklist

- [ ] Every AI plate trimmed to its cleanest motion window (zero first-frame stall or end-of-clip morphing).
- [ ] Zero AI-hallucinated text, distorted hands, extra edges, or warped brand marks visible at 100% zoom.
- [ ] All AI plates conformed to exact project fps (30/60), resolution, and matched black-level grade.
- [ ] Real vector typography, logos, and screenshots composited sharply on top: never baked into AI pixels.
- [ ] Cross-shot lighting direction, color temperature, and camera vectors cut smoothly without visual jumps.
- [ ] Model choice matches shot role (Veo 3, Kling 2.5, Runway Gen-4.5, Seedance with Blender previs, or local Wan 2.2) and zero end-to-end regeneration was used for text/logo fixes.
- [ ] Foreground/background separation (SAM2/MatAnyone matte + Depth-Anything-V2) and black-level/grain matching verified on all hybrid 2D-over-AI composites.
