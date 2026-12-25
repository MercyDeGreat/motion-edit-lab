---
name: UI and App Motion Showcase
description: Use when turning real software, mobile apps, or web dashboards into cinematic motion graphics, product demos, 3D device showcases, or interactive UI walkthroughs.
---

# UI and App Motion Showcase

Turn real interfaces into tactile, cinema-grade motion without sacrificing legibility or authenticity. The best software showcases (Linear, Stripe, Figma, Raycast, Notion, Apple) make the interface itself feel like a physical, finely engineered object, never a flat, raw screen recording dumped on a blank canvas.

## 1. The Golden Rule: Real UI, Simplified Focus

Viewers immediately detect fake wireframes, blurry upscaled captures, or invented app screens. At the same time, raw 100%-scale desktop recordings are unreadable on social feeds and mobile screens. Solve both with **real assets + ruthless focal cropping**:

| Problem | Fix | Target Spec |
| --- | --- | --- |
| Blurry or pixelated UI | Capture at native **2x–3x DPR** (Retina) or export crisp SVG/PNG layers directly from Figma/app build | Minimum 1440px–2560px source width; 60 fps lossless capture for live interactions |
| Microscopic text on mobile | Zoom into the **active 35%–55% viewport zone** rather than showing an entire 16-inch desktop at 1:1 | Body UI text ≥ 28–36 px effective height in 1080p output |
| Cluttered sidebars & chrome | Mask, crop, or softly dim inactive navigation panels to 25%–40% opacity / 4–8 px blur | Eye locks onto the exact focal widget within 0.3 seconds |
| Dead empty whitespace | Tighten container padding, float modular UI cards on a 3D plane, or crop to the active card stack | ≤ 20% dead interior screen void inside the hero frame |

---

## 2. Device Framing & 3D Perspective Rigs

Choose the framing geometry that best serves the shot's job; never tilt a screen into 3D just because you can.

| Rig Type | Pitch / Yaw / Roll | Best Use Case | Legibility Rating |
| --- | --- | --- | --- |
| **Flat Front-On Macro** | `0° / 0° / 0°` (120%–220% zoom) | Typing prompts, clicking buttons, reading numbers, fine UI workflows | Highest (use for 60%+ of tour shots) |
| **Subtle Hero Perspective** | `X: 6°–14°, Y: -12° to +18°, Z: -3° to +3°` | Hero app reveal, floating dashboard cards, parallax depth | High (keeps text legible while adding physical volume) |
| **Dramatic Low-Angle Sweep** | `X: 20°–32°, Y: ±25°–40°` | Hardware/phone arrival, multi-screen fan-out, beat-drop reveal | Medium (use for 1.5s–2.5s beauty beats, then ease flatter for reading) |
| **Isometric Multi-Card Stack** | `X: 35°, Y: -30°, Z: 15°` | Showing ecosystem scale (notifications, widgets, multi-platform sync) | Low–Medium (best for big icons, badges, and visual rhythm) |

### Lighting, Shadows & Physicality
- **Ambient Occlusion & Contact Shadows:** Anchor floating UI cards and devices with a two-layer shadow: a tight, darker contact shadow (`blur: 8–16 px, opacity: 0.35`) plus a wide, soft ambient drop shadow (`blur: 60–120 px, opacity: 0.22`).
- **Bezel & Rim Specular:** Add a subtle 1 px inner top-edge highlight (`rgba(255,255,255,0.12–0.22)` on dark UI) and a slow-moving diagonal glass sheen across device screens during camera orbits.
- **Depth of Field (DoF):** When showing angled 3D UI, apply subtle shallow DoF focused strictly on the active button or card, but never blur the headline or the metric the viewer needs to read.

---

## 3. Cursor Choreography & Click-to-Action Morphs

A human-feeling cursor is the single best guide for the viewer's eye across software UI. Raw mouse recordings look jittery; linear keyframes look robotic.

### Five-Step Cursor Craft
1. **Curved Bezier Paths:** Never move a cursor in a straight line between targets. Add a gentle arc (10%–20% perpendicular bow) that mimics natural wrist travel.
2. **Anticipation & Settle:** Use a fast-out, silky-in curve (`cubic-bezier(0.22, 1, 0.36, 1)`, 320–550 ms travel time) so the cursor accelerates decisively and coasts smoothly onto the target button.
3. **Hover Feedback (80–120 ms before click):** Trigger the target button's real hover state (subtle glow, border brighten, or 1.03x scale lift) as the cursor arrives, before pressing down.
4. **Tactile Click Press:**
   - Scale cursor down to `0.86–0.90x` for **60–90 ms**, paired with a soft expanding ripple ring (`0 → 36 px`, opacity `0.45 → 0`) and a subtle tactile click Foley.
   - Simultaneously depress the UI button (`scale: 0.96–0.98x`) for 80 ms, then spring back.
5. **Click-Morph-Into-Content:** Instead of cutting away after a click, let the clicked element *become* the next scene:
   - A clicked tab expands to fill the viewport.
   - A clicked search bar scales up into a centered prompt stage.
   - A clicked card detaches, floats forward in Z-space, and unfolds into a full dashboard view.

### Touch / Mobile Gesture Equivalent
For iOS/Android showcases, replace the pointer with a **translucent frosted touch orb** (44–56 px circle, 35% white fill + 1.5 px crisp ring) that contracts on press, stretches gently along swipe vectors, and fades out cleanly during holds.

---

## 4. Scroll, Swipe & Micro-Interaction Physics

| Interaction | Duration | Easing / Spring Curve | Craft Detail |
| --- | --- | --- | --- |
| **Vertical Feed Scroll** | 600–1100 ms | `cubic-bezier(0.16, 1, 0.3, 1)` | Slight velocity-linked motion blur; land with target item cleanly framed in upper-middle third |
| **Card / Drawer Slide-In** | 320–480 ms | Spring `stiffness: 260, damping: 26` | Stagger child rows by **35–60 ms** each (max 5 staggered items so it never drags) |
| **Toggle / Switch Snap** | 180–240 ms | Spring `stiffness: 420, damping: 28` | Pair color crossfade with a subtle 2-frame knob stretch along travel axis |
| **Prompt Typing Reveal** | 35–55 ms/char | Slight organic variance (±12 ms) | Blinking caret before start (200 ms) and pause 150 ms before hitting Enter/Send |
| **AI Thinking / Loading State** | 600–1200 ms | Smooth shimmer / pulse loop | Turn loading into dramatic anticipation, then pop the real result on a musical beat |
| **Magnified Callout Loupe** | 300–420 ms | `cubic-bezier(0.2, 0.9, 0.3, 1)` | Pull a crisp 1.4x–1.8x magnified card *out* of the background UI with drop shadow + thin connector line |

---

## 5. Multi-Device & Multi-Window Choreography

When showcasing cross-platform sync (mobile + desktop + web) or multi-step workflows:

1. **Shared-Element Continuity:** Carry one unmistakable anchor (the same avatar, order number, accent badge, or message) from phone screen to desktop screen so the viewer understands the sync instantaneously.
2. **Directional Match-Cutting:** If a user swipes a card *right* on mobile, slide the corresponding desktop dashboard in from the *left* on the exact same motion vector.
3. **Asymmetric Staging:** Place the larger desktop frame slightly recessed in Z-space (85% scale, 4° yaw) and anchor the mobile device in the foreground third (left or right), avoiding symmetrical side-by-side "PowerPoint" layouts.
4. **Sequential Focus, Never Simultaneous Chaos:** Animate **one** device at a time. When the phone completes an action (e.g., taps "Approve"), hold the phone still while the desktop reacts 120–180 ms later with a toast/state update.

---

## 6. Eliminating Dead Screen Space

Empty white or dark voids inside software dashboards kill cinematic energy. Fix them systematically:
- **Crop to Density:** Frame tightly around active charts, message threads, or toolbars; leave outer browser chrome (OS menu bar, bookmarks, personal tabs) completely out of frame.
- **Layer Extraction (2.5D UI Explosion):** Break a single flat screenshot into 3–4 real UI layers (background shell, sidebar, active card, floating modal/toast) separated by **40–90 px in Z-depth** so subtle camera parallax creates instant depth.
- **Ambient Stage Backdrops:** Sit crisp UI frames over a refined studio backdrop (subtle radial brand glow, ultra-fine dot grid, or soft noise gradient) rather than harsh flat `#000000` or `#FFFFFF`.

---

## 7. Standard 4-Shot UI Showcase Sequence (16s–24s)

| Shot | Duration | Camera & Rig | UI Action | Transition Out |
| --- | --- | --- | --- | --- |
| **1. Arrival** | 3.0s–4.0s | Low-angle 3D sweep easing into flat front-on | App window / phone glides into studio light; brand accent glows | Camera pushes straight into focal input |
| **2. Trigger** | 3.5s–5.0s | Flat macro zoom (150%–180%) | Cursor arcs to button or types a real prompt; tactile click ripple | Clicked control morphs into result view |
| **3. Payoff** | 5.0s–7.5s | Slow subtle dolly-out (160% → 115%) | Real output populates with staggered cascade; magnified callout highlights key metric | Directional swipe / card fan-out |
| **4. Ecosystem** | 4.0s–6.5s | Subtle 3D hero perspective (`Y: -14°`) | Cross-device sync or clean full-app beauty frame holding steady | Morphs cleanly into end-card logo |

---

## 8. Anti-Patterns (Never Do)

- **Raw uncropped desktop recordings:** Showing a full 16:9 browser window with tiny 9 px text, bookmark bars, and OS clocks.
- **Fake or wireframe placeholder UI:** Inventing generic rectangles or Lorem Ipsum when the real product exists.
- **Robotic straight-line cursors:** Linear point-to-point cursor keyframes with zero hover state or click feedback.
- **Over-tilted unreadable 3D:** Spinning a phone 60° away from camera while expecting the viewer to read a 4-line notification.
- **Simultaneous animation overload:** Scrolling a list, popping 3 modals, flashing a badge, and orbiting the camera all in the same second.
- **Low-DPI upscaling:** Scaling a 1x screenshot to 200% so UI borders and fonts turn fuzzy and aliased.

---

## 9. Pre-Ship QA Checklist

- [ ] **2x/3x Sharpness:** Is every zoomed-in UI frame razor-sharp with zero aliasing or JPEG artifacts?
- [ ] **One-second focus test:** Pause on any shot: can you tell within 0.5 seconds where the eye is supposed to look?
- [ ] **Real asset audit:** Are all UI labels, avatars, numbers, and states 100% authentic to the real product?
- [ ] **Cursor & touch polish:** Does every cursor move follow a curved ease-out path with hover state + click depression + subtle Foley?
- [ ] **Dead-space check:** Have unnecessary browser chrome, empty margins, and irrelevant sidebars been cropped or dimmed?
- [ ] **Audio restraint:** Are UI clicks and slides subtle, tactile, and rhythmic rather than piercing synthesized beeps?
---

## 10. Capture & Asset Prep Pipeline (Never Blur Your UI)

Great UI motion starts *before* animation with razor-sharp source assets:

| Asset Source | Exact Capture / Export Spec | Pro Tip |
| --- | --- | --- |
| **Web App / SaaS** | Set browser zoom to **125%–150%** on a HiDPI/Retina display (or headless Chromium at `deviceScaleFactor: 2` or `3`) | Hide browser bookmarks, extensions, and OS menu bars; use realistic, clean demo data (no "Test User 123") |
| **iOS / Android Mobile App** | Record native device or simulator at **60 fps lossless** (ProRes / uncompressed PNG sequence) | Lock status bar to clean state (9:41 AM, full Wi-Fi, 100% battery, zero random notification badges) |
| **Figma / Design Files** | Export modular UI cards, buttons, and modals as **SVG** or **3x PNG** with transparent backgrounds | Separate background shell, active card, and floating toast so you can animate parallax depth in Z-space |
| **Code / Terminal Views** | Render crisp vector typography at 18–22 px source size with high-contrast syntax theme | Animate line-by-line focus dimming (active code lines at 100%, surrounding lines at 35% opacity) |

---

## 11. Implementation Parameter Reference (Remotion / CSS / After Effects)

Use these exact baseline values to reproduce flagship SaaS polish in code or keyframes:

```ts
// Studio UI Card Perspective & Shadow Stack (1920x1080)
const uiStage = {
  perspective: 1200,          // px, avoids extreme fisheye distortion
  heroRotateX: 8,             // deg, subtle natural tilt
  heroRotateY: -12,           // deg, angled toward viewer
  borderRadius: 16,           // px, crisp modern macOS/iOS corner radius
  rimHighlight: "inset 0 1px 0 rgba(255, 255, 255, 0.16)",
  shadowStack: "0 10px 24px rgba(0,0,0,0.35), 0 40px 90px rgba(0,0,0,0.28)",
};

// Natural Cursor Travel & Click Spring
const cursorPhysics = {
  travelCurve: "cubic-bezier(0.22, 1, 0.36, 1)", // 350-520ms curved Bezier path
  hoverDelayMs: 90,           // show button hover state before press
  clickScale: 0.88,           // press down for 70ms, then spring back
  rippleRadiusPx: 36,         // fades 0.45 -> 0 over 260ms
};
```

---

## 12. Variation Matrix (Safer vs. Higher-Energy)

| Dimension | Safer / Executive Product Tour | Higher-Energy / Launch Sizzle |
| --- | --- | --- |
| **Camera Angle** | 80% flat front-on macro, 20% gentle 6° hero tilt | Dynamic 3D sweeps (15°–28°), rapid zoom-through portals |
| **Cursor Speed** | Deliberate 450–600 ms travel, 0.4s hover holds | Snappy 260–360 ms travel, instant click-morphs on beat |
| **Transition Style** | Smooth dolly zooms, dip-to-canvas beats, and clean optical match-cuts | Whip-pans, directional card wipes, shared-element morphs |
| **Shot Hold** | 4.5s–8.0s per workflow step (Linear / Raycast style) | 1.8s–3.2s per feature beat (Figma / Browser Co. style) |

---

## 13. UI Showcase Troubleshooting Guide

| Common Flaw | Why It Happens | Exact Fix |
| --- | --- | --- |
| Screen looks flat and "PowerPoint-y" | Single flat screenshot on solid black with no lighting | Add radial studio backlight behind device + 2-layer contact/ambient shadow + 1 px top rim highlight |
| Viewers can't tell what changed after a click | Full desktop screen stayed at 100% zoom | Zoom 160% into the target region *before* the click, trigger hover glow, and dim background chrome to 35% |
| Scrolling feels jittery or strobes | 30 fps render with high scroll speed and no motion blur | Render UI motion at **60 fps** or add subtle directional vertical motion blur during peak scroll velocity |
---

## 14. UI Showcase Shot-Brief Template (Fill Before Animating)

Use this spec to align capture engineers, motion designers, and code-based animation tools (Remotion, Rive, After Effects):

```yaml
ui_showcase_brief:
  aspect_ratio: "16:9 (3840x2160) | 9:16 (1080x1920)"
  fps: 60
  source_assets:
    capture_dpr: "2x–3x Retina PNG/SVG or 60fps lossless screen video"
    clean_demo_data: true      # zero lorem ipsum, zero personal notifications
    status_bar_locked: "9:41 AM, full signal, 100% battery"
  rig_defaults:
    perspective_px: 1200
    hero_tilt_deg: { x: 8, y: -12, z: 0 }
    active_crop_zoom: "145%–185%"
    inactive_chrome_opacity: 0.35
  interaction_grammar:
    pointer_type: "macOS_cursor | frosted_touch_orb_48px"
    click_morph_enabled: true
    stagger_ms: 45
  audio_palette: "soft mechanical clicks, muted glass pops, subtle drawer slides (-14 LUFS)"
```
