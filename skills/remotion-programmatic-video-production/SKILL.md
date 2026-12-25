---
name: Remotion Programmatic Video Production
description: Build, animate, sync, and render 2D/3D motion graphics and narrated product videos in Remotion, with multi-engine routing (Manim, Motion Canvas, Apache-2.0 HyperFrames) and Whisper word-synced captions.
---

# Remotion Programmatic Video Production

Remotion turns React, SVG, Canvas, and React Three Fiber into a deterministic, frame-accurate video engine. Because every frame is a pure function of `useCurrentFrame()`, you get exact audio-visual sync, reusable brand components, instant multi-aspect variants, and reproducible 4K masters.

## 1. Production Project Structure

Separate compositions, timing math, brand tokens, real assets, and cue sheets so you can iterate on a single scene without breaking downstream sync:

```text
project/
├── public/
│   ├── assets/          # Real 2x product screenshots, vector SVGs, avatars, local .hdr
│   └── audio/           # 48 kHz 24-bit WAV stems (bed.wav, sfx/*.wav)
├── src/
│   ├── Root.tsx         # Registers <Composition> entries (16:9, 9:16, 1:1)
│   ├── cues.ts          # Typed cue sheet (BPM, beat grid, scene start/end frames)
│   ├── theme.ts         # Colors, font families, spacing, safe-zone constants
│   ├── components/      # DeviceMockup, KineticHeadline, SvgStrokeDraw, AmbientGlow
│   ├── scenes/          # Scene01Hook.tsx, Scene02Demo.tsx, Scene03CTA.tsx
│   └── MasterVideo.tsx  # <Sequence> timeline + <Audio> tracks driven by cues.ts
├── remotion.config.ts   # Concurrency, pixel format, OpenGL angle renderer
└── package.json
```

**Baseline `remotion.config.ts` (required for headless `@remotion/three` & 4K):**
```ts
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");       // Switch to "png" for crisp UI/alpha masters
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer("angle"); // Required for reliable headless WebGL
```


## 1A. The Anti-CSS-Slop Rule & Pipeline-Choice Architecture

Remotion is a **deterministic compositor and motion engine**, not a dark-mode HTML slide generator. Flagship launch films (Apple, Linear, GitHub Unwrapped) **never** consist of dark rounded `<div>` cards filled with buzzword labels or fake inline charts.

### Mandatory Pipeline-Choice Rule
Choose the visual plate source that matches the brief, then composite typography, overlaps, and frame-locked audio in Remotion:
1. **Product & Hardware Hero Shots → Blender 4.5 LTS (Cycles `bpy`) or `pmndrs/drei` + HDR `postprocessing`:** Path-traced PNG sequences or R3F with `Lightformer` strip softboxes, `ContactShadows`, `MeshTransmissionMaterial`, `HalfFloatType` `EffectComposer`, highlight-only `Bloom` (`threshold >= 1.0`), and `AgX` tone mapping. **Never** ship `remotion-dev/template-three` defaults (`meshPhongMaterial`, lone ambient+point light, `<ThreeCanvas linear>`, constant spin).
2. **2D Explainers & Brand Stories → Custom Illustrated Worlds (GitHub Unwrapped pattern):** Hand-drawn or bespoke SVG/PNG character & environment layers (optimized with SVGO), **pre-baked 2× gradient PNGs** (deterministic & fast), pre-rendered glow/highlight PNGs, and seeded `noise2D` speck textures: **never** generic dark UI boxes.
3. **App & UI Showcases → Real User Screenshots on 3D Planes:** Ingest the user's real supplied screenshots, brand mark, and portraits via `staticFile()` onto perspective-lit planes or clean focal crops.
4. **Organic / Cinematic Inserts → Generated Cinema Plates:** Use generated video plates only for organic/cinematic scenes, and audit every shot for hero edge-cropping and visual consistency before compositing.

### Continuous Scene Hand-Offs & Per-Action Audio
- **Overlap scenes, never flat-concat:** Use `<TransitionSeries>` with `springTiming({ config: { damping: 200 }, durationInFrames: 15 })` or negative `offset` on `<Series.Sequence>` so velocity carries across cuts.
- **Attach `<Audio>` to each action's `<Sequence>`:** Lead transition cuts by **3–6 frames** with named micro-whooshes (70–210 ms) from the **108-file verified real royalty-free audio library** (`audio/manifest.json`, stems under `audio/stems/`, 14 categories, picked with `python3 scripts/audio_picker.py --exclude-used`, guided by the 120-cue timing taxonomy) so audio stays locked when timing changes.
- **Strict Determinism:** Never use `requestAnimationFrame`, `Math.random()`, or CSS `transition`/`@keyframes` inside Remotion compositions: use `useCurrentFrame()`, seeded `noise2D`, and pure frame math.

## 2. Deterministic Motion Physics (`spring` & `interpolate`)

Every animation must be a **pure function of `frame`**. Never use `setInterval`, CSS `transition`, `requestAnimationFrame`, or `useFrame((_, delta))` accumulation: Remotion renders frames out of order across parallel Chromium workers.

### Canonical Spring Presets (30 fps & 60 fps Safe)
```ts
export const SPRINGS = {
  snappyUI:   { damping: 18, stiffness: 260, mass: 0.8 }, // Fast, crisp card & tab snaps
  heroReveal: { damping: 14, stiffness: 140, mass: 1.0 }, // Confident overshoot for hero lockups
  heavyLand:  { damping: 16, stiffness: 110, mass: 1.4 }, // Weighted 3D device / card arrival
  smoothOut:  { damping: 200, stiffness: 120, mass: 1.0 }, // Critically damped, zero bounce
} as const;
```

### Clean Entrance + Hold + Exit Pattern
```tsx
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SPRINGS } from "../theme";

export const AnimatedCard: React.FC<{ enterAt: number; exitAt: number; children: React.ReactNode }> = ({
  enterAt,
  exitAt,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame: frame - enterAt, fps, config: SPRINGS.snappyUI });
  const exit = interpolate(frame, [exitAt, exitAt + 10], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const translateY = interpolate(enter, [0, 1], [48, 0]);
  const scale = interpolate(enter, [0, 1], [0.94, 1]) * interpolate(exit, [0, 1], [0.97, 1]);

  return (
    <div style={{ opacity: Math.min(enter, exit), transform: `translateY(${translateY}px) scale(${scale})` }}>
      {children}
    </div>
  );
};
```

### Staggered Kinetic Typography & SVG Path Draw
- **Word-by-word masked reveal:** Wrap each word in `overflow: "hidden"` and animate `translateY(110% → 0%)` with a **2–3 frame stagger** (66–100 ms at 30 fps) using `SPRINGS.snappyUI`.
- **Deterministic SVG stroke draw:** Measure total path length once (e.g., `len = 640`), set `strokeDasharray={len}`, and drive `strokeDashoffset={interpolate(progress, [0, 1], [len, 0])}`.
- **Always clamp `interpolate`** with `extrapolateLeft: "clamp", extrapolateRight: "clamp"` unless overshoot is intentional.

## 3. Cue-Sheet Driven Frame-Locked Audio & Visuals

Drive both `<Sequence>` cut points and `<Audio>` triggers from one shared `cues.ts` so picture and sound can never drift:

```tsx
import { Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { SFX_CUES } from "./cues";

export const secToFrame = (sec: number, fps: number) => Math.round(sec * fps);

export const AudioTrack: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <>
      <Audio src={staticFile("audio/bed.wav")} volume={0.85} />
      {SFX_CUES.map((cue) => (
        <Sequence key={cue.id} from={secToFrame(cue.t, fps)} durationInFrames={secToFrame(2, fps)}>
          <Audio src={staticFile(cue.asset)} volume={cue.volume} />
        </Sequence>
      ))}
    </>
  );
};
```

### Font Loading (Zero Fallback Flash on Frame 0)
Load fonts via `@remotion/google-fonts` or block frame 0 with `delayRender()` until `document.fonts.ready` resolves:
```ts
import { continueRender, delayRender } from "remotion";

const handle = delayRender("Loading brand fonts");
document.fonts.ready.then(() => continueRender(handle));
```

## 4. 3D Scenes with React Three Fiber (`@remotion/three`)

Wrap 3D scenes in `<ThreeCanvas>` (or `<ThreeWebGPUCanvas>` for WebGPU/TSL node materials) from `@remotion/three`. Compute every transform directly from `t = frame / fps`: **never** accumulate `delta` inside `useFrame`:

```tsx
import { ThreeCanvas } from "@remotion/three";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export const HeroDevice3D: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const rotY = interpolate(t, [0, 3], [-0.45, 0.25], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <ThreeCanvas width={width} height={height} camera={{ fov: 35, position: [0, 0, 6] }}>
      <ambientLight intensity={0.6} />
      <directionalLight position={[4, 6, 5]} intensity={1.8} />
      <mesh rotation={[0.1, rotY, 0]}>
        <boxGeometry args={[1.6, 3.2, 0.14]} />
        <meshStandardMaterial color="#0b0f19" metalness={0.85} roughness={0.2} />
      </mesh>
    </ThreeCanvas>
  );
};
```
- **glTF skeletal/morph animations:** Seek explicitly with `mixer.setTime(t)` per frame; never call `mixer.update(delta)`.
- **Deterministic randomness:** Replace `Math.random()` with Remotion's `random("particle-seed")` so parallel render workers produce identical frames.
- **Offline HDRIs:** Load local `.hdr` files via `staticFile()`: never remote CDN URLs that can hang headless renders.

## 5. Real Asset Ingestion & Multi-Aspect Scaling

- Always render product screenshots, avatars, and brand marks via Remotion's `<Img src={staticFile("...")} />` (never raw `<img>`, which can paint late and output blank frames).
- Supply UI screenshots at **2× display resolution** and integrate them with realistic device bezels, corner radii, subtle specular glass sheen, and soft ambient drop shadows.
- Author your base composition at **1920×1080** (16:9) or **1080×1920** (9:16) and render 4K masters using **`--scale=2`** so layout, font sizes, and shadows scale pixel-for-pixel without separate CSS breakpoints.

## 6. Two-Tier Render Pipeline (1080p Preview → 4K Master + FFmpeg Mux)

Never burn compute rendering 4K while iterating on timing or typography.

### Fast 1080p Preview (for contact-sheet & timing QA)
```bash
npx remotion render src/index.ts MainComp out/preview_1080p.mp4 \
  --codec=h264 --crf=22 --concurrency=4 --gl=angle
```

### 4K Master Render (`--scale=2` on 1080p base)
```bash
npx remotion render src/index.ts MainComp out/master_4k_raw.mp4 \
  --scale=2 --codec=h264 --crf=16 --pixel-format=yuv420p \
  --image-format=png --concurrency=4 --gl=angle
```
For long 4K renders on remote machines, run under `nohup ... > render.log 2>&1 &` so disconnects never kill a render at 90%.

### Post-Mux Mastered −14 LUFS Audio (Zero Video Re-Encode)
```bash
ffmpeg -hide_banner -y \
  -i out/master_4k_raw.mp4 -i out/master_48k.wav \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 320k -ar 48000 \
  -movflags +faststart out/final_4k.mp4
```
- `-c:v copy` keeps pristine 4K video with zero generational loss.
- `-movflags +faststart` places the MP4 moov atom at the start for instant web/mobile playback.

## 7. Anti-Patterns (Never Do)

- **Dark CSS-Card Slop:** Building flagship launches out of dark rounded `<div>` boxes, buzzword pills, or fake SVG charts instead of real 3D, custom illustration, real screenshots, or cinema plates.
- **Shipping `template-three` Defaults or `<ThreeCanvas linear>`:** Disables tone mapping and produces flat, unlit plastic 3D.
- **Non-Deterministic Animation (`requestAnimationFrame` / `Math.random()`):** Causes frame flicker across parallel headless renders.

- **Using raw `<img>` or CSS `transition` / `@keyframes`:** Causes missing frames, race conditions, and timing drift across parallel render workers.
- **Accumulating `delta` in R3F `useFrame`:** Produces stutter and frame mismatches between parallel chunks. Always derive state from `t = frame / fps`.
- **Unclamped `interpolate()`:** Sends opacity negative or elements flying off-canvas outside their active window.
- **Hardcoding magic frame numbers across 10 files:** One beat tweak breaks audio sync everywhere. Centralize all timestamps in `cues.ts`.
- **Rendering 4K before inspecting a 1080p contact sheet:** Wastes 4–6× render time on avoidable typos or safe-zone clips.
- **Shipping Remotion's raw unmastered audio:** Always master to −14 LUFS / ≤ −1 dBTP and post-mux.

## 7A. Multi-Engine Routing, Voiceover-Synced Captions & Commercial Licensing (2026 Standard)

Do not force every programmatic video through one engine or omit voiceover-driven pacing when a brief calls for narration.

### Engine Routing Matrix
| Brief Type | Best Engine | Why & License Note |
|---|---|---|
| Product launches, UI showcases, social ads, caption-heavy edits | **Remotion 4.x** (`@remotion/captions`, `@remotion/three`, `@remotion/media`) | Best React/TypeScript ecosystem and WebGPU Whisper captions. Note: Remotion uses a source-available Company License (free for individuals and small teams <= 3 people; verify commercial license for larger companies). |
| Commercial showreels needing 100% Apache-2.0 / MIT license | **HyperFrames / Headless HTML + GSAP `render(t)`** | Zero commercial company-license fee; use one paused GSAP master timeline plus a pure deterministic `render(t)` function for Canvas/SVG layers so frame seeking is 100% deterministic. |
| Mathematical proofs, equations, LaTeX, physics derivations | **Manim Community (`manim`)** | Native LaTeX morphing (`TransformMatchingTex`), 3Blue1Brown visual grammar, MIT licensed. |
| Technical architecture diagrams, code walkthroughs, CS explainers | **Motion Canvas** | Generator-based TypeScript coroutine sequencing (`yield* all(...)`) with built-in syntax-highlighted code diffing, MIT licensed. |

### Voiceover + Word-Level Timestamp Caption Pipeline
For narrated explainers, demos, and talking-head cuts, let speech drive the shot timeline instead of guessing arbitrary frame counts:
1. **Generate or ingest voiceover:** Local TTS (`kokoro-82m` or `kokoro-onnx` for natural English; `edge-tts` pinned to `7.2.8` with explicit word boundaries for multilingual) or ElevenLabs / human VO.
2. **Extract word-level timestamps:** Run `@remotion/whisper-webgpu` or `@remotion/install-whisper-cpp` and normalize with `toCaptions()` from `@remotion/captions`, or parse forced-alignment JSON from your TTS script.
3. **Speech-driven pacing rules:** Separate sentences inside one paragraph by **10 frames** (0.33 s at 30 fps) and paragraph/shot boundaries by **30 frames** (1.0 s), so visual cuts land cleanly inside natural breath pauses and every shot holds 1.0 to 1.5 s after its final graphic settles.
4. **Media inspection:** Use `@remotion/media` (Mediabunny) to probe exact clip durations, fps, and metadata in code rather than hardcoding magic frame lengths.
5. **Parallel multi-agent shot builds (long-form 2 to 8 min):** Freeze a shared `src/config.ts` + `src/cues.ts` + design tokens file first, then dispatch isolated per-shot TSX components (`Shot01.tsx` ... `ShotNN.tsx`) in parallel and verify via automated frame metrics before final mux.

## 8. Pre-Ship Remotion QA Checklist

- [ ] Zero raw `<img>`, CSS `transition`, `Math.random()`, or `delta`-based `useFrame` loops in `src/`.
- [ ] All fonts and images loaded via `staticFile()` / `@remotion/google-fonts` and verified on frame 0.
- [ ] 1080p preview audited via contact sheet before running the 4K `--scale=2` master.
- [ ] Output verified as `yuv420p` with `+faststart` (plays cleanly on iOS, X, Chrome, QuickTime).
- [ ] Mastered 48 kHz AAC audio post-muxed with exact video/audio duration match (±0.05 s).
- [ ] Zero dark CSS buzzword-card slides; visual plates match the Pipeline-Choice Rule (Blender/`drei` HDR 3D, custom illustration, real screenshots, or audited cinema plates).
- [ ] Scenes overlap via `TransitionSeries` or negative `Series.Sequence` offsets, with per-action SFX attached inside each action `<Sequence>`.
- [ ] Engine choice matches brief (Remotion vs. Manim for math/LaTeX, Motion Canvas for code diagrams, or Apache-2.0 HTML+GSAP render(t) when avoiding Remotion Company License).
- [ ] For narrated films, voiceover word-level timestamps (@remotion/captions / Whisper / TTS alignment) drive shot durations and breath pauses (10f intra-paragraph, 30f scene cut).
