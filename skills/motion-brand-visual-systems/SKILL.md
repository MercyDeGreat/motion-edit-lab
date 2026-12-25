---
name: Motion Brand Visual Systems
description: Use when establishing a cohesive visual and motion identity across an entire video or campaign, covering palettes, accent/glow discipline, modular grids, card elevation, motion design tokens, and multi-aspect-ratio adaptation.
---

# Motion Brand Visual Systems

The difference between a collection of cool shots and a $100k Apple, Linear, Stripe, or Spotify launch film is **systemic restraint**. Every color, glow, grid margin, corner radius, duration, and easing curve must obey one shared token table from frame 1 to the final lockup.

## 1. Studio Color Palettes & Accent Discipline

Never scatter 5 saturated colors across a dark canvas. High-end brand motion follows the **85 / 12 / 3 Rule**:
- **85% Neutral Canvas & Surfaces:** Deep studio darks or clean architectural lights.
- **12% Typography & Structural Chrome:** Crisp high-contrast text, muted secondary labels, hairline borders.
- **3% Single Brand Accent:** One unmistakable hue reserved for the active element, CTA, or emotional focal point.

### Reference Dark-Studio vs. Light-Studio Palettes

| Token Role | Dark-Studio System (Linear / Apple Pro) | Light-Studio System (Stripe / Google / Anthropic) | Contrast / Usage Rule |
| --- | --- | --- | --- |
| `bg.canvas` | `#05060A` – `#0A0C12` (never flat `#000` with banding) | `#F7F8FA` – `#FAF9F6` (warm/cool paper, not harsh `#FFF`) | Add 1%–2% monochrome grain on dark gradients |
| `bg.surface` | `#11141E` – `#161B26` | `#FFFFFF` | Card/panel base layer |
| `bg.elevated` | `#1C2232` (or `rgba(255,255,255,0.06)` glass) | `#FFFFFF` + soft shadow | Floating modals, active cards |
| `border.subtle` | `rgba(255, 255, 255, 0.08–0.12)` (1 px) | `rgba(15, 23, 42, 0.08–0.10)` (1 px) | Defines glass edges without harsh boxes |
| `text.primary` | `#F5F7FA` (96% white reduces halation) | `#0F172A` | Headlines & hero data (contrast ≥ 12:1) |
| `text.muted` | `#8E97A8` (opacity 60%–68%) | `#526075` | Subheads, metadata (contrast ≥ 4.5:1) |
| `accent.brand` | Single vivid brand hue (e.g., `#2081E2`, `#1DB954`, `#5E6AD2`) | Single vivid brand hue | Strictly 1–2 focal elements per frame |

### Glow & Ambient Lighting Discipline
- **One Accent Glow Per Frame:** Place a single soft radial ambient glow (`opacity 0.14–0.24`, blur `120–240 px`) behind the hero object; never stack competing neon halos behind every card.
- **Breathing Idle Motion:** Modulate ambient glow opacity gently (`0.16 ↔ 0.22`) or scale (`0.96 ↔ 1.04`) on a slow 3–4 s sine cycle so dark studio frames feel alive without distracting.
- **Polarity Flips (Alternation Rhythm):** Alternate dark studio scenes with 1–2 crisp light-mode or accent-flood frames at major chapter turns to reset viewer attention.

## 2. Motion Design Tokens (Duration & Easing Scales)

Stop guessing durations shot-by-shot. Define a strict token scale up front and pick exclusively from it.

### Standardized Duration Scale (Adapted from Material 3, Linear & Stripe)

| Token | Milliseconds | Frames @ 30fps | Frames @ 60fps | Assigned Role |
| --- | --- | --- | --- | --- |
| `dur.instant` | `100 ms` | 3 f | 6 f | Micro-hover, button press, cursor click, icon swap |
| `dur.fast` | `180 ms` | 5–6 f | 11 f | Exits, badge pops, staccato word hits, tooltip reveals |
| `dur.base` | `300 ms` | 9 f | 18 f | Standard UI cards, line-mask headlines, tab switches |
| `dur.emphasized` | `450 ms` | 13–14 f | 27 f | Hero entrances, shared-element morphs, modal expansions |
| `dur.slow` | `650 ms` | 20 f | 39 f | Dramatic dark-to-light reveals, 3D camera hero sweeps |

### Brand Personality → Motion Token Matrix

| Brand Personality | Reference Brands | Base Duration | Signature Easing | Spring Policy |
| --- | --- | --- | --- | --- |
| **Precision / Dev Tool** | Linear, Vercel | `180–300 ms` | `cubic-bezier(0.16, 1, 0.3, 1)` (expo-out) | Zero bounce; springs only for drag momentum |
| **Trust / Fintech** | Stripe, Wise | `350–500 ms` | `cubic-bezier(0.22, 1, 0.36, 1)` (smooth decel) | No springs; calm, inevitable glide |
| **Expressive Consumer** | Google M3, Spotify | `300–450 ms` | `cubic-bezier(0.05, 0.7, 0.1, 1.0)` | Subtle tactile springs (`damping: 20–24`) |
| **Playful / Mascot** | Duolingo, Discord | `250–400 ms` | `cubic-bezier(0.34, 1.35, 0.64, 1)` | Bouncy springs (`damping: 14–18`) + squash/stretch |
| **Editorial / Calm AI** | Anthropic, Notion | `350–550 ms` | `cubic-bezier(0.25, 0.8, 0.25, 1)` | Minimal bounce; generous negative-space pauses |

## 3. Modular Grids, Safe Zones & Elevation Systems

### Grid Architecture
- **16:9 Horizontal (1920×1080 / 3840×2160):** 12-column grid, **8% outer margins** (`154 px` @ 1080p), `24 px` gutters. Align every card edge, headline baseline, and UI callout to column boundaries.
- **9:16 Vertical (1080×1920):** 6-column grid, **8% side margins** (`86 px`), **14% top safe** (`268 px`), **24% bottom safe** (`460 px`). Stack hero visual in the middle 55% and headline in the upper-middle band.
- **1:1 Square (1080×1080):** 8-column grid, **8% outer margins** (`86 px`). Favor centered symmetry or 60/40 top-bottom splits.

### Anti-Slop Surface & Elevation Architecture
Default to **frameless full-bleed canvases** (warm archival paper `#F6F3EC`, clean studio white `#FAFAFA`, or lit obsidian `#0A0A0D` with radial studio falloff), never build generic dark-mode CSS `backdrop-filter` glassmorphism SaaS buzzword cards.
- **Concentric Radius Law (when framing real `2×` product captures):** `innerRadius = outerRadius - padding` (e.g., `24 px` outer window frame with `12 px` padding → `12 px` inner media radius).
- **Real Product Window Shell (Dark or Light):**
  - Present real `2×` software screenshots either frameless in subtle perspective with soft falloff light or inside a minimal `18–24 px` radius shell with a `1 px` hairline (`rgba(255,255,255,0.10)` on dark, `rgba(15,23,42,0.08)` on light) and a 2-layer grounding shadow (`0 4px 12px rgba(0,0,0,0.06), 0 24px 60px rgba(0,0,0,0.45)`).
- **True Frosted Glass (3D Only):** When glass is part of the art direction, render real refractive WebGL/Three.js `MeshTransmissionMaterial` or Blender Principled BSDF glass, never flat CSS `backdrop-filter` rectangles.

## 4. Multi-Aspect-Ratio Adaptation (16:9 ↔ 9:16 ↔ 1:1)

Never blindly center-crop a 16:9 video into 9:16 (it chops off headlines and UI edges). Reflow the layout from shared tokens:

| Element | 16:9 Horizontal | 9:16 Vertical | 1:1 Square |
| --- | --- | --- | --- |
| **Split Layout** | Side-by-side (Left copy 45% / Right UI 55%) | Top-to-bottom stack (Top copy 30% / Mid UI 50% / Safe bottom 20%) | Compact vertical stack or full-bleed hero |
| **Hero Type Size** | `96–140 px` (on 1080p height) | `76–108 px` (on 1080px width; max 3–4 words/line) | `80–112 px` |
| **Camera Dolly** | Wide lateral pans + subtle Z-push | Vertical reveals + centered Z-push (avoid wide horizontal whips) | Centered Z-push + clean vertical wipes |
| **Modular Grid Tiles** | `4 × 3` or `5 × 2` | `2 × 4` or `3 × 3` | `3 × 3` |

## 5. Reusable Motion Design Token Module (TypeScript / Remotion)

```ts
export const BRAND_TOKENS = {
  color: {
    bgCanvas: "#07090F",
    bgSurface: "#121622",
    bgGlass: "rgba(20, 25, 38, 0.74)",
    borderSubtle: "rgba(255, 255, 255, 0.10)",
    textPrimary: "#F5F7FA",
    textMuted: "#8F98AA",
    accent: "#2081E2", // swap per brand
    accentGlow: "rgba(32, 129, 226, 0.22)",
  },
  radius: { sm: 8, md: 16, lg: 24, pill: 9999 },
  durationMs: { instant: 100, fast: 180, base: 300, emphasized: 450, slow: 650 },
  easing: {
    enter: [0.16, 1, 0.3, 1] as const,       // snappy expo-out
    exit: [0.3, 0, 0.8, 0.15] as const,      // fast accelerate-out
    morph: [0.22, 1, 0.36, 1] as const,      // smooth shared-element
  },
  spring: {
    crisp: { mass: 1, stiffness: 260, damping: 32 },
    pop: { mass: 0.8, stiffness: 320, damping: 20 },
  },
  safeMarginPct: {
    "16:9": { top: 8, right: 8, bottom: 8, left: 8 },
    "9:16": { top: 14, right: 12, bottom: 24, left: 8 },
    "1:1": { top: 8, right: 8, bottom: 8, left: 8 },
  },
} as const;

export const msToFrames = (ms: number, fps = 30) => Math.max(1, Math.round((ms * fps) / 1000));
```

## 6. Step-by-Step Brand System Workflow

1. **Audit Brand Assets First:** Extract exact brand hex codes, SVG logo lockups, official font files, and real product screenshots. Never substitute placeholder icons or guessed colors.
2. **Lock the Token File:** Define `BRAND_TOKENS` (palette, 5 durations, 3 easings, 2 springs, radii, safe margins) before building Scene 1.
3. **Design 3 Anchor Keyframes (Styleframes):** Build static styleframes for (a) Hook/Title Card, (b) Product UI Hero, and (c) End Lockup. Verify they look like frames from the same film.
4. **Enforce One-Accent Discipline:** Audit every scene so the brand accent color appears only on the single focal point or CTA.
5. **Verify Cross-Ratio Reflow:** If shipping both 16:9 and 9:16, drive layout props from `width > height` breakpoints using the same token file.


## 7. Scene-Polarity Pacing & Visual Rhythm Blueprint

A 45–60 second video rendered on one unchanging dark slate feels monotonous by second 25. Use deliberate polarity shifts at chapter turns:

| Story Beat | Recommended Surface Polarity | Glow / Accent Budget | Purpose |
| --- | --- | --- | --- |
| **0–5 s Hook** | Deep Dark Studio (`#06080F`) + 1 sharp accent hit | High contrast, tight 180 px radial glow | Instant scroll-stop authority |
| **5–20 s Problem / Context** | Dark Studio + subtle muted cards (`text.muted`) | Low accent (≤ 2% frame area) | Creates visual tension before the reveal |
| **20–40 s Product Hero Demo** | Dark Studio OR crisp Light-Mode polarity flip | 1 active accent per interaction | Resets attention; showcases real product UI |
| **40–52 s Proof / Stats Climax** | High-contrast Accent Flood OR clean Light Card | Bold monochrome + single accent numeral | Makes key metrics and claims unforgettable |
| **52–60 s Brand Lockup & CTA** | Return to Opening Dark Studio (**Bookend**) | Clean centered brand glow + crisp lockup | Completes the visual loop with prestige |

## 8. Brand Lockup & End-Card Specification

The final 3–5 seconds carry the entire brand recall of the video. Never rush or crowd the end card:
- **Clear Space:** Keep at least `1.5×` logo-mark height of pure unobstructed negative space around the brand lockup.
- **Lockup Build Sequence (650–900 ms total):**
  1. Mark/icon resolves via clean morph or scale-in (`0–350 ms`, `dur.emphasized`).
  2. Wordmark slides out from mask (`180–520 ms`, `dur.base`).
  3. Tagline + Store/URL CTA fades up beneath (`420–750 ms`, muted `70%` opacity).
- **Final Hold Duration:** Hold the completely settled end lockup for **≥ 1.8–2.5 seconds** (54–75 frames @ 30fps) with music sustaining cleanly underneath (never chop music off abruptly on the final frame).
- **Bookend Rule:** Mirror one visual motif from frame 1 (ambient glow hue, grid lines, or framing geometry) in the final lockup so the video feels architected as a whole.
## Anti-patterns (Never Do)

- **Rainbow AI-Slop Gradients:** Slapping default purple-pink-cyan neon glows onto every dark frame erases brand distinctiveness.
- **Inconsistent Timing Across Scenes:** Animating Scene 1 at snappy 180 ms expo-out and Scene 2 with sluggish 700 ms bounce breaks cohesion.
- **Mismatched Corner Radii:** Nesting a `24 px` rounded image inside a `24 px` card with `16 px` padding creates ugly pinched corners. Always obey `inner = outer - padding`.
- **Banding on Dark Backgrounds:** Rendering smooth 8-bit dark radial gradients without 1%–2% subtle noise produces visible stair-step rings after H.264 compression.
- **Blind Center-Cropping for Vertical:** Cropping a 16:9 render into 9:16 slices off margins and shoves text under TikTok/Reels UI buttons.
- **Placeholder Assets in Final Renders:** Shipping generic mock UI or stand-in avatars instead of authentic brand screenshots destroys viewer trust.

## Pre-Ship QA Checklist

- [ ] All colors, radii, durations, and easing curves pull from a single shared token table.
- [ ] 85/12/3 color discipline holds: one clear brand accent draws the eye in every shot.
- [ ] Dark gradients include subtle 1%–2% film grain (zero visible H.264 banding).
- [ ] Concentric border radii and grid margins align cleanly across all cards and overlays.
- [ ] Every target aspect ratio (16:9, 9:16, 1:1) uses dedicated reflowed layouts inside platform safe zones.
- [ ] Opening frame, hero UI, and closing brand lockup read as one unified visual identity.
