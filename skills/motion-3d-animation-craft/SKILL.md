---
name: Motion 3D Animation Craft
description: Build 3D product reveals, brand idents, floating UI stages, and Blender 5.x headless/MCP pipelines with Geometry Nodes, Grease Pencil 3.0 hybrid cel, pre-render frustum margin checks, AgX, and studio HDRI lighting.
---

# Motion 3D Animation Craft

Studio-grade 3D motion is 60% lighting and materials, 25% camera discipline, and 15% geometry. Even a simple rounded slab looks like an Apple keynote hero when lit with controlled specular reflections, calibrated PBR materials, and intentional lens choice.

## 1. Studio Lighting Recipes (3-Point + Rim + HDRI)

Never light a 3D product with a single point light or flat ambient light. Use area lights (softboxes) that create clean, readable specular highlights along beveled edges.

### Standard Product Studio Lighting Ratios

| Light Role | Position (Clock / Elevation) | Intensity Ratio | Color Temp | Shape & Size | Job |
| --- | --- | --- | --- | --- | --- |
| **Key Light** | 10 o'clock (45° side, 35° up) | **1.0 (100%)** | 5200K–5600K (neutral white) | Large softbox / rect area light | Defines primary form and main soft shadow |
| **Fill Light** | 2–3 o'clock (opposite key, 15° up) | **0.25–0.40** (2.5:1 to 4:1 contrast) | 6000K–6500K (cool hint) | Very wide soft panel | Lifts dark shadows without erasing depth |
| **Rim / Edge Light** | 5–7 o'clock (behind, 25°–45° up) | **0.60–1.20** (stronger on dark bg) | Brand accent or 6500K | Narrow strip light (tall/thin) | Carves a razor-sharp silhouette off a dark backdrop |
| **Top Gradient Card** | Directly overhead, tilted 10° | **0.30–0.50** | 5500K | Wide overhead diffuser | Paints a sleek horizontal reflection band across glass/metal |
| **Studio HDRI / EnvMap** | 360° surround | **0.15–0.35** intensity | Neutral studio softboxes | Studio softbox HDRI (not outdoor sky) | Feeds realistic micro-reflections into metallic/glass PBR shaders |

**Dark-Studio Rule (Apple / Linear aesthetic):** Set background to near-black (`#05060A` to `#0B0D14`), lower Fill to `0.15–0.20`, and push Rim Light to `1.0–1.5` with a narrow strip softbox so the product's chamfered edges glow against pure darkness.

**Light-Studio Cyclorama Rule (Google / Consumer Hardware):** Use an infinite curved cove (`#F2F4F8` to `#EAECEF`), raise Fill to `0.45`, and add a subtle **negative fill** (black matte flag off-camera left/right) to carve dark contrast lines into glossy glass and chrome.

## 2. Calibrated PBR Material Recipes

Real-world materials never have `roughness: 0.0` or `roughness: 1.0`, and real metals never have `metalness: 0.5`. Stick to physically plausible ranges:

| Material | `metalness` | `roughness` | `ior` | `transmission` / `clearcoat` | Notes & Micro-detail |
| --- | --- | --- | --- | --- | --- |
| **Clear Studio Glass** | `0.0` | `0.04–0.08` | `1.50–1.52` | `transmission: 0.92–0.98`, `thickness: 0.4–1.2` | Add subtle `attenuationColor` tint; always bevel edges so rim light catches |
| **Frosted / Satin Glass** | `0.0` | `0.22–0.35` | `1.48–1.52` | `transmission: 0.85`, `thickness: 0.8` | Great for floating UI glass cards over glowing backgrounds |
| **Brushed Aluminum / Titanium** | `0.92–1.0` | `0.22–0.34` |: | `anisotropy: 0.6–0.85` | Use subtle anisotropic roughness map; base color `#B8C0CC` (never pure `#FFFFFF`) |
| **Anodized Dark Metal** | `0.88–0.96` | `0.28–0.40` |: | `clearcoat: 0.15` | Base color `#1A1E28` to `#2A303C`; relies heavily on strip rim lights |
| **Matte Soft-Touch Plastic** | `0.0` | `0.52–0.68` | `1.46` | `clearcoat: 0.05–0.1` | Base color value ≤ 85% luminance so highlights don't clip |
| **Glossy Ceramic / Acrylic** | `0.0` | `0.08–0.15` | `1.50` | `clearcoat: 0.8–1.0`, `clearcoatRoughness: 0.06` | Crisp studio reflections; pair with dark/light overhead cards |
| **Emissive Brand Accent** | `0.0` | `0.4` |: | `emissiveIntensity: 1.5–3.0` | Pair with selective Bloom (threshold `1.0`, intensity `0.35–0.6`) |

**Bevel Rule:** Every hard-surface edge in 3D MUST have a bevel/chamfer (`0.5–2.5 mm` real-world scale, 3–5 segments). Razor-sharp 90° CG edges never catch specular highlights and immediately scream "amateur 3D".

## 3. Camera Rigs, Focal Length & Depth of Field

Camera lens choice dictates perceived scale and luxury more than any shader.

| Shot Type | Full-Frame Focal Length | Vertical FOV (16:9) | Aperture (`f-stop`) | Best Use Case |
| --- | --- | --- | --- | --- |
| **Hero Product Reveal** | **50–85 mm** | **24°–39°** | `f/2.8 – f/4.0` | Minimal perspective distortion, sleek luxury proportions |
| **Macro Detail Sweep** | **85–135 mm** | **15°–24°** | `f/2.0 – f/2.8` | Close-up on bevels, buttons, glass edges, shallow bokeh |
| **Dramatic / Architectural** | **24–35 mm** | **54°–73°** | `f/5.6 – f/8.0` | Bold low-angle reveals, UI worlds, fly-through portals |
| **Isometric / Technical** | **150–200 mm** (or Ortho) | **10°–14°** | `f/8.0+` | Exploded views, modular grids, architecture diagrams |

### 4 Core Camera Rigs

1. **Dolly Push-In (Tension / Focus):** Move camera smoothly along local Z toward the hero (`15%–25%` closer over 2–3 s) with an expo-out ease. Never substitute digital 2D scale for a real Z-dolly - real dolly creates foreground/background parallax.
2. **Controlled Orbit / Arc (Sculptural Reveal):** Parent camera to a centered `Empty / Pivot` at the object's center of mass. Rotate **25°–65°** horizontally and **5°–12°** vertically - never spin a full 360° unless it's a looping turntable.
3. **Macro Sweep (Craft Showcase):** Slide camera laterally across a beveled edge at 85–100 mm while shifting focus distance from front corner to rear logo.
4. **Exploded-View Pull-Back:** Pull camera back 30% while parenting internal layers to expand along their local normal axis (staggered by 2–3 frames per layer, `cubic-bezier(0.16, 1, 0.3, 1)`).

## 4. Turntable, Hero Reveal & 2D-to-3D Hybrid Compositing

- **Turntable Loop:** Constant linear rotation (`360°` over 6–10 s) on Y, with a subtle sinusoidal float (`±0.08` units, 0.5 Hz) and fixed studio lighting so reflections glide smoothly across the surface.
- **UI-as-Hero Floating Screen:** Tilt a crisp 2D UI screenshot or live canvas **8°–16° on Y** and **4°–8° on X** in 3D space, wrap it in a beveled glass/aluminum bezel, and cast a soft colored bounce light underneath. **Legibility guard:** Flatten tilt back toward `0°–5°` whenever the viewer must read small text inside the UI.
- **2D-to-3D Hybrid Workflow:** Render 3D hero passes with alpha (or WebGL canvas inside Remotion `<ThreeCanvas>`), then composite crisp 2D vector typography, callout lines, and motion-blurred HUD overlays on top. Never bake crisp 2D headlines into low-res 3D textures.
- **Blender / Render Engine Baseline:** Use **AgX** or **ACES Filmic** color management (never Standard sRGB, which clips highlights to ugly neon). In Cycles, enable Adaptive Sampling (`0.02–0.05` noise threshold) + OpenImageDenoise; in EEVEE/WebGL, enable soft shadows and high-res environment cubemaps (`256–512`).

## 5. Reusable React Three Fiber / Remotion Three Setup

```tsx
import { ThreeCanvas } from "@remotion/three";
import { Environment, Lightformer, RoundedBox } from "@react-three/drei";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

export const StudioHeroScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  // Smooth hero orbit: 40 deg sweep with expo-out settle
  const t = interpolate(frame, [0, 3 * fps], [0, 1], {
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const rotY = interpolate(t, [0, 1], [-0.45, 0.25]);
  const camZ = interpolate(t, [0, 1], [6.2, 4.8]);

  return (
    <ThreeCanvas
      width={width}
      height={height}
      camera={{ position: [0, 0.35, camZ], fov: 32 }} // ~60mm equivalent
      gl={{ antialias: true, toneMappingExposure: 1.05 }}
    >
      <color attach="background" args={["#06080F"]} />

      {/* 3-Point Studio Softbox Rig via Procedural Lightformers */}
      <Environment resolution={256}>
        {/* Key Softbox (10 o'clock) */}
        <Lightformer form="rect" intensity={2.4} position={[-5, 4, 4]} scale={[5, 5, 1]} target={[0, 0, 0]} />
        {/* Cool Fill Panel (3 o'clock, ~30% of key) */}
        <Lightformer form="rect" intensity={0.7} color="#CFE0FF" position={[6, 1, 3]} scale={[6, 4, 1]} target={[0, 0, 0]} />
        {/* Brand Accent Rim Strip (behind) */}
        <Lightformer form="rect" intensity={3.2} color="#2081E2" position={[0, 2.5, -5]} scale={[1.2, 7, 1]} target={[0, 0, 0]} />
        {/* Overhead Reflection Band */}
        <Lightformer form="rect" intensity={1.2} position={[0, 6, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[8, 2, 1]} />
      </Environment>

      {/* Beveled Anodized Hero Slab */}
      <group rotation={[0.12, rotY, 0]}>
        <RoundedBox args={[2.6, 1.6, 0.18]} radius={0.12} smoothness={6}>
          <meshPhysicalMaterial
            color="#181D29"
            metalness={0.9}
            roughness={0.28}
            clearcoat={0.25}
            clearcoatRoughness={0.15}
          />
        </RoundedBox>
      </group>
    </ThreeCanvas>
  );
};
```


## 5A. Pipeline Choice & Anti-Template-Default Rules

Never start a flagship 3D reveal from naive WebGL defaults. Reverse-engineering `remotion-dev/template-three` and generic Three.js starters reveals why default scenes look like plastic demos:
- **Never use `meshPhongMaterial` or `MeshNormalMaterial`** on lit product shots (non-PBR, no real specular reflections).
- **Never light with a lone `ambientLight` + `pointLight`** and no environment map or shadows.
- **Never pass `<ThreeCanvas linear>`** on a lit product scene (it disables ACES/AgX tone mapping and outputs raw LinearSRGB, crushing highlights).
- **Never animate a constant linear spin** (e.g., `interpolate(frame, [0, duration], [0, Math.PI * 6])`) with zero easing or settled hold.

**Pipeline-Choice Rule:**
- **Blender 4.5 LTS (Cycles via `bpy`)** → First choice for Apple/Nothing-grade hero product reveals where path-traced strip highlights, real glass refraction, and multi-shot asset consistency matter.
- **React Three Fiber + `pmndrs/drei` + `pmndrs/postprocessing`** → First choice for real-time/interactive 3D UI stages, kinetic typography in Z-space, and fast programmatic camera rigs inside Remotion.

## 5B. `pmndrs/drei` Studio Rig + `pmndrs/postprocessing` HDR Chain

Replace default lights and raw canvases with the calibrated `drei` + half-float `postprocessing` stack:

```tsx
import * as THREE from 'three';
import {
  Environment, Lightformer, ContactShadows,
  MeshTransmissionMaterial, MeshReflectorMaterial,
} from '@react-three/drei';
import {
  EffectComposer, Bloom, ToneMapping, DepthOfField, Noise,
} from '@react-three/postprocessing';
import { ToneMappingMode, BlendFunction } from 'postprocessing';

// 1. Studio reflection probe with emissive Lightformer strip softboxes (toneMapped={false})
<Environment resolution={512} environmentIntensity={0.85}>
  {/* Key strip softbox: paints long specular highlight across metal & glass bevels */}
  <Lightformer form="rect" intensity={3.5} position={[-4, 3, 4]} scale={[1.2, 6, 1]} target={[0, 0, 0]} toneMapped={false} />
  {/* Rim strip: carves silhouette off dark obsidian backdrop */}
  <Lightformer form="rect" intensity={4.5} position={[3, 2.5, -5]} scale={[0.6, 7, 1]} color="#D8E6FF" target={[0, 0, 0]} toneMapped={false} />
  {/* Overhead gradient diffuser */}
  <Lightformer form="rect" intensity={1.6} position={[0, 6, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[8, 2, 1]} toneMapped={false} />
</Environment>

// 2. Real refractive frosted glass (never CSS backdrop-filter)
<MeshTransmissionMaterial
  samples={6} thickness={0.8} roughness={0.18}
  ior={1.5} chromaticAberration={0.04} backside
/>

// 3. Soft grounded shadow + blurred studio floor reflections
<ContactShadows position={[0, -1.01, 0]} opacity={0.55} scale={10} blur={2.0} far={4} />
<mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.02, 0]}>
  <planeGeometry args={[24, 24]} />
  <MeshReflectorMaterial blur={[300, 100]} resolution={512} mixBlur={1} mixStrength={1.2} roughness={0.65} color="#0A0C12" mirror={0.35} />
</mesh>

// 4. Half-float HDR post-processing chain (prevents 8-bit dark-gradient banding & clips bloom to HDR highlights only)
<EffectComposer frameBufferType={THREE.HalfFloatType} multisampling={4}>
  <Bloom luminanceThreshold={1.0} mipmapBlur intensity={0.45} radius={0.85} />
  <DepthOfField focusDistance={0.02} focalLength={0.04} bokehScale={1.8} />
  <Noise opacity={0.02} blendFunction={BlendFunction.SCREEN} />
  <ToneMapping mode={ToneMappingMode.AGX} />
</EffectComposer>
```

**Key engineering rules:**
- **Always use `THREE.HalfFloatType`** on `EffectComposer`: default `UnsignedByteType` (8-bit) causes visible banding in dark studio gradients and breaks selective bloom.
- **Keep `luminanceThreshold={1.0}` on `Bloom`** with `mipmapBlur` so only true HDR emissives and strip reflections glow (zero hazy halo over the whole frame).
- **Default to `ToneMappingMode.AGX`** (with ACES Filmic as fallback) so bright specular hits roll off smoothly without hue-shifting or hard-clipping to white.

## 5C. Scripted Blender 4.5 LTS (`bpy` Cycles) Hero-Shot Pipeline

When a product hero shot needs true path-traced caustics, physical glass transmission, and rock-solid geometry consistency across cuts, render headless PNG sequences with Blender Cycles and composite crisp 2D typography on top in Remotion/FFmpeg:

1. **Geometry & Bevels:** Import glTF/OBJ or script procedural meshes via `bpy`; apply a `BEVEL` modifier (2–4 segments, width `0.015–0.04`) to every hard edge so strip lights wrap cleanly.
2. **Strip Area Lights:** Build 3–4 rectangular `AREA` lights matching the studio ratios: Key strip (`0.6 × 4.0 m`), Rim strip (`0.25 × 4.5 m`), Overhead diffuser, and weak Fill. Control floor hotspot glare by raising floor roughness (`0.35–0.55`) or angling the key light away from the camera reflection vector.
3. **Physical Glass & Metal:** On `Principled BSDF`, set `Transmission Weight = 1.0`, `IOR = 1.5`, `Roughness = 0.04–0.12` (confirm transmission bounces ≥ 8 in Cycles light paths so glass never renders opaque grey).
4. **Color Management & Denoising:** Set `view_transform = 'AgX'`, `look = 'AgX - Medium High Contrast'`, camera DoF `f/2.8` focused on an empty target null, `64–128 samples` with OpenImageDenoise enabled.
5. **Render & Composite:** Export 16-bit PNG frames (`RGBA` or opaque studio plates) and layer typography, grain, and beat-locked SFX in Remotion or FFmpeg.

## 5D. First-Person Low-Poly POV Narrative Rig (Roblox / VRChat Viral 3D Format)

For viral vertical 3D storytelling (first-person POV comedy, brand skits, gamified day-in-the-life shorts), switch from luxury product studio craft to a stylized, expressive low-poly POV rig:

- **Camera Rig (28-35 mm Wide POV):** Set camera at standing eye height (`1.62 m`) or seated eye height (`1.15 m`). Add continuous subtle idle breathing (`±0.012 m` Z at 0.35 Hz) when stationary, rhythmic walking head-bob (`±0.045 m` Z + `±1.2°` roll at 2.0 Hz) when moving, and fast expo-out snap-look rotations (`180-280 ms`) whenever the protagonist reacts to an NPC, looks down at hands, or spots an item.
- **Floating Spherical POV Hands:** Parent two detached spherical/pill hands (`radius 0.065-0.08 m`) to the camera rig in the lower foreground (`y = 0.38-0.52 m` forward, `x = ±0.22 m`). Animate them independently for typing, gesturing, catching falling items, or raising a 3D smartphone directly into the center of frame.
- **Stylized Low-Poly Characters:** Build expressive NPCs with smooth spherical heads, oversized googly-style eyes (white sclera + dark pupils that track the POV camera), and clean blocky/cylindrical torsos and limbs. Keep roughness matte-satin (`0.45-0.65`) so silhouettes pop cleanly under stylized lighting.
- **Stylized Night Neon Palette:** Pair deep purple/navy ambient sky (`#14102A` to `#1E1B3A`) with warm tungsten/amber practicals (desk lamps, streetlamps `#FFB86B`) and saturated cyan/magenta emissive accents (monitors, signs, glowing pickup props).
- **Diegetic 3D Smartphone:** Model a beveled phone mesh held by the floating POV hands with an emissive image-sequence/canvas screen texture so animated chat bubbles, "blocked" alerts, or low-battery shutdowns read clearly inside the 3D world before compositing 2D HUD overlays on top.

## 5F. Real-Time WebGL / GLSL Shader & Particle Showcase Effects

For high-contrast dark-canvas hero loops, SaaS launch reels, and Remotion `<ThreeCanvas>` scenes that kill flat CSS card slop, use these six signature GLSL / Three.js shader patterns:

| Effect Archetype | Core Implementation | Visual Payoff |
| --- | --- | --- |
| **ParticleGalaxy / ParticleSphere** | `THREE.Points` or `InstancedMesh` (8k-25k points) distributed along logarithmic spiral arms or Fibonacci sphere lat/lon rings, rotated on a tilted 28° axis with additive soft-disc sprite alpha | Crisp volumetric 3D depth with zero heavy mesh geometry |
| **ChromaticOrb (Liquid Metal)** | High-subdivision icosahedron displaced in vertex shader by 3D curl/simplex noise (`uTime`), shaded with iridescent thin-film Fresnel spectrum (cosine palette across view-normal dot product) | Organic mercury/rainbow fluid centerpiece for AI and creative brand reveals |
| **PixelDrift (Particle Text Dissolve)** | Sample crisp 2D canvas text pixels into a `BufferGeometry` point cloud; drive a sweeping directional wave (`uProgress`) that adds curl-noise velocity, upward drift, and size decay to trailing pixels | Iconic headline reveal or exit that blows away into glowing sand particles |
| **BlackHole (Accretion Ring)** | Raymarched or layered dual-ring GLSL shader with gravitational lensing distortion around a pitch-black event horizon and HDR orange/gold plasma noise (`intensity > 1.8` feeding selective Bloom) | Instant cinematic gravity focal point on pitch-black backgrounds |
| **LumenRise (Volumetric Underglow)** | Soft radial emissive gradient emitter positioned below a beveled `MeshTransmissionMaterial` frosted-glass card, creating natural light bleed across the glass edge | Replaces flat CSS `box-shadow` glow with physically plausible frosted refraction |
| **EntranceBloom / AxleBloom** | Radial array of 3D rounded cards or folded planes fanned around a central pivot with staggered spring `rotationY` + depth-sorted subtle rim highlights | Kinetic gallery/card reveal that feels spatial rather than a flat carousel |

**Deterministic Remotion Rule:** Drive every shader `uTime` uniform strictly from `frame / fps` (never `performance.now()` or `useFrame` delta) so multi-threaded headless Remotion renders stay 100% frame-accurate with zero flicker.

## 6. Step-by-Step 3D Execution Workflow

1. **Block Scale & Silhouette:** Model or import at real-world scale (meters/cm) and add chamfers/bevels to every hard edge before shading.
2. **Lock Camera & Focal Length First:** Set 50–85 mm (FOV 24°–39°) and animate the camera rig on a clean pivot before touching materials.
3. **Build Lighting in Clay Mode:** Apply a neutral matte grey material (`#808080`, roughness `0.5`) to verify Key/Fill/Rim separation and shadow shape.
4. **Assign Calibrated PBR Shaders:** Apply realistic metalness (0 or 0.9+), roughness (0.05–0.7), IOR, and studio HDRI reflections.
5. **Add Tone Mapping & Subtle Post:** Use AgX or ACES Filmic tone mapping so bright rim highlights roll off smoothly without harsh clipping; keep bloom selective and subtle (`≤ 0.5`).
6. **Composite 2D Overlays Last:** Layer crisp vector typography, UI callouts, and 1%–2% subtle film grain to eliminate 8-bit dark-gradient banding.


## 7. Render Engine & Export Settings Cheat Sheet

| Engine | Color Management | Sampling / Quality | Shadows & Reflections | Best Use Case |
| --- | --- | --- | --- | --- |
| **Blender Cycles** | `AgX` (Medium High Contrast) | Adaptive `0.02–0.04` noise + OpenImageDenoise, `64–256` samples | Path-traced glossy bounces `4–8`, transmission `8–12` | Photorealistic glass, brushed metal, luxury product ads |
| **Blender EEVEE** | `AgX` or `ACES` | `64` viewport/render samples, Raytracing ON | Soft shadows ON, Screen-Space Refraction ON for glass | Fast stylized 3D motion graphics, isometric explainers |
| **Three.js / R3F / Remotion** | `THREE.ACESFilmicToneMapping` | `antialias: true`, `dpr={[1, 2]}` | `Environment` with `Lightformer` panels + `ContactShadows` | Code-driven interactive/deterministic 60fps product videos |
| **Spline** | Filmic / Linear | WebGL high-DPI export or 4K PNG sequence | Area lights + subtle Studio HDRI + Matcap blend | Rapid interactive hero embeds and playful 3D UI |

## 8. Depth-of-Field & Focus-Pull Calibration

Shallow DOF sells miniature/macro luxury, but over-blurring hides product craft:
- **Hero Product Establishing Shot (50–85 mm):** Keep the entire front face of the product sharp (`f/3.5–f/4.5`); let only the far background studio elements soften.
- **Macro Bevel Sweep (85–135 mm):** Set `f/2.0–f/2.8` and rack focus smoothly across **600–900 ms** (`cubic-bezier(0.22, 1, 0.36, 1)`) from the leading corner to the brand emblem.
- **Focus Target Rig:** Always bind DOF `Focus Object` to an animated `Empty` rather than manually keyframing raw meter distances - this guarantees zero focus drift during camera orbits.

## 9. Multi-Pass 2D/3D Hybrid Compositing Checklist

When combining 3D renders with 2D vector motion graphics (After Effects / Remotion):
1. **Beauty Pass (RGBA PNG/EXR, 16-bit):** Clean product with transparent alpha (`Film → Transparent` in Blender).
2. **Shadow Catcher Pass:** Separate soft floor contact shadow so you can swap backdrop gradients or tint studio floors in 2D without re-rendering.
3. **Z-Depth / Mist Pass:** Drives subtle atmospheric haze or controlled 2D lens blur in post.
4. **Screen Replacement Corner-Pin / UV Pass:** Never bake UI text into a 3D mesh texture if copy might change; export 4-corner tracking nulls (or render live `<Html>` / CanvasTexture in R3F) so 2D UI stays razor-sharp at 4K.
5. **Subtle Post Polish:** Add `1%–2%` fine monochrome film grain and `≤ 0.5 px` chromatic aberration only at outer frame edges - never across readable text.
## Anti-patterns (Never Do)

- **Shipping `remotion-dev/template-three` Defaults:** Using `meshPhongMaterial`, a lone ambient + point light, `<ThreeCanvas linear>`, or a constant linear spin produces flat plastic demos.
- **8-Bit Post-Processing Buffers:** Leaving `EffectComposer` on `UnsignedByteType` creates dark-gradient banding and broken bloom; always use `THREE.HalfFloatType`.

- **Sharp 90° Unbeveled Edges:** Instantly betrays low-effort CG; always bevel so light wraps around edges.
- **Wide-Angle Distortion on Product Heroes:** Using 18–24 mm (`fov > 60°`) close to a phone or card warps its corners unattractively.
- **Noisy Multi-Axis Camera Wobble:** Animating X, Y, Z, pitch, yaw, and roll simultaneously makes viewers motion-sick. Lock camera to 1–2 deliberate axes per shot.
- **Flat Ambient Lighting / Missing Rim Light:** Dark products on dark backgrounds disappear without a dedicated back-edge strip light.
- **Cluttered HDRIs (Outdoor Parks/Streets):** Reflecting trees or parking lots onto a sleek hardware card breaks the studio illusion. Use clean softbox studio HDRIs.
- **Unreadable Tilted UI:** Tilting a screenshot 35° away from camera while expecting viewers to read 12px numbers fails both usability and craft.

## 5B. Blender 5.x Headless Automation, Geometry Nodes, Grease Pencil 3.0 & Previs Camera-Lock

When building 3D motion in Blender (headless Python `bpy` or live MCP via `mcp-for-blender` / `rust-blender-mcp`), apply these production patterns from top Blender agent pipelines:

### 1. Pre-Render 3D Camera-Frustum Margin Check (Zero Edge-Crop Surprises)
- Before launching a slow Cycles render, run a 1-second `bpy` sweep across every frame (`frame_start` to `frame_end`): project all 8 world-space bounding-box corners of the hero collection through `bpy_extras.object_utils.world_to_camera_view(scene, cam, corner)`.
- Assert every corner stays within `x in [0.05, 0.95]` and `y in [0.06, 0.94]` (leaving clean headline room on the designated side if typography shares the frame). If any frame violates the margin, auto-adjust camera focal length or dolly distance before rendering a single Cycles pixel.

### 2. Parametric Geometry Nodes Motion Rigs
- Prefer editable Geometry Nodes modifiers over destructive mesh baking for repeating arrays, particle fields, architectural slices, and motion-graphics cloners.
- Expose clean Group Inputs (`Seed`, `Density`, `Progress 0..1`, `Reveal_Offset`) so timing and density can be iterated in seconds without rebuilding geometry.

### 3. Grease Pencil 3.0 + Geometry Nodes (2.5D Hybrid Cel / Comic Craft)
- Combine 3D camera parallax and real shadow casting with hand-drawn 2D strokes using Blender's Grease Pencil 3.0 + Geometry Nodes pipeline (line-art modifiers driven by 3D meshes, custom tapered brush profiles, stepped 12 fps evaluation on character layers while keeping camera motion smooth at 24/30 fps).

### 4. Asset & Export Round-Trip Verification
- When exporting GLB/USD assets for React Three Fiber or web stages, always re-import the exported file into a clean Blender scene via script and verify triangle count, UV map presence, scale (meters), material slot count, and evaluated mesh parity at key animation frames.

### 5. Blender-to-AI-Video Previs Camera Lock
- For hybrid shots combining 3D camera precision with AI video textures (Seedance, Kling 2.5, Veo 3, Runway Gen-4.5), render a clean clay/EEVEE viewport previs pass plus a 16-bit depth pass (`Mist` / `Depth`) from Blender to drive camera motion and depth-consistent AI generation rather than relying on text-only camera prompts.

## Pre-Ship QA Checklist

- [ ] Every visible hard edge has a bevel that catches a specular highlight.
- [ ] Key, Fill, and Rim lights establish clear 3D form separation from the backdrop.
- [ ] Camera focal length matches shot intent (50–85 mm for hero reveals; no accidental wide-angle warping).
- [ ] PBR values are physically plausible (no `metalness: 0.5`, no `roughness: 0.0`, realistic glass IOR `~1.5`).
- [ ] Tone mapping (AgX / ACES Filmic) prevents blown-out white clipping and dark gradients show zero banding.
- [ ] Any 2D UI or text inside/over the 3D scene remains razor-sharp and legible for its full hold.
- [ ] WebGL scenes use `drei` strip `Lightformer`s, `ContactShadows`, `HalfFloatType` HDR `EffectComposer`, highlight-only `Bloom` (`threshold >= 1.0`), and `AgX` tone mapping (never `<ThreeCanvas linear>` or `meshPhongMaterial`).
- [ ] Hero object stays cleanly framed inside margins without accidental edge cropping (unless intentional macro).
- [ ] Blender 3D camera-frustum sweep passed across all frames (world_to_camera_view corners inside safe margin before final Cycles render).
- [ ] Procedural rigs expose editable Geometry Nodes inputs, and any exported GLB/USD asset passed a clean re-import verification check.
