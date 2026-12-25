---
name: Motion Kinetic Typography
description: Use when designing or animating headlines, beat-synced word reveals, launch-film copy, variable fonts, or sound-off captions in the style of Apple, Spotify, Linear, Nike, or Anthropic.
---

# Motion Kinetic Typography

Kinetic typography is not "moving text"; it is **visualized cadence**. When done at the level of Apple's *Don't Blink*, Spotify Wrapped, or Linear launch films, every font weight, mask wipe, hold duration, and scale hit reinforces the emotional rhythm of the script and works completely sound-off.

## 1. Readability & Hold-Time Law (Non-Negotiable)

Average comfortable reading speed on motion screens is **180–220 WPM (~3–3.5 words/sec)**, slower than static print because the eye must re-acquire moving elements.

| Copy Role | Word Count | Minimum Full-Readability Hold | Entrance + Exit Budget | Example |
| --- | --- | --- | --- | --- |
| **Rapid Staccato Beat** (Apple *Don't Blink* style) | 1 word (1–2 syllables) | **170–270 ms** (5–8 f @ 30fps) | 0–2 f hard cut or 3 f snap | "Fast." / "Bright." / "Waterproof." |
| **Short Punchy Phrase** | 2–4 words | **800–1,100 ms** (24–33 f @ 30fps) | 180–250 ms enter | "Zero latency." / "Built for teams." |
| **Key Value Prop / Hero Line** | 5–9 words | **≥ 1,200 ms** (36+ f @ 30fps) | 250–350 ms enter | "Keep 25% of every fee you earn." |
| **Data Statement / Stat Card** | Number + 4–6 words | **1,500–2,200 ms** (45–66 f @ 30fps) | 300–450 ms count-up | "$1,000 → $4,200 in 30 days" |

**Hard Rule:** Any **key claim, product benefit, price, or CTA** MUST sit fully settled and legible on screen for **at least 1.2 seconds (36 frames at 30fps / 72 frames at 60fps)**, measured *after* the entrance animation finishes, not including its fade-in.

## 2. Typographic Scale, Hierarchy & Two-Voice Pairing

Never use more than **2 typefaces** (or 1 superfamily with contrast in weight/style) per video.

### Scale Ratios (Normalized to 1080px Canvas Height)
- **Hero Statement:** `96–160 px` (9%–15% of frame height), tight tracking `-0.03em` to `-0.05em`, tight leading `0.95–1.05`.
- **Subhead / Context Line:** `36–54 px` (3.5%–5% of frame height), tracking `-0.01em`, leading `1.15–1.25`.
- **Micro-Type / HUD Label:** `16–22 px` uppercase, wide tracking `+0.10em` to `+0.18em`, opacity `55%–70%`.

### Reference Brand Typography Archetypes

| Brand Archetype | Type Pairing | Signature Motion Grammar | Pacing |
| --- | --- | --- | --- |
| **Apple (*Don't Blink*)** | Monolithic SF Pro / Neo-grotesk | 1–2 syllable word cuts (5–7 f), black/white polarity flips, hard beat lock | Ultra-fast staccato + 1.5 s hero holds |
| **Linear / Vercel** | Clean geometric sans + crisp mono | Baseline mask wipes (`cubic-bezier(0.16, 1, 0.3, 1)`), tight 16–24 px travel, zero bounce | Crisp 200–320 ms reveals |
| **Anthropic / Editorial** | Grotesk + italic serif (**two-voice**) | Quiet opacity + subtle scale (`0.98 → 1.0`), generous negative space, serif keyword emphasis | Calm 350–500 ms holds |
| **Spotify Wrapped** | Bold variable sans + condensed display | Variable `wght`/`wdth` axis morphs on beat, bold color-block wipes, high-contrast cards | Rhythmic 115–130 BPM |
| **Nike / Sport** | Ultra-condensed all-caps display | Hero word scale-in past frame edges, rapid smash cuts, kinetic tracking compression | Aggressive impact hits |

- **Tabular Numerals for Counters:** Always set `font-variant-numeric: tabular-nums` on any count-up number, timer, or year ticker so digits never jitter horizontally mid-animation.

## 3. Core Kinetic Reveal Techniques (When to Use Each)

| Technique | Mechanics | Timing | Best For |
| --- | --- | --- | --- |
| **Line-by-Line Mask Wipe** | Clip each line inside `overflow: hidden`; slide Y from `110% → 0%` with `cubic-bezier(0.16, 1, 0.3, 1)` | 280–400 ms per line, **60–90 ms** stagger | Clean, premium SaaS & brand manifestos |
| **One-Word-Per-Beat Cut** | Hard-cut or 3-frame scale snap (`0.94 → 1.0`) locked to kick/snare/VO transients | 170–450 ms per word | High-energy hooks, feature blitzes |
| **Fixed Line, Swapping Word** | Keep prefix static ("Built for [slot]"); vertically roll or mask-swap only the final noun | 220 ms swap, 600–800 ms hold per noun | Showing versatility with zero eye travel |
| **Hero Word Scale-In + Accent Hit** | Scale single word `0.85 → 1.05` (or past frame edge) paired with a luminance/color flip on impact | 180–260 ms | Emotional climax, chapter titles, rhythmic drops |
| **Name Split Around Object** | Split a 2-word title left and right around a centered product/icon: `"Word  [icon]  Word"` | 350–450 ms split | Product reveals, brand lockups, iconic hero frames |
| **Typewriter / Scramble** | Character-by-character reveal with blinking cursor (or 2–3 frames of mono glyph scramble before lock) | 25–45 ms/char (capped at 900 ms) | AI prompt bars, developer tools, terminal narratives |
| **Variable Font Axis Morph** | Animate `font-variation-settings: 'wght' 300 → 800, 'wdth' 85 → 115` on beat peaks | 240–380 ms | Editorial energy, elastic rhythm without layout shift |
| **Diegetic Type** | Place text *inside* the scene (projected on a 3D wall, behind a moving subject via matte, or inside a chat UI) | Scene-locked | World-building intros, grounded product stories |

## 4. Optical Centering, Alignment & Safe Margins

Mathematical centering often looks wrong to the human eye:
- **Optical Vertical Center:** Nudge centered headlines **2%–4% above** mathematical vertical center (especially all-caps or headlines without descenders).
- **Optical Left Edge:** Round letters (`O, C, G`) and overhangs (`T, V, W, A`) need `-0.02em` to `-0.04em` optical margin alignment when stacked under flat stems (`H, I, M`).
- **Platform Safe Margins (Never Clip Copy):**
  - **16:9 Horizontal (YouTube / Web / Keynote):** Keep all text inside **8% horizontal, 8% vertical** safe zone (10% for broadcast title-safe).
  - **9:16 Vertical (TikTok / Reels / Shorts):** Keep text inside **8% left/right**, **14% top** (status bar/header), and **22%–26% bottom** (captions, handle, CTA buttons; right-side 14% for like/comment icons).
- **Max Line Width:** Keep body/subhead lines to **32–48 characters** (4–7 words) so the eye reads in a single fixation without scanning left-to-right.

## 5. Rhythm-Locked Pacing & Sound-Off First Design

- **Cut/Reveal on Transients, Hold on Silence:** Land word swaps within **±1 frame (±33 ms)** of vocal stress or drum/SFX transients. Leave a brief **150–300 ms negative-space pause** or audio drop right before the single most important line of the video so it hits twice as hard.
- **Sound-Off First:** Assume 60%+ of social viewers start muted. The kinetic type alone must deliver the complete story arc; never rely solely on voiceover for the core claim.
- **Highlighting Over Moving:** For captions or multi-word lines, keep the sentence position locked and animate **opacity (`40% → 100%`) or accent color** word-by-word instead of jumping the whole block around the screen.

## 6. Reusable Remotion Kinetic Line-Mask & Variable Font Component

```tsx
import { interpolate, useCurrentFrame, Easing } from "remotion";

export const MaskedHeadline: React.FC<{
  lines: string[];
  startFrame?: number;
  staggerFrames?: number; // 2-3 frames @ 30fps (66-100ms)
}> = ({ lines, startFrame = 0, staggerFrames = 3 }) => {
  const frame = useCurrentFrame();

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      {lines.map((line, i) => {
        const local = Math.max(0, frame - (startFrame + i * staggerFrames));
        const progress = interpolate(local, [0, 11], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        });
        const yPct = interpolate(progress, [0, 1], [115, 0]);
        const opacity = interpolate(local, [0, 5], [0, 1], { extrapolateRight: "clamp" });
        const weight = Math.round(interpolate(progress, [0, 1], [450, 750]));

        return (
          <div key={i} style={{ overflow: "hidden", paddingBottom: "0.08em" }}>
            <div
              style={{
                transform: `translateY(${yPct}%)`,
                opacity,
                fontSize: 108,
                fontVariationSettings: `'wght' ${weight}`,
                letterSpacing: "-0.035em",
                lineHeight: 1.02,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {line}
            </div>
          </div>
        );
      })}
    </div>
  );
};
```

## 7. Step-by-Step Kinetic Type Workflow

1. **Edit the Script Down First:** Cut filler words until every beat is 1–7 words. If a line takes > 2 lines at hero scale, split it into two sequential beats.
2. **Mark Audio/Beat Grid:** Place markers on vocal stress syllables or music/SFX hits before animating a single letter.
3. **Establish Static Typography First:** Lay out every key frame as a static poster and check hierarchy, optical centering, contrast (≥ 4.5:1 body, ≥ 3:1 large display), and platform safe zones.
4. **Pick One Primary Reveal Grammar:** Commit to 1–2 complementary reveals (e.g., line-mask wipes for statements + fixed-line word swap for feature lists).
5. **Verify Hold Times at 1× Speed (Sound Off):** Watch the render muted. If you have to pause to read any key claim, extend its hold to ≥ 1.2 s.


## 8. Fixed-Line Swapping-Word Component (Remotion)

The "Fixed Line, Swapping Word" pattern keeps the viewer's eye anchored on one horizontal slot while cycling 3–5 concrete nouns on the beat:

```tsx
import { interpolate, useCurrentFrame, Easing } from "remotion";

export const SwappingWordLine: React.FC<{
  prefix: string;
  words: string[];
  framesPerWord?: number; // e.g. 24 frames @ 30fps (800ms)
}> = ({ prefix, words, framesPerWord = 24 }) => {
  const frame = useCurrentFrame();
  const idx = Math.min(words.length - 1, Math.floor(frame / framesPerWord));
  const local = frame - idx * framesPerWord;
  const swapDur = 7; // 233ms crisp vertical roll

  const p = interpolate(local, [0, swapDur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const yPct = interpolate(p, [0, 1], [110, 0]);

  return (
    <div style={{ display: "flex", alignItems: "baseline", gap: 18, fontSize: 88, fontWeight: 700 }}>
      <span style={{ opacity: 0.72 }}>{prefix}</span>
      <span style={{ overflow: "hidden", display: "inline-block", height: "1.12em", verticalAlign: "bottom" }}>
        <span style={{ display: "inline-block", transform: `translateY(${yPct}%)`, color: "#2081E2" }}>
          {words[idx]}
        </span>
      </span>
    </div>
  );
};
```

## 9. Sound-Off Captions & Karaoke Highlighting Spec

When adding captions or narration subtitles to explainers and social videos:

| Property | 16:9 Horizontal Spec | 9:16 Vertical Spec | Rationale |
| --- | --- | --- | --- |
| **Font Size** | `38–46 px` (at 1080p) | `48–62 px` (at 1080×1920) | Legible on 6-inch mobile screens without squinting |
| **Words per Chunk** | `5–8 words` (1–2 lines max) | `3–5 words` (1–2 lines max) | Prevents eye fatigue and multi-line clutter |
| **Vertical Anchor** | `10%–12%` from bottom | `26%–32%` from bottom | Clears TikTok/Reels/Shorts bottom UI chrome |
| **Backdrop Scrim** | `rgba(0,0,0,0.55)` pill, `8–12 px` radius | `rgba(0,0,0,0.60)` pill or crisp `2 px` dark outline | Guarantees ≥ 4.5:1 contrast over bright footage |
| **Active Word Highlight** | Opacity `45% → 100%` or accent color over `60–90 ms` | Scale `1.0 → 1.06` + accent fill over `60–90 ms` | Tracks spoken cadence without bouncing the whole line |
## Anti-patterns (Never Do)

- **Sub-1-Second Key Claims:** Flashing a 7-word value proposition for 0.6 s guarantees viewers miss the message.
- **Per-Character Chaos:** Animating 40 individual letters with random rotations, bounces, and delays destroys legibility and screams 2012 template.
- **Unmasked Floating Text:** Fading text in with a 200 px drift across empty space feels amateur; use tight **16–32 px** travel or a crisp **baseline mask clip**.
- **Jittering Counters:** Animating numbers without `tabular-nums` causes ugly horizontal shaking on every frame.
- **Text Under Platform UI Chrome:** Placing captions or CTAs in the bottom 22% of a 9:16 vertical frame gets covered by TikTok/Reels overlays.
- **Low-Contrast Thin Weights:** 200-weight light grey text over a moving video background disappears after social video compression. Use weight ≥ 500 and a subtle backdrop scrim when over footage.

## Pre-Ship QA Checklist

- [ ] Every key headline, stat, and CTA holds fully settled for **≥ 1.2 s** (≥ 36 f @ 30fps).
- [ ] Maximum 2 typefaces (or 1 superfamily); all animated numbers use `tabular-nums`.
- [ ] All text respects platform safe zones (8% on 16:9; 14% top / 24% bottom on 9:16).
- [ ] Contrast passes ≥ 4.5:1 (or ≥ 3:1 for large bold display) even over busy frames.
- [ ] Piece reads cleanly at 1× speed with **sound completely muted**.
- [ ] Optical alignment and tight display tracking (`-0.03em` to `-0.05em`) applied to all hero titles.
## 10. Round 2 Reverse-Engineered Typography Craft (Apple, Kurzgesagt, Vox & Linear)

- **Diegetic In-Scene Feature Words (Apple iPhone 16):** Instead of slapping flat captions over every shot, anchor hero feature words physically inside the 3D/live scene (behind foreground silhouettes or tracking along architectural planes) so type and camera share one world.
- **Frame-0 Giant Negation Opening (Kurzgesagt):** Open on a single giant high-contrast typographic statement/negation at frame 0 while subtle background motion sustains 4–7 seconds of visual life before the first cut.
- **12fps Stepped Editorial Text & Delayed Lower Thirds (Vox):** For documentary/explainer kinetic text, run callout bars and text reveals at 12fps with the text delayed **2–4 frames** after its backing bar for immediate tactile character.
- **Delayed Minimalist Sign-Off (Linear Diffs):** Keep mid-film typography ultra-sparse while the product speaks, then close on a single **3-word tagline faded in from black** followed by the clean brand lockup.
- **Tactile Word-Impact Audio Pairing:** Sync bold headline slams and swapping words to real non-AI stems from the 108-file library: `10_short_bass_thump.mp3` for heavy editorial headlines, `07_quick_switch_click.mp3` for monospace/UI swaps, and `12_wood_hard_knock.mp3` for warm tactile poster cards.
