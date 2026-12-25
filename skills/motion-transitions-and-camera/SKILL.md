---
name: Motion Transitions and Camera
description: Use when choreographing scene-to-scene transitions, virtual 2D/3D camera rigs, match cuts, whip pans, speed ramps, parallax depth planes, or UI-to-world continuity in motion videos.
---

# Motion Transitions and Camera

Amateur motion videos glue unrelated scenes together with stock wipe packs and random zooms. Studio-grade motion treats the screen as **one continuous physical camera**: every cut is motivated by direction, velocity, geometry, or a user action.

## 1. The Transition Budget Rule (Hard Cut vs. Morph)

Transitions are punctuation, not wallpaper. Over-transitioning creates visual fatigue and hides weak pacing.

| Transition Type | Recommended Share of Cuts | Duration Budget | When to Use | When to Avoid |
| --- | --- | --- | --- | --- |
| **Motivated Hard Cut** (0 ms) | **55%–70%** | 0 frames | Beat-locked rhythm, contrast flips (dark ↔ light), punchy claims, receipts montages | Mid-interaction inside the same UI flow |
| **Shared-Element / Match Cut** | **15%–25%** | 250–450 ms (8–14 f @ 30fps) | Carrying one icon, card, or geometric shape across two contexts | When no visual anchor naturally shares geometry |
| **Camera Move (Whip / Scale-Through / Dolly)** | **10%–15%** | 200–400 ms (6–12 f @ 30fps) | Diving deeper into a feature, moving laterally across a world, chapter shifts | Back-to-back on every shot (causes motion sickness) |
| **Click-Morph-Into-Content** | **5%–10%** | 220–380 ms (7–11 f @ 30fps) | Tapped button/tab/message expands directly into the next full-screen shot | Passive brand manifestos with no interactive UI |

**Empirical Benchmark:** High-retention motion pieces average **1.5–1.8 s ASL** with **70%–80% of cuts** landing within ±1 frame of an audio transient (kick, snare, or micro-whoosh onset). Reserve full-screen morphs for **story turns**, not every sentence.

## 2. Core Seamless Transition Patterns

### A. Match Cut / Carried Object (Shared-Element Morph)
One recognizable object (a button, avatar, card, circle, or word) never leaves the frame while the world around it transforms.
- **Execution:** Lock the object's screen-space anchor `(x, y)` or smoothly interpolate its bounding box `(x, y, w, h, borderRadius)` using `cubic-bezier(0.22, 1, 0.36, 1)` over **300–420 ms**.
- **Continuity trick:** Keep the carried element at `z-index: 10` while the old background exits (`opacity 1 → 0`, `scale 1 → 0.96`) in the first 120 ms and the new background enters (`opacity 0 → 1`, `scale 1.04 → 1`) in the final 180 ms.

### B. Scale-Through / Zoom-Through Portal
The camera dives directly *into* a card, dark letterform counter (`O`, `A`), app icon, or viewport window so that opening fills 100% of the frame and becomes the next scene.
- **Curve:** Exponential acceleration into the portal (`cubic-bezier(0.7, 0, 0.84, 0)`), cut at **peak velocity** (when the portal fills ≥ 85% of the frame), then exponential deceleration out of the cut (`cubic-bezier(0.16, 1, 0.3, 1)`).
- **Scale math:** Exponential scaling feels linear to the eye, so interpolate `Math.pow(2, progress * 3)` (1× → 8×) instead of linear `1 → 8`, which appears to slow down as it gets closer.

### C. Whip Pan / Directional Fly-Through
A rapid horizontal or vertical camera throw (`180–260 ms`, 6–8 frames at 30fps) that hides a scene swap inside directional motion blur.
- **Velocity Hand-off:** Outgoing scene accelerates to max velocity on frames 1–3; cut happens on frame 4 at peak blur (`directional blur 40–90 px` along travel axis); incoming scene decelerates from max velocity to rest on frames 4–8.
- **Rule of Continuous Direction:** Never reverse travel direction across a whip cut (exiting left means the incoming scene enters from the right, maintaining left-ward camera momentum).

### D. Click-Morph-Into-Content (Diegetic UI Transition)
A cursor or tap hits a real UI control (a tab, message bubble, card, or prompt submit button); the clicked element immediately scales up and unclips into the full next scene.
- **Micro-timing:**
  1. Cursor arrives & hovers: `120 ms`
  2. Tactile press down (`scale: 0.94`) + subtle click SFX: `65 ms` (2 f @ 30fps)
  3. Release & spring-expand into full-frame content (`stiffness: 260, damping: 28`): `300 ms` (9 f)

### E. Pull-Back Reveal (Recontextualization)
Start macro-tight on a single detail (a pixel, a chat message, a single card) and smoothly dolly out (`2.5× → 1.0×` over 600–900 ms) to reveal the full dashboard, device, or brand world.

## 3. Virtual Camera Choreography & Z-Space Depth

Even in pure 2D motion, a virtual camera rig turns flat slides into cinema.

### Parallax Depth Planes (3-Layer Minimum)
Place layers on distinct Z planes (or apply proportional translation multipliers during any camera pan/dolly):

| Depth Plane | Parallax Multiplier | Blur / Atmospheric Treatment | Typical Elements |
| --- | --- | --- | --- |
| **Foreground (FG)** | `1.35× – 1.60×` | Slight defocus (`2–6 px` blur), lower opacity (`0.4–0.7`) | Floating glass shards, out-of-focus edges, UI pills |
| **Midground (Hero)** | `1.00×` (Anchor) | Tack-sharp (`0 px` blur), 100% contrast | Primary product, headline, active UI screen |
| **Background (BG)** | `0.25× – 0.55×` | Soft atmospheric glow / subtle grid (`1–3 px` blur) | Studio backdrop, ambient brand glow, dot/line grid |

### Camera Motion Rules
- **One Dominant Axis per Shot:** Pair at most 1 primary move (e.g., slow Z push-in `1.00 → 1.06`) with 1 subtle drift. Never combine simultaneous pan + tilt + roll + zoom unless executing a deliberate 8-frame whip.
- **Continuous Drift (Zero Dead Air):** During "static" holds of ≥ 1.5 s, keep a barely perceptible **2%–4% Z-dolly** (`scale 1.00 → 1.03`) or subtle **±1° parallax drift** so the frame breathes like a live cinema lens.
- **Fixed Anchor, Changing World:** Lock the hero element dead-center while swapping environments, color themes, or supporting cards rapidly behind it (great for multi-chain, multi-platform, or "works everywhere" beats).

## 4. Speed Ramping & Motion Blur Calibration

Speed ramps compress dead travel time while spotlighting hero moments.

| Phase | Time Multiplier | Duration | Visual Cue |
| --- | --- | --- | --- |
| **Approach** | `1.0×` | 400–600 ms | Establish subject cleanly |
| **Whip / Travel Ramp** | `3.5× – 6.0×` | 150–250 ms | Directional motion blur peaks; micro-whoosh SFX leads cut by 150–200 ms |
| **Hero Impact / Slow-Mo** | `0.25× – 0.50×` (or `1.0×` hold) | 800–1,400 ms | Blur clears to 0 px; kick/impact SFX lands; viewer absorbs detail |

**Motion Blur Calibration:**
- Standard cinematic feel: **180° shutter angle** (blur spans 50% of one frame's travel).
- Crisp UI / typography: **90°–120° shutter angle** (or 0° on resting/slow text so glyphs stay sharp).
- Whip transitions: **270°–360° shutter angle** (or explicit directional blur `40–80 px` for 2–4 peak-velocity frames only).


## 4A. Overlapping Scene Hand-Offs & Motion Curves (Unwrapped / Motion Canvas / Manim / Theatre.js)

Plain concatenated hard cuts between unrelated plates turn a launch video into a slideshow. Carry velocity or a shared hero element across every major scene hand-off:

### 1. Overlapping Scene Transitions (Remotion & Motion Canvas)
- **Negative-Offset `Series.Sequence` / `TransitionSeries` (GitHub Unwrapped pattern):** Overlap outgoing and incoming scenes by **12–18 frames** using `<TransitionSeries>` with `springTiming({ config: { damping: 200 }, durationInFrames: 15 })` or negative `offset` values on `<Series.Sequence>` so the outgoing exit acceleration feeds directly into the incoming entrance.
- **Incoming-Scene-Owned Transitions (Motion Canvas pattern):** Let the incoming scene drive `slideTransition`, `zoomInTransition`, or `zoomOutTransition` over the live outgoing scene so motion never pauses for a single dead frame.

### 2. Speed-Ramped Camera Integration (Up to 7× Acceleration)
Instead of easing position directly on long travel paths, **integrate a per-frame speed function** (`remapSpeed`, as in GitHub Unwrapped) so the camera or hero accelerates smoothly up to **7×** into a zoom-through portal:

```ts
// Integrate a per-frame speed multiplier (e.g., 1x -> 7x ramp into a portal cut)
export function remapSpeed(frame: number, speedFn: (f: number) => number): number {
  let acc = 0;
  const steps = Math.max(0, Math.floor(frame));
  for (let i = 0; i < steps; i++) {
    acc += speedFn(i);
  }
  return acc;
}

// Zoom-through portal: distance 1 -> 0.000005, scale = 1 / distance
// Pair with speedFn = (f) => interpolate(f, [0, 90], [1, 7], { extrapolateRight: 'clamp' })
```

### 3. Zero-Acceleration Drifts (Manim) & Per-Keyframe Curves (Theatre.js / AE)
- **Manim `smootherstep` for slow luxury camera drifts (Linear / Apple style):** Use `smootherstep(t) = 6*t**5 - 15*t**4 + 10*t**3` (zero velocity *and* zero acceleration at both ends) or `smoothererstep` (zero jerk) whenever a camera glides slowly across a 3D product or UI plane. Combine with `lag_ratio` staggers for sub-elements.
- **Per-Keyframe Cubic Bézier Handles (Theatre.js / After Effects model):** Never apply one global easing function to an entire multi-beat camera move. Author each keyframe pair `(k_i -> k_{i+1})` with its own outgoing/incoming `UnitBezier(x1, y1, x2, y2)` handles so anticipation, whip peak, and settle each have distinct physics. *(Note: `theatre-js/theatre` has been unmaintained since Aug 2024, so use it only as an optional authoring reference and encode the Bézier math directly in your deterministic timeline.)*
- **2D Virtual Camera Rig (Motion Canvas pattern):** For 2D explainers, drive a single virtual camera container with `centerOn(target)`, `followCurve(path)`, `zoom`, and subtle `rotation` instead of moving 20 layers independently.
- **Settled Hold Rule:** After every hero camera arrival or transition landing, hold the settled frame for **1.5–2.5 s** (with at most a 1–2% `smootherstep` micro-drift) so the viewer absorbs the visual before the next cut.

## 5. Audio-Visual Cut Timing (SFX-Led vs. Kick-Led)

Top motion editors distinguish between **travel cuts** and **payoff hits**:
- **Travel Cuts (Whips, Scale-Throughs, Slides):** Start the micro-whoosh SFX **150–220 ms before** the visual cut so the ear anticipates the motion; cut at the whoosh's peak energy.
- **Payoff Landings (Hero Stat, Logo Lockup, UI Pop):** Land the settled hero frame within **±10 ms (±0.3 frames at 30fps)** of the music downbeat or kick transient.

## 6. Reusable Remotion Whip-Cut & Exponential Zoom-Through

```tsx
import { interpolate, useCurrentFrame, Easing } from "remotion";

export const WhipTransition: React.FC<{
  transitionStart: number;
  durationFrames?: number; // 8 frames @ 30fps = 266ms
  direction?: "left" | "right" | "up";
  outgoing: React.ReactNode;
  incoming: React.ReactNode;
}> = ({ transitionStart, durationFrames = 8, direction = "left", outgoing, incoming }) => {
  const frame = useCurrentFrame();
  const half = Math.floor(durationFrames / 2);
  const local = frame - transitionStart;
  const sign = direction === "left" ? -1 : 1;
  const axis = direction === "up" ? "Y" : "X";

  if (local < 0) return <>{outgoing}</>;
  if (local >= durationFrames) return <>{incoming}</>;

  const isFirstHalf = local < half;
  const outP = interpolate(local, [0, half], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.7, 0, 0.84, 0), // accelerate into cut
  });
  const inP = interpolate(local, [half, durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1), // decelerate out of cut
  });

  // Peak blur right at the cut frame
  const blurPx = isFirstHalf ? outP * 32 : (1 - inP) * 32;
  const offsetPct = isFirstHalf ? sign * outP * 100 : -sign * (1 - inP) * 100;

  return (
    <div style={{ position: "relative", width: "100%", height: "100%", overflow: "hidden" }}>
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `translate${axis}(${offsetPct}%)`,
          filter: `blur(${blurPx.toFixed(1)}px)`,
        }}
      >
        {isFirstHalf ? outgoing : incoming}
      </div>
    </div>
  );
};
```

## 7. Step-by-Step Camera & Transition Workflow

1. **Map Motion Direction on the Storyboard:** Draw one directional arrow (`→`, `↓`, `⊕ zoom-in`, `⊖ pull-back`) between every pair of shots so consecutive moves never fight each other.
2. **Assign Transition Roles:** Default every cut to a clean hard cut on the beat. Upgrade only 25%–35% of cuts to shared-element morphs, click-morphs, or camera whips where they serve the narrative.
3. **Match Velocity Across Cuts:** Ensure the outgoing scene's end velocity matches the incoming scene's start velocity (accelerate in, cut at peak speed, decelerate out).
4. **Layer 3-Plane Parallax:** Offset foreground, hero, and background layers during every pan/dolly so the camera feels physical.
5. **Verify Audio-Visual Lock:** Confirm travel whooshes lead cuts by 150–220 ms and payoff frames land on downbeats.


## 8. Exponential Zoom-Through & FLIP Shared-Element Math

### Exponential Zoom-Through Helper (Remotion)
Linearly animating `scale` from `1` to `8` looks fast at frame 1 and sluggish at frame 10 because perceived zoom speed is logarithmic. Always interpolate the exponent:

```tsx
import { interpolate, Easing } from "remotion";

// Exponential zoom from 1x to maxScale (e.g. 8x) with constant perceived acceleration
export function expZoomScale(localFrame: number, durationFrames: number, maxScale = 8) {
  const p = interpolate(localFrame, [0, durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.7, 0, 0.84, 0),
  });
  return Math.pow(maxScale, p);
}
```

### Shared-Element Bounding-Box Morph (Video FLIP Pattern)
To morph a clicked card or icon smoothly from its position in Scene A (`fromRect`) to its hero frame in Scene B (`toRect`):
1. Record `{ x, y, w, h, radius }` in both scenes in normalized canvas pixels.
2. Interpolate all 5 values simultaneously over `9–13 frames` (300–430 ms @ 30fps) with `cubic-bezier(0.22, 1, 0.36, 1)`.
3. Cross-fade the inner content across the middle 40% of the move (`p: 0.30 → 0.70`) while keeping the outer card shell opaque so the viewer reads one physical object transforming.

## 9. Zero-Cut Single-Take Camera Flight Rules

For continuous single-take explainers and product world fly-throughs (0 hard cuts):
- **Rhythm Without Cuts:** Create visual "beats" every **1.5–2.5 s** using speed ramps (fast flight → brief slow-down on a landmark → fast flight to the next landmark).
- **Foreground Occlusion Wipes:** Fly past a foreground pillar, card edge, or glass pane at `1.5×` parallax speed to naturally reveal the next scene beat.
- **Eye-Lead Framing:** Always keep the next destination visible in the outer third of the frame 300–500 ms before the camera arrives so the viewer never feels lost.
## Anti-patterns (Never Do)

- **Plain Concatenated Slide Cuts:** Joining generated plates or scenes with flat `concat` and zero carried velocity or overlap breaks continuity and reads as a slideshow.
- **Ghosted Character/Object Cross-Dissolves:** Using slow `0.4–1.0 s` opacity cross-dissolves (`xfade=transition=fade`) between two different character poses or distinct 3D hero objects creates double-exposure "AI slideshow" ghosting. Use motivated hard cuts on action, directional whip-pans/paper wipes, foreground occlusion wipes, or optical match-cuts instead.

- **Preset Transition Soup:** Mixing glitch, star-wipe, spin-blur, and page-curl in one video destroys brand authority.
- **Linear Scale Zoom-Throughs:** Linearly scaling `1 → 10` looks fast at first and painfully slow at the end. Always use exponential scale curves.
- **Direction Reversal Mid-Cut:** Panning left out of Shot A and panning right into Shot B creates a jarring visual collision.
- **Stopping Before the Cut:** Letting Scene A ease to a complete stop, waiting 4 frames, and then sliding Scene B in kills continuity. Cut at peak velocity.
- **Unmotivated Camera Shake:** Adding fake handheld wiggle to clean SaaS UI makes precision software look broken.
- **Static Dead Holds:** Leaving a frame 100% frozen with zero drift or ambient life for > 2.5 s feels like a paused slideshow.

## Pre-Ship QA Checklist

- [ ] Hard cuts account for 55%–70% of edits; morphs and camera moves are reserved for purposeful story turns.
- [ ] Every whip or zoom-through cuts at peak velocity with matching outgoing/incoming motion direction.
- [ ] Exponential scaling is used for any zoom > 2× (no linear zoom slowdown).
- [ ] Foreground, hero, and background planes show clear parallax separation during camera moves.
- [ ] Motion blur peaks only during fast travel frames and drops to 0 px on resting text/UI.
- [ ] Travel SFX lead cuts by ~150–220 ms; payoff reveals land cleanly on beat transients.
- [ ] Major scene hand-offs overlap via `TransitionSeries` / negative offsets or match-cut velocity rather than flat concatenated joins.
- [ ] Slow drifts use `smootherstep` (zero acceleration at endpoints) and hero arrivals hold settled for 1.5–2.5 s.
- [ ] Zero ghosted double-exposure opacity cross-dissolves between mismatched character poses or 3D hero objects.
