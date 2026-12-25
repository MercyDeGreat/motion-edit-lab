---
name: motion-storyboard-from-brief
description: >-
  Use when given a motion design / animation / launch video / social ad brief
  and asked for a storyboard, shot list, or generation prompts (video AI, image
  sequence, or code-based motion like Remotion/Motion).
---
# Motion storyboard from a brief

Start by reading `/workspace/motion-lab/library.json` (families with why_it_works, use/avoid notes and examples) for the current family list and benchmarks.

## Benchmarks measured so far (update as batches grow)
| Format | Median avg shot length | Median loudness |
|---|---|---|
| Viral TikTok motion (16 videos) | ~1.5s | -17.6 LUFS (~123 BPM) |
| Brand films (13) | ~1.2s | -16 LUFS |
| Creator showreels (4) | ~1.1s | ~-9 LUFS (loud, often clipping) |
| AI/tech launch films (9) | ~2.8s | quiet, wide dynamics |
| Mascot spec ad, sound-design benchmark (1) | ~7.7s scenes, dense in-shot motion | -14.2 LUFS, LRA 1.8, 120 BPM |
| Concept launch ad, messenger hook (1) | ~1.6s | -11.1 LUFS (too hot to copy), 112 BPM |

- Launch films cut to typing and voiceover, not to the beat.
- Beat-sync beats chance only modestly, so lock the key moments to the beat rather than every cut.
- Brands drop the audio 10–30 dB right before the key line.
- No analyzed video looped frame-exactly. Bookends (open and close on the same frame or word) are the common close.

## Sound design rules (measured on the creative-sound benchmarks)
- **Sparse intro, then a drop:** the opening runs on foley or UI ticks only, with no kick. Dip 15–25 dB just before the first lockup, start the visual about 100 ms early, then land the full bed on the kick.
- **Cut on the sound effect, not the kick:** travel, zoom and swap cuts land on a short 80–200 ms whoosh onset, 150–250 ms before the downbeat. Arrivals and payoffs (logo, key number, CTA) land on the kick. Montage cuts follow sensitive onsets (90% vs 71% chance), not beats.
- **Constant-energy bed:** a sidechain-pumped bed with LRA around 2 LU after the drop. Use a narrow, mono-first mix and keep whooshes and UI sounds centered.
- **UI as percussion:** UI ticks, taps and confirms sit in the groove. Neither benchmark key-tunes its SFX; tuned notes are an optional extra, not the lesson.
- **Mascot or avatar foley:** give a character or the profile picture a signature pop or tone each time it appears.
- **Keep the music under the end card:** never hard-stop it at the logo. Fade only in the last 0.05–0.5s. A 1-frame white flash can reveal the ident.
- **Master** to -14 LUFS with true peak at or below -1 dBTP, even when the reference is hotter.

## Steps
1. Parse the brief: product, audience, platform, length, tone, assets, CTA. Default to 9:16 vertical with sound-off readability and a hook in the first 1.5s, unless the brief says otherwise.
2. Pick 3–5 families by brief type:
   - **AI/SaaS launches:** prompt-to-output, thinking-state-hero, typewriter-scramble, ui-as-hero, two-voice-type, one-accent-colour.
   - **Premium product:** single-focal-long-hold, dark-to-light, micro-type-titles, silence-before-key-line, product-as-object-for-idea.
   - **Viral/social:** claim-in-frame-one, one-word-per-beat, alternation-rhythm, match-cut-carried-object, fixed-anchor-changing-world.
   - **Explainers:** layered-explainer, concrete-metaphor, data-statement-card, cold-open-delayed-ident.
   - **Brand identity:** logo-safe-morph, modular-assembly-logo, morph-to-cta, bookend-open-close.
   - **App/consumer launch:** diegetic-messenger-hook (open inside a designed chat thread), click-morph-into-content (the clicked chip becomes the mask for the next real screen), heritage-year-count (a meaningful number counts to today and becomes the title), staged-reaction-thread (an original group chat as social proof).
   - **Sound-led:** sparse-intro-then-drop, sidechain-pump-constant-energy, grid-locked-micro-whoosh, sfx-led-not-kick-led-cutting, mascot-cartoon-foley, ui-as-percussion.
3. Write a storyboard table with these columns: shot, time in/out, duration, visual, motion and easing, camera, type with the exact copy, color, audio/beat, and family used. Make the shot pacing match the benchmark for the format. Give key lines enough time to read, at least 1.2s fully on screen.
4. Write a cue sheet: every sound event with its time, what it is synced to, and whether it lands on the kick or on a whoosh pickup.
5. Write generation prompts that are always original:
   - (a) A per-shot prompt for text-to-video or image-to-video tools: subject, action, camera move, lens, lighting, palette, duration, and the start and end frame for chaining.
   - (b) Image-sequence or keyframe prompts.
   - (c) Code-based motion notes (Remotion or Motion springs: stiffness, damping, stagger ms).
6. Give variations: a safer one (fewer cuts, longer holds, minimal type) and a higher-energy one (faster cuts, speed ramps, alternation, a louder mix).
7. Give a mix target: about -14 LUFS for social, with no clipping.

## Rules
- Synthesize from patterns. Never recreate a specific video's frames or sequence.
- Use the client's real assets (screenshots, logos, profile picture) as hero visuals. Never ship placeholders.
- Sound should be tasteful and professional. No synthesized beep or click spam.
- Avoid copying content flagged as problematic in the library.
- Be direct and practical.
