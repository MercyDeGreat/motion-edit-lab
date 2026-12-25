---
name: Motion 2D Animation Fundamentals
description: Use when animating 2D shapes, UI elements, icons, illustrations, or vector graphics in Remotion, CSS, Framer Motion, Lottie, or After Effects to achieve studio-grade timing, easing, weight, and physicality.
---

# Motion 2D Animation Fundamentals

Great 2D motion feels inevitable, physical, and rhythmic, never robotic or floaty. This skill adapts the 12 classic animation principles for modern digital motion design, giving you exact curves, spring physics, frame budgets, and code patterns you can apply immediately.

## 1. Frame Rate & Timing Foundations

Lock your frame rate before keyframing; never mix 24/30/60fps timing without converting frames.

| Target Medium | FPS | 1 Frame | Standard Beat (120 BPM) | Micro-interaction | Hero Transition |
| --- | --- | --- | --- | --- | --- |
| Social / Launch Video (Remotion, AE) | 30 fps | 33.3 ms | 15 frames (500 ms) | 4–6 f (130–200 ms) | 12–18 f (400–600 ms) |
| High-craft UI / Product Demo | 60 fps | 16.7 ms | 30 frames (500 ms) | 6–12 f (100–200 ms) | 18–30 f (300–500 ms) |
| Stylized / Editorial / Stop-motion | 24 fps (or 12s) | 41.7 ms | 12 frames (500 ms) | 3–5 f (125–210 ms) | 10–14 f (415–580 ms) |

**Empirical pacing rule:** Across top-performing viral and brand motion pieces, median Average Shot Length (ASL) sits at **1.5–1.8 seconds** (~45–54 frames at 30fps). Within each shot, give the hero element a clear **3-part beat**: Anticipate (15%) → Action/Peak Velocity (25%) → Settle/Hold (60%).

## 2. Speed Graph vs. Value Graph (Easing Mastery)

Never leave keyframes on default linear or symmetric `ease-in-out` (`cubic-bezier(0.42, 0, 0.58, 1)`). Default easing looks amateur because velocity peaks lazily in the middle.

- **Speed Graph (After Effects / timing craft):** Pull incoming handles to **75%–85% influence** and outgoing handles to **15%–30%** for snappy arrivals (`ease-out-expo`). Velocity should spike sharply near the start, then glide smoothly to a dead stop.
- **Value Graph (Overshoot & Arcs):** Separate X and Y dimensions so horizontal travel eases smoothly while vertical travel follows a parabolic arc with gravity, or pull a single handle slightly above the target value for controlled 4%–8% overshoot.

### Production Cubic-Bezier Presets

| Preset Name | CSS / Remotion `cubic-bezier` | AE Speed Influence (Out / In) | Feel & Best Use Case |
| --- | --- | --- | --- |
| **Snappy Expo Out** (Linear-style) | `cubic-bezier(0.16, 1, 0.3, 1)` | 16% / 70% | Hero UI entrances, crisp cards, precision tech brands |
| **Emphasized Decel** (Material 3) | `cubic-bezier(0.05, 0.7, 0.1, 1.0)` | 5% / 90% | Expressive consumer apps, large surface reveals |
| **Emphasized Accel** (Exit) | `cubic-bezier(0.3, 0.0, 0.8, 0.15)` | 30% / 20% | Elements leaving frame (exits should be 20–30% faster than enters) |
| **Whip / Editorial S-Curve** | `cubic-bezier(0.83, 0, 0.17, 1)` | 83% / 83% | Full-screen wipes, camera slides, deliberate A-to-B moves |
| **Subtle Overshoot** | `cubic-bezier(0.34, 1.35, 0.64, 1)` | Value graph peak +6% | Playful badges, icon pops, notification pills |
| **Confident Trust** (Stripe-style) | `cubic-bezier(0.22, 1, 0.36, 1)` | 22% / 64% | Financial/enterprise reveals (350–500 ms, zero bounce) |

### Production Spring Presets (Remotion `spring()` / Framer Motion)

Use springs when motion should feel physically weighted or respond to momentum. Never use high-bounce springs for enterprise or fintech surfaces.

| Preset | `mass` | `stiffness` | `damping` | Overshoot | Use Case |
| --- | --- | --- | --- | --- | --- |
| **Crisp UI (Zero Bounce)** | `1` | `260` | `32` | 0% (critically damped) | Linear/Vercel-style panels, modals, text slides |
| **Tactile Pop** | `0.8` | `320` | `20` | ~4–6% | Buttons, pills, badges, checkmarks, icon reveals |
| **Playful Mascot** (Duolingo-style) | `1` | `280` | `14` | ~12–15% | Character hops, joyful rewards, sticker bounces |
| **Heavy Physical Object** | `1.6` | `180` | `24` | ~2–3% | Large 3D/2D product cards, heavy doors, hero slabs |
| **Whip Settle** | `0.6` | `420` | `28` | ~1–2% | Fast kinetic text hits, rapid feature swaps |


### Impulse Springs with Initial Velocity (Motion Canvas Pattern)
Standard zero-velocity springs feel polite; adding an **initial velocity (`v0`)** gives 2D objects a physical "hit", "throw", or "plop" impulse that reads immediately as weight:

| Preset (Motion Canvas) | Mass | Stiffness | Damping | Initial Velocity (`v0`) | Best For |
| --- | ---: | ---: | ---: | ---: | --- |
| **BeatSpring** | `0.13` | `5.7` | `1.2` | `10.0` | Beat-locked visual punch / mascot bounce |
| **JumpSpring** | `0.18` | `6.0` | `1.3` | `8.0` | Character hop, playful icon leap |
| **StrikeSpring** | `0.16` | `7.5` | `1.5` | `4.8` | Tactile stamp, kinetic word hit |
| **PlopSpring** | `0.20` | `5.2` | `1.4` | `2.5` | Organic bubble/badge pop-in |
| **BounceSpring** | `0.25` | `4.5` | `0.9` | `0.0` | Playful elastic settle |
| **SmoothSpring** | `0.30` | `4.0` | `2.2` | `0.0` | Clean editorial slide with zero overshoot |

*Tip:* Pair with Manim's `smootherstep(t) = 6t⁵ − 15t⁴ + 10t³` for slow, zero-acceleration editorial drifts.

## 3. The 12 Principles Adapted for Digital 2D Motion

1. **Squash & Stretch (Volume Preservation):** Keep area constant: `scaleX * scaleY ≈ 1.0`. For UI/icons, stay subtle (**5%–12%**: e.g., `scaleX: 0.92, scaleY: 1.08` on launch, `scaleX: 1.08, scaleY: 0.92` on landing for 2–3 frames, then settle to `1.0`). For mascots, push to 20%–30%.
2. **Anticipation:** Before a big move right, pull left **5%–12% of travel distance** (or scale down to `0.92`) over **2–4 frames** (65–130 ms). It telegraphs direction and sells weight.
3. **Staging:** One primary focal point moves at a time. Dim, blur, or freeze supporting elements so the viewer's eye never splits between two simultaneous entrances.
4. **Follow-Through & Overlapping Action:** Nothing stops all at once. When a card lands at frame `t`, its inner icon settles at `t + 2f`, title at `t + 3f`, and subtitle/badge at `t + 5f`.
5. **Slow In & Slow Out:** Spend 70% of frames near the start/end poses and only 30% crossing the middle. High contrast between peak speed and rest speed creates polish.
6. **Arcs:** Organic objects (cursors, icons, mascots, tossed cards) move on curved Bézier paths, never sterile diagonal straight lines. Add a slight rotation (`±3° to ±8°`) aligned to path tangent.
7. **Secondary Action:** Add micro-reactions that reinforce the primary action: a subtle radial ring pulse (200 ms, opacity `0.4 → 0`), a 2 px button depression on click, or a soft shadow tightening as an object lands.
8. **Timing & Weight:** Lighter = faster (150–250 ms, higher stiffness). Heavier = slower acceleration, firmer stop (350–550 ms, higher mass).
9. **Exaggeration:** Push keyframes 15% past "realistic" so the motion reads clearly on a 6-inch phone screen at arm's length.
10. **Solid Drawing / Optical Polish:** Keep stroke weights consistent across scale changes (`vector-effect="non-scaling-stroke"`), snap resting positions to whole pixels, and match border radii to concentric parent containers (`innerRadius = outerRadius - padding`).
11. **Appeal:** Favor asymmetric silhouettes, clean negative space, and crisp contrast over busy gradients or cluttered particle bursts.
12. **Straight Ahead vs. Pose-to-Pose:** Block key storytelling poses first (Pose-to-Pose) for UI, logos, and transitions; use procedural/Straight-Ahead only for organic trails, particles, or liquid wobbles.

## 4. Stagger Math & Cascading Lists

Items appearing simultaneously look broken. Stagger them with tight, capped offsets:

- **Per-item stagger:** **20–50 ms** (1–2 frames at 30fps; 2–3 frames at 60fps).
- **Total cascade cap:** Never let the full group stagger exceed **350–450 ms** total. For lists > 8 items, compress the per-item offset (`Math.min(40, 320 / count)`) or use a logarithmic delay curve so the tail doesn't drag.
- **Spatial order:** Cascade along the reading/motion axis (top-to-bottom, left-to-right, or radial from the trigger point).
- **Exit reversal:** When dismissing a staggered stack, reverse the order (last-in, first-out) at 50% of the entrance stagger (10–20 ms/item).

## 5. Shape Morphing, Trim Paths & Vector Craft

- **Matching Vertex Count:** Morph smoothly between SVG paths by matching anchor point counts and winding direction (clockwise vs. counter-clockwise). Use Flubber/GSAP MorphSVG or interpolate normalized cubic Bézier arrays.
- **Logo-Safe Morph Rule:** Never let a brand mark pass through an unrecognizable mushy blob for more than **150 ms (4–5 frames)**. Anchor one recognizable geometric primitive (circle, chevron, crossbar) throughout the morph.
- **Trim-Path Line Drawing:** Animate `stroke-dashoffset` from `pathLength` to `0` with `cubic-bezier(0.65, 0, 0.35, 1)` over 350–600 ms. Pair the leading tip with a tiny 4–6 px dot or arrowhead for extra precision.
- **Smear Frames & Fake Motion Blur (2D Vector):** On ultra-fast 3–5 frame whips where raster motion blur looks muddy, stretch the vector shape 130%–180% along its travel axis for 1–2 mid-flight frames, then snap back to 100% on impact.


## 5A. 2D Narrative & Hand-Drawn Ink / Illustration Storytelling Craft

Great 2D motion design (GitHub Unwrapped, Duskbot, Vox/Kurzgesagt explainers) tells a **visual story inside a cohesive illustrated world**, never a stack of floating dark UI cards.

### 1. The 3-Act Visual Storytelling Arc (12–45 s)
- **Act I: Cold Open & World Hook (0–25%):** Establish one recognizable character, ink-drawn protagonist, or visual metaphor on a tactile canvas (textured off-white paper, monochrome ink wash, or custom illustrated sky). Open with sparse, physical Foley (pencil stroke, paper turn, soft pop) before the main rhythm enters.
- **Act II: Escalation & Transformation (25–75%):** Carry the character or hero prop continuously through 2–3 evolving environments using overlapping scene hand-offs, stroke draw-ons, and scale-through camera moves. Maintain **character & world continuity** (consistent line weight, palette, lighting direction, and paper/grain texture across every scene).
- **Act III: Resolution & Withheld Ident (75–100%):** Resolve chaotic threads or narrative tension into one iconic composition, then reveal the brand mark / portrait cleanly with a **1.5–2.5 s settled hold** while music resolves underneath.

### 2. Hand-Drawn Ink & Illustrated World Texture Stack
- **Variable-weight SVG ink strokes:** Animate linework using `stroke-dasharray` / `stroke-dashoffset` draw-on synchronized with real pencil/nib Foley (`foley_pencil_stroke`, `foley_ink_nib`).
- **Tactile paper & grain layer:** Composite a subtle textured paper backdrop (off-white `#F4F1EA` or warm charcoal) with **pre-baked 2× gradient PNGs**, pre-rendered glow overlays, and **seeded `noise2D` speck textures** (GitHub Unwrapped pattern), never raw flat digital fills.
- **Subtle boil / hand-crafted life:** For hand-drawn ink sequences, optionally cycle 2–3 subtly displaced SVG filter seeds at **8–12 fps** ("on twos/threes") while camera moves stay smooth at 30/60 fps.

### 3. GSAP Morph, DrawSVG, Flip & SplitText Principles (Deterministic Frame Sampling)
When building complex 2D vector choreography, apply GSAP's core structural patterns, and in Remotion, **sample easing/morph progress deterministically as a function of `frame`** rather than running wall-clock timers:
- **`MorphSVG` (`shapeIndex` point mapping):** Match anchor-point winding and `shapeIndex` when morphing one silhouette into another so paths glide cleanly without inside-out twisting.
- **`DrawSVG`:** Animate stroke start/end percentages independently (e.g., `0%→100%` lead with `0%→80%` chase) for lively ink accents and underline sweeps.
- **`Flip` (First-Last-Invert-Play):** Measure start and end bounding boxes of a shared element across two layouts and interpolate `translate` + `scale` so one element seamlessly becomes the next scene's hero.
- **`SplitText` + `MotionPath`:** Split copy into masked lines/words/chars for baseline-clipped reveals, and move illustrated props along cubic Bézier `MotionPath` arcs with auto-rotation rather than rigid straight lines.

## 6. Tool-Specific Implementation Notes

- **Remotion / React:** Always drive motion from `useCurrentFrame()`, never CSS `@keyframes` or `transition`, which break deterministic headless rendering.
- **After Effects:** Separate Position dimensions (`Right-click → Separate Dimensions`) before editing Value Graphs; enable Motion Blur (`180° shutter angle`, `16+ samples`) only on fast travel layers, never on static text.
- **CSS / Web / Framer Motion:** Animate GPU-composited properties only (`transform`, `opacity`, `clip-path`). Never animate `width`, `height`, `top`, or `left`.
- **Lottie:** Avoid unsupported expressions and heavy Gaussian blurs; bake complex curves to keyframes at 30fps and keep vector path nodes minimal.

## 7. Reusable Remotion Implementation Pattern

```tsx
import { interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";

export const SPRING_CRISP = { mass: 1, stiffness: 260, damping: 32 };
export const SPRING_POP = { mass: 0.8, stiffness: 320, damping: 20 };

export function useSnappyEntrance(delayFrames = 0, durationFrames = 16) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - delayFrames);

  // Crisp expo-out slide + opacity
  const progress = interpolate(local, [0, durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  // Subtle squash-and-stretch on impact (volume-preserving)
  const impact = spring({ frame: local, fps, config: SPRING_POP });
  const scaleY = interpolate(impact, [0, 0.6, 1], [0.92, 1.04, 1]);
  const scaleX = 1 / scaleY; // preserve area

  return {
    opacity: interpolate(local, [0, Math.min(6, durationFrames)], [0, 1], {
      extrapolateRight: "clamp",
    }),
    translateY: interpolate(progress, [0, 1], [28, 0]),
    scaleX,
    scaleY,
  };
}

// Stagger helper with capped total cascade duration
export function getStaggerFrame(index: number, total: number, fps = 30, maxCascadeMs = 360) {
  const stepMs = Math.min(45, maxCascadeMs / Math.max(1, total - 1));
  return Math.round((index * stepMs * fps) / 1000);
}
```

## 8. Step-by-Step 2D Execution Workflow

1. **Block Key Poses (No Easing Yet):** Place start, anticipation, peak, and resting poses on exact beat markers at linear timing. Verify silhouette and readability first.
2. **Assign Weight & Curve Family:** Pick one primary curve family for the whole piece (e.g., Snappy Expo Out for tech, Emphasized Decel for consumer, Confident Trust for finance).
3. **Sculpt Speed/Value Graphs:** Apply asymmetric easing (fast out, long settle) and separate X/Y for arcs.
4. **Layer Follow-Through & Stagger:** Offset child elements by 2–4 frames (60–130 ms) and list items by 20–45 ms capped at 360 ms.
5. **Add Subtle Squash/Stretch & Secondary Hits:** Add 5%–10% volume-preserving squash on impacts plus 1 quiet secondary accent (shadow shift or micro-ring).
6. **Scrub Frame-by-Frame:** Inspect frames 1–5 of every entrance and the final 3 frames of every settle to catch pops, sub-pixel jitter, or dead holds.


## 9. Frame-by-Frame Keyframe Blueprints (30 fps / 60 fps)

Use these concrete keyframe tables to dial in physicality without trial-and-error:

### A. Tactile Card Entrance (16 f @ 30fps / 32 f @ 60fps)
| Phase | Frame @ 30fps | Frame @ 60fps | `translateY` | `scaleX / scaleY` | `opacity` |
| --- | --- | --- | --- | --- | --- |
| Start (off-rest) | `f0` | `f0` | `+32 px` | `0.95 / 1.05` | `0.0` |
| Rapid Rise | `f4` | `f8` | `+6 px` | `0.98 / 1.02` | `0.85` |
| Subtle Overshoot | `f8` | `f16` | `-2 px` | `1.02 / 0.98` | `1.0` |
| Crisp Settle | `f16` | `f32` | `0 px` | `1.00 / 1.00` | `1.0` |

### B. Playful Icon Pop with Anticipation (14 f @ 30fps / 28 f @ 60fps)
| Phase | Frame @ 30fps | Frame @ 60fps | `scaleX` | `scaleY` | Note |
| --- | --- | --- | --- | --- | --- |
| Rest | `f0` | `f0` | `1.00` | `1.00` | Neutral |
| Anticipate Squash | `f3` | `f6` | `1.10` | `0.90` | Compress before launch |
| Peak Stretch | `f6` | `f12` | `0.90` | `1.12` | Fast upward impulse |
| Landing Rebound | `f10` | `f20` | `1.04` | `0.96` | Absorb energy |
| Final Rest | `f14` | `f28` | `1.00` | `1.00` | Crisp pixel lock |

## 10. SVG Trim-Path & CSS/Framer Motion Equivalents

```tsx
// SVG Trim-Path Reveal (Remotion / React)
export const TrimPathStroke: React.FC<{ d: string; length: number; start?: number; dur?: number }> = ({
  d, length, start = 0, dur = 15,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.65, 0, 0.35, 1),
  });
  return (
    <path
      d={d}
      fill="none"
      stroke="currentColor"
      strokeWidth={3}
      strokeLinecap="round"
      vectorEffect="non-scaling-stroke"
      strokeDasharray={length}
      strokeDashoffset={length * (1 - p)}
    />
  );
};
```

**CSS / Framer Motion quick mapping:**
- CSS snappy enter: `transition: transform 300ms cubic-bezier(0.16, 1, 0.3, 1), opacity 180ms ease-out;`
- CSS fast exit: `transition: transform 180ms cubic-bezier(0.3, 0, 0.8, 0.15), opacity 140ms ease-in;`
- Framer Motion crisp spring: `transition={{ type: "spring", mass: 1, stiffness: 260, damping: 32 }}`
## Anti-patterns (Never Do)

- **Dark UI-Card Slideshows in Place of 2D Storytelling:** Replacing illustrated characters, ink linework, and 3-act visual continuity with generic dark rounded boxes and buzzword text.

- **Linear Motion on UI/Objects:** Linear easing is reserved strictly for continuous progress bars, constant camera pans, and infinite marquees, never for entrances or stops.
- **Bouncy Springs Everywhere:** Putting `damping: 10` on enterprise cards or text makes the product feel like a toy. Match damping to brand authority.
- **Simultaneous Flat Entrances:** Fading in 6 cards on the exact same frame with identical curves looks amateur and kills visual hierarchy.
- **Slow Exits:** Making an element exit as slowly as it entered wastes screen time. Cut exit duration by 25%–35% and use an accelerating curve.
- **Non-Volume-Preserving Stretch:** Scaling Y to `1.2` while leaving X at `1.0` makes shapes look inflated rather than elastic.
- **Endless Floaty Settles:** A spring that oscillates visibly for > 600 ms after landing makes the viewer wait before reading.

## Pre-Ship QA Checklist

- [ ] Every entrance uses an intentional easing curve or spring preset, with zero accidental `linear` or default `ease`.
- [ ] Exits are 20%–35% faster than entrances and accelerate out.
- [ ] Child elements overlap by 2–4 frames (follow-through); list cascades stay under 400 ms total.
- [ ] Any squash & stretch preserves approximate volume (`scaleX * scaleY ≈ 1`) and stays ≤ 12% for UI.
- [ ] Only one primary focal point commands attention per beat.
- [ ] Resting elements snap cleanly to crisp pixels with zero micro-oscillation tail.
- [ ] Narrative 2D pieces follow a 3-act visual arc with consistent character/world continuity, tactile texture (paper/grain/pre-baked gradients), and zero generic dark CSS-card slop.
- [ ] High-energy 2D hits use impulse springs (`v0 > 0`) or matched `MorphSVG`/`DrawSVG`/`Flip` choreography sampled deterministically by frame.
