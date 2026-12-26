---
name: Interactive Web Motion, Lottie, and Rive
description: Design and implement 60fps interactive web motion using dotLottie v2.0 (Rust/WASM with themes and state machines), Rive View Models and Data Binding, scroll-linked storytelling, and WCAG 2.2 AA reduced motion.
---

# Interactive Web Motion, Lottie, and Rive

Web motion lives inside a real browser budget: every kilobyte of JS delays First Input, and every non-composited layout paint drops frames on mid-tier phones. Choose the lightest runtime that fits the job, animate only GPU-composited properties, and treat `prefers-reduced-motion` as a first-class design state.

## 1. Runtime Selection & Verified Bundle-Size Budgets

Measured gzipped JS footprint in production Vite builds (2026 benchmarks):

| Runtime | Typical Gzipped Payload | Best Use Case | Avoid When |
|---|---|---|---|
| **Native CSS + WAAPI / View Transitions** | **0 KB** | Hover/focus states, reveal transitions, scroll-driven progress (`animation-timeline: view()`) | Complex multi-step timelines or physics-driven interactive gestures |
| **Motion (`motion/mini` / Framer Motion)** | **3.1 KB** (mini) / **24–36 KB** (full React, tree-shaken; ~80 KB incl. React 18 baseline) | React UI transitions, layout `layoutId` shared-element morphs, spring gestures, `useScroll` | Non-React vanilla sites needing heavy SVG morphing or complex timeline scrubbing |
| **GSAP (3.15+)** | **~27 KB** core (~71 KB incl. React 18 baseline) | Editorial hero timelines, pinned ScrollTrigger narratives, SVG DrawSVG/MorphSVG, SplitText | Simple button hovers or React-stateful shared-layout transitions |
| **dotLottie (`@lottiefiles/dotlottie-web`)** | **~14 KB** runtime (~58 KB incl. React 18 baseline) | After Effects vector icon loops, onboarding illustrations, lightweight brand loaders | Interactive multi-state characters responding to live pointer/data inputs |
| **Rive (`@rive-app/canvas`)** | **~56 KB** runtime (~100 KB incl. React 18 baseline) | Stateful interactive mascots, live pointer-tracking hero graphics, game-like UI widgets | Static one-shot hero loops where a 15 KB `.lottie` or CSS animation suffices |

**Hard performance budgets:**
- Total animation JS (runtime + timeline code): **≤ 40 KB gzipped** on marketing landing pages.
- Individual `.lottie` or `.riv` asset file: **≤ 80 KB** for hero pieces, **≤ 15 KB** for icons/loaders (always compress Lottie JSON to binary `.lottie`: typically 70–85% smaller).
- Frame budget: **≤ 16.6 ms/frame** (60 fps) or **≤ 8.3 ms/frame** (120 fps ProMotion displays).

## 2. Micro-Interaction Timing & Easing Scale

Consistent timing scales make an interface feel engineered by one hand instead of stitched from templates:

| Tier | Duration | Recommended Curve | Examples |
|---|---|---|---|
| **Instant / Tactile** | **90–150 ms** | `cubic-bezier(0.2, 0, 0, 1)` | Button press scale (`0.97`), checkbox tick, toggle switch, focus ring |
| **Fast UI Transition** | **180–260 ms** | `cubic-bezier(0.22, 1, 0.36, 1)` (ease-out expo) | Dropdown menus, tooltips, tab underline slide, card hover lift |
| **Modal / Drawer / Hero** | **300–480 ms** | Spring (`stiffness: 260, damping: 24`) or ease-out quint | Modal entrance, mobile drawer, hero headline stagger |
| **Editorial / Scroll Morph** | **500–800 ms** | `cubic-bezier(0.16, 1, 0.3, 1)` | Full-bleed section reveal, shared-element card expansion |
| **Ambient Loop** | **3,000–8,000 ms** | Linear or gentle sine ease-in-out | Subtle gradient drift, floating badge, shimmer skeleton |

- **Exits are faster than entrances:** Make exit durations **20–30% shorter** than entrances (e.g., 240 ms in, 170 ms out) so UI never feels sluggish when dismissed.
- **Stagger cap:** Keep list staggers at **30–50 ms per item** and cap total stagger delay at **≤ 300 ms** so item #10 doesn't wait a full second to appear.

## 3. GPU-Composited Properties Only (60fps Rule)

Only animate properties that run on the browser's compositor thread without triggering Layout or Paint:
- **SAFE (Compositor-only):** `transform` (`translate3d`, `scale`, `rotate`), `opacity`, `clip-path` (simple polygons/insets).
- **DANGEROUS (Triggers Layout/Paint: never animate on scroll or hover):** `width`, `height`, `top`, `left`, `margin`, `padding`, `border-radius`, `box-shadow` (animate a pseudo-element's `opacity` instead), large `filter: blur()` (>8 px on mobile).
- **Use `will-change: transform` sparingly:** Apply only during active interaction or on the 1–2 pinned hero layers; slapping `will-change` on 50 cards blows mobile GPU texture memory.

## 4. Scroll-Linked Storytelling Patterns

### A. Zero-JS CSS Scroll-Driven Reveal (Progressive Enhancement)
```css
@keyframes fade-slide-up {
  from { opacity: 0; transform: translate3d(0, 32px, 0); }
  to   { opacity: 1; transform: translate3d(0, 0, 0); }
}

@supports (animation-timeline: view()) {
  .reveal-card {
    animation: fade-slide-up linear both;
    animation-timeline: view();
    animation-range: entry 10% cover 35%;
  }
}
```

### B. React + Motion (`useScroll` + `useTransform`)
```tsx
import { motion, useScroll, useTransform } from "motion/react";
import { useRef } from "react";

export function ParallaxHero({ children }: { children: React.ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [0, -96]);
  const opacity = useTransform(scrollYProgress, [0, 0.85], [1, 0]);

  return (
    <section ref={ref} style={{ position: "relative" }}>
      <motion.div style={{ y, opacity }}>{children}</motion.div>
    </section>
  );
}
```

### C. GSAP ScrollTrigger Clean Cleanup (React-Safe)
Always wrap GSAP setups inside `gsap.context()` inside `useEffect` so React StrictMode double-mounts never leak pinned spacers or duplicate timelines:
```ts
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.from(".hero-word", {
      yPercent: 110,
      opacity: 0,
      duration: 0.65,
      ease: "power4.out",
      stagger: 0.04,
    });
  }, containerRef);
  return () => ctx.revert();
}, []);
```

## 5. Lottie vs. Rive Production Rules

- **Lottie (`.lottie`):** Export with Bodymovin/LottieFiles using the **dotLottie** binary container. Pause off-screen instances with `IntersectionObserver` so hidden loops don't burn battery. Avoid After Effects expressions, drop-shadow effects, and large embedded PNGs inside Lottie JSON.
- **Rive (`.riv`):** Drive interactivity through named **State Machine inputs** (booleans, numbers, triggers) rather than manually jumping timelines. Lazily dynamic-import the Rive canvas runtime below the fold so it never blocks hero LCP.

## 6. Accessibility: `prefers-reduced-motion` & Keyboard Focus (WCAG 2.2 AA)

Reduced motion does **not** mean "delete all feedback": replace spatial translation, parallax, and zoom with calm **opacity cross-fades** (150–200 ms) and pause ambient loops.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```
- **In React / Motion:** Wrap the app root in `<MotionConfig reducedMotion="user">` so transform animations automatically respect the OS setting while keeping opacity transitions intact.
- **In GSAP:** Gate spatial/pinned timelines with `gsap.matchMedia()` (`"(prefers-reduced-motion: no-preference)"`).
- **Magnetic/hover buttons:** Lock magnetic offset to `0` when `:focus-visible` is active so keyboard Tab focus rings never drift off the button.

## 7. Production Integration Snippets (Rive, dotLottie & SVG)

### A. Lazy Rive State Machine with Visibility Pause (React)
```tsx
import { useEffect, useRef } from "react";
import { useRive, useStateMachineInput } from "@rive-app/react-canvas";

export function InteractiveMascot({ active }: { active: boolean }) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const { rive, RiveComponent } = useRive({
    src: "/animations/mascot.riv",
    stateMachines: "MainSM",
    autoplay: false,
  });
  const isActiveInput = useStateMachineInput(rive, "MainSM", "isActive");

  useEffect(() => {
    if (isActiveInput) isActiveInput.value = active;
  }, [active, isActiveInput]);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el || !rive) return;
    const io = new IntersectionObserver(
      ([entry]) => (entry.isIntersecting ? rive.play() : rive.pause()),
      { threshold: 0.1 }
    );
    io.observe(el);
    return () => io.disconnect();
  }, [rive]);

  return (
    <div ref={wrapRef} style={{ width: 280, height: 280 }} aria-hidden="true">
      <RiveComponent />
    </div>
  );
}
```

### B. Crisp SVG Stroke-Draw Micro-Interaction (0 KB JS)
```css
.check-path {
  stroke-dasharray: 48;
  stroke-dashoffset: 48;
  transition: stroke-dashoffset 220ms cubic-bezier(0.22, 1, 0.36, 1);
}
.is-checked .check-path {
  stroke-dashoffset: 0;
}
```

### C. DevTools Motion Performance Verification
1. Open Chrome DevTools → **Performance** → enable **4× CPU slowdown** and **Paint flashing**.
2. Record 3 seconds of scroll + hover interaction.
3. Confirm: **0 ms Layout Shifts (CLS ≤ 0.1)**, **INP ≤ 200 ms**, no green paint flashes on scrolling cards (compositor-only `transform`/`opacity`), and main-thread frames stay under **16.6 ms**.

## 8. Anti-Patterns (Never Do)

- **Scroll-jacking native wheel/touch physics:** Hijacking scroll velocity breaks trackpads, accessibility tools, and mobile momentum. Animate *from* native scroll progress instead.
- **Animating `width`, `height`, `top`, or `box-shadow` at 60 fps:** Causes continuous layout thrashing and jank on mobile devices.
- **Loading 3+ animation libraries on one landing page:** Shipping GSAP + Framer Motion + Lottie + Rive simultaneously bloats JS past 200 KB gzipped and ruins INP/LCP.
- **Raw uncompressed 1.5 MB Lottie JSON files:** Always convert to `.lottie`, strip unused layers, and avoid raster PNG sequences inside vector JSON.
- **Ignoring `prefers-reduced-motion`:** Triggers vestibular discomfort for sensitive users and fails WCAG 2.2 AA audits.
- **Leaving off-screen canvas/Lottie/Rive loops running:** Drains laptop fans and phone batteries silently in background tabs.

## 8A. 2026 Production Standards: dotLottie v2.0 & Rive Data Binding (View Models)

Modern interactive product motion has moved past raw Lottie JSON blobs and fragile Rive state-machine input chains.

### 1. dotLottie v2.0 Specification (`.lottie` Container + Rust/WASM Runtime)
- Package multi-state Lottie assets into the **dotLottie v2.0** Deflate ZIP container (`application/zip+dotlottie`) instead of shipping separate JSON files:
  - `manifest.json`: package metadata, active animation IDs, theme bindings
  - `a/`: one or more Lottie animation JSON files
  - `i/`: compressed WebP/PNG raster assets (only when vector is impossible)
  - `s/`: declarative state machine JSON files (click, hover, scroll triggers)
  - `t/`: theme JSON files (light/dark mode color swaps without duplicating animations)
- Render with **`@lottiefiles/dotlottie-web`** (Rust + WASM player) for deterministic 60 fps playback, multi-animation switching, and low memory overhead.

### 2. Rive View Models & Data Binding (Replaces Input Spaghetti)
- In **Rive** (`@rive-app/webgl2` / `rive-wasm`), use **View Models and Data Binding** instead of wiring dozens of manual `stateMachine.inputs()` triggers:
  - Store app state (progress values, KPI numbers, theme colors, status enums, avatar images) in a top-level **View Model** decoupled from the artboard layer hierarchy.
  - Bind scene properties directly to View Model fields (one-way or two-way): designers can reorganize nested components or rename layers without breaking frontend runtime code.
  - Swap nested artboards, localized strings, and images dynamically at runtime while preserving smooth spring transitions inside the Rive state machine.

## 8B. Anti-Slop React, Shader & Interactive UI Component Libraries

When replacing generic AI-slop dark cards with tactile, shader-backed, or physics-driven interactive components in React, Next.js, or Remotion web stages, pull from these vetted specialist libraries instead of hand-rolling flat CSS boxes:

| Library | URL | Strength & Best Use Case |
| --- | --- | --- |
| **HorizonX** | `https://horizonx.so/` | Real-time WebGL shader backgrounds, particle systems (`ParticleGalaxy`, `PixelDrift` text dissolve), liquid-metal orbs (`ChromaticOrb`), volumetric glass (`LumenRise`), and tactile React mockups |
| **Libraries.dev** | `https://libraries.dev/` | Agent-ready UI effect libraries: liquid metal, animated borders, voice visualizers, thinking indicators, and magnet tracking for React, SwiftUI, and React Native |
| **beUI** | `https://beui.dev/` | Free open-source animated components for React, Next.js, and React Native built with Framer Motion, Tailwind CSS, and Reanimated (installable via shadcn CLI) |
| **Bencho** | `https://bencho.dev/` | Live-tweakable interactive React micro-interaction blocks where you tune spring/timing parameters before copying clean source code |
| **affectUI** | `https://www.affectui.com/` | Single-file, zero-dependency React components and screens engineered specifically for AI products and SaaS flows |
| **BoardUI** | `https://www.boardui.com/` | React design system for data-rich agentic dashboards (105 editable Tailwind components and 19 chart cards) |

**Integration Guardrails:**
- Never drop raw WebGL shader cards onto a page without an `IntersectionObserver` pause hook and a `prefers-reduced-motion` static fallback frame.
- Keep bento showcase grids strictly restrained: solid dark canvas + borderless charcoal cells + high-contrast WebGL focal point inside each cell so the motion itself carries the visual interest.

## 9. Pre-Ship Web Motion QA Checklist

- [ ] Chrome DevTools Performance trace (4× CPU throttle) holds **≥ 55–60 fps** with zero layout-thrash purple bars during scroll/hover.
- [ ] Total animation JS bundle verified **≤ 40 KB gzipped**; below-the-fold Lottie/Rive runtimes lazy-loaded.
- [ ] OS **Reduce Motion** enabled and tested: parallax, slides, and auto-loops gracefully downgrade to instant/opacity states.
- [ ] Keyboard **Tab / `:focus-visible`** tested on every animated button, card, and magnetic CTA.
- [ ] Off-screen Lottie/Rive/Canvas loops verified paused via `IntersectionObserver` / `document.visibilityState`.
- [ ] Lottie deliverables packaged as dotLottie v2.0 (.lottie ZIP with manifest.json, themes, and state machines) on @lottiefiles/dotlottie-web.
- [ ] Rive interactive scenes use View Models and Data Binding rather than brittle layer-coupled state-machine input chains.
