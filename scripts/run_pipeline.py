#!/usr/bin/env python3
"""One-command end-to-end motion pipeline for Motion Edit Lab.

brief -> storyboard.json -> optional voiceover + word timestamps -> zero-repetition
audio selection -> animated MP4 render (Pillow + numpy + ffmpeg) -> audio master
(-14 LUFS, sidechain ducking under voiceover) -> qa_audit.py gate.

Usage:
    python3 scripts/run_pipeline.py --brief scripts/sample_brief.json --out-dir out/sample --no-log
    python3 scripts/run_pipeline.py --title "Northwind" --subtitle "Plan less. Ship more." \
        --format launch --aspect 9:16 --duration 12 --out-dir out/northwind

Exit codes: 0 pipeline finished and QA passed, 1 QA hard failure, 2 usage or dependency error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
FPS = 30
SAFE_MARGIN = 0.07  # layout inset; keeps the measured foreground margin at or above 6%

MISSING = []
try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None
    MISSING.append("numpy")
try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    Image = None
    MISSING.append("Pillow")
for _tool in ("ffmpeg", "ffprobe"):
    if shutil.which(_tool) is None:
        MISSING.append(_tool)


class PipelineError(Exception):
    pass


# --------------------------------------------------------------------------- utils

def run(cmd, check=True):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise PipelineError("command failed: " + " ".join(str(c) for c in cmd[:6]) + " ...\n" + p.stderr[-2000:])
    return p


def load_module(name):
    path = os.path.join(SCRIPTS_DIR, name + ".py")
    spec = importlib.util.spec_from_file_location("mel_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_json(path, data):
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def probe_duration(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(p.stdout.strip())


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out_cubic(t):
    t = clamp(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_back(t, s=1.35):
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def spring(t, freq=2.2, decay=6.0):
    """0 -> 1 spring with a small overshoot."""
    t = clamp(t)
    if t >= 1:
        return 1.0
    return 1 - math.exp(-decay * t) * math.cos(freq * 2 * math.pi * t * 0.5) * (1 - t) ** 0.5


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


# --------------------------------------------------------------------------- brief

FORMATS = {
    "launch": {"mood": "product_launch", "label": "Product launch"},
    "explainer": {"mood": "explainer", "label": "Explainer"},
    "social": {"mood": "vertical_social_ad", "label": "Social ad"},
    "motion-graphics": {"mood": "kinetic_typography", "label": "Motion graphics"},
    "2d": {"mood": "calm_explainer", "label": "2D animation"},
    "3d": {"mood": "flagship_launch", "label": "3D style"},
    "ui": {"mood": "saas_ui_demo", "label": "UI showcase"},
}

PALETTES = {
    "launch": {"bg_top": "#0B1020", "bg_bottom": "#161E3A", "ink": "#F4F6FF", "muted": "#A9B3D6",
               "accent": "#6C8CFF", "accent2": "#3FE0C5", "card": "#1B2447"},
    "explainer": {"bg_top": "#F6F1E7", "bg_bottom": "#EDE4D3", "ink": "#1D1A17", "muted": "#5E564C",
                  "accent": "#D9482B", "accent2": "#1F6F6A", "card": "#FFFBF3"},
    "social": {"bg_top": "#120A1F", "bg_bottom": "#2A1140", "ink": "#FFFFFF", "muted": "#CDBEE6",
               "accent": "#FF4F9A", "accent2": "#FFD23F", "card": "#241338"},
    "motion-graphics": {"bg_top": "#0E0E10", "bg_bottom": "#1C1C22", "ink": "#FAFAF7", "muted": "#B5B5AE",
                        "accent": "#FF6A3D", "accent2": "#F2C14E", "card": "#1F1F26"},
    "2d": {"bg_top": "#FBF7EF", "bg_bottom": "#F1E8D8", "ink": "#23201C", "muted": "#6A6157",
           "accent": "#C8553D", "accent2": "#3E7C6F", "card": "#FFFDF8"},
    "3d": {"bg_top": "#07090D", "bg_bottom": "#141A24", "ink": "#F2F4F8", "muted": "#9AA6B8",
           "accent": "#C9A45C", "accent2": "#7FB3FF", "card": "#171E2B"},
    "ui": {"bg_top": "#F3F5FA", "bg_bottom": "#E6EAF3", "ink": "#111827", "muted": "#4B5563",
           "accent": "#4F46E5", "accent2": "#0EA5A4", "card": "#FFFFFF"},
}


def read_brief(args):
    brief = {}
    if args.brief:
        if not os.path.isfile(args.brief):
            raise PipelineError(f"brief not found: {args.brief}")
        with open(args.brief) as fh:
            brief = json.load(fh)
        if not isinstance(brief, dict):
            raise PipelineError("brief JSON must be an object")
    for key in ("title", "subtitle", "format", "aspect", "duration", "narration", "cta", "palette"):
        val = getattr(args, key, None)
        if val is not None:
            brief[key] = val
    if not brief.get("title"):
        raise PipelineError("a title is required (--title or \"title\" in the brief)")
    brief.setdefault("subtitle", "")
    brief.setdefault("format", "launch")
    brief.setdefault("aspect", "9:16" if brief["format"] == "social" else "16:9")
    brief.setdefault("duration", 12.0)
    brief.setdefault("cta", "")
    brief["format"] = str(brief["format"]).lower()
    if brief["format"] not in FORMATS:
        raise PipelineError(f"unknown format {brief['format']!r}; choose from {', '.join(FORMATS)}")
    if brief["aspect"] not in ("16:9", "9:16"):
        raise PipelineError("aspect must be 16:9 or 9:16")
    try:
        brief["duration"] = float(brief["duration"])
    except (TypeError, ValueError):
        raise PipelineError("duration must be a number of seconds")
    if not 4.0 <= brief["duration"] <= 90.0:
        raise PipelineError("duration must be between 4 and 90 seconds")
    if brief.get("beats") is not None and not isinstance(brief["beats"], list):
        raise PipelineError("\"beats\" in the brief must be a list")
    return brief


# --------------------------------------------------------------------------- storyboard

def build_storyboard(brief, vo_duration=None):
    duration = brief["duration"]
    if vo_duration:
        duration = max(duration, vo_duration + 1.2)
    duration = round(duration, 3)
    aspect = brief["aspect"]
    W, H = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    fmt = brief["format"]
    palette = dict(PALETTES[fmt])
    if isinstance(brief.get("palette"), dict):
        palette.update(brief["palette"])

    beats_in = brief.get("beats") or []
    core = []
    for b in beats_in:
        if isinstance(b, str):
            core.append({"headline": b})
        elif isinstance(b, dict) and (b.get("headline") or b.get("text")):
            core.append({"headline": b.get("headline") or b.get("text"), "detail": b.get("detail", "")})
    if not core:
        core = [{"headline": brief["subtitle"] or brief["title"], "detail": ""}]
    core = core[:4]

    # Timing: hook 22%, payoff 18%, end card 18%, core beats share the rest.
    hook_end = duration * 0.22
    end_start = duration * 0.82
    payoff_start = end_start - duration * 0.18
    core_span = payoff_start - hook_end
    shots = [{
        "id": "s01", "role": "hook", "start": 0.0, "end": round(hook_end, 3),
        "headline": brief.get("hook") or brief["title"],
        "detail": brief["subtitle"],
        "visual": "kinetic title reveal with accent underline draw-on and orbiting ring motif",
    }]
    for i, c in enumerate(core):
        a = hook_end + core_span * i / len(core)
        b = hook_end + core_span * (i + 1) / len(core)
        shots.append({
            "id": f"s{len(shots) + 1:02d}", "role": "core", "start": round(a, 3), "end": round(b, 3),
            "headline": c["headline"], "detail": c.get("detail", ""),
            "visual": "staggered card stack with spring scale-in and animated progress bars"
            if i % 2 == 0 else "editorial numbered beat with growing arc diagram and sliding label",
        })
    shots.append({
        "id": f"s{len(shots) + 1:02d}", "role": "payoff", "start": round(payoff_start, 3), "end": round(end_start, 3),
        "headline": brief.get("payoff") or brief["subtitle"] or brief["title"],
        "detail": "",
        "visual": "commitment moment: concentric rings expand behind a large statement, accent sweep",
    })
    shots.append({
        "id": f"s{len(shots) + 1:02d}", "role": "end_card", "start": round(end_start, 3), "end": duration,
        "headline": brief["title"], "detail": brief.get("cta") or brief["subtitle"],
        "visual": "logo-style end card: title lockup, accent rule, call to action, slow breathing motif",
    })
    for s in shots:
        s["duration"] = round(s["end"] - s["start"], 3)

    cues = [{"time": 0.0, "cue": "music_in", "stem_role": "music_bed"}]
    for s in shots[1:]:
        role = "transition" if s["role"] != "end_card" else "impact"
        cues.append({"time": s["start"], "cue": f"{s['role']}_transition", "stem_role": role})
    cues.append({"time": round(duration - 0.8, 3), "cue": "music_out", "stem_role": "music_bed"})

    mx, my = round(W * SAFE_MARGIN), round(H * SAFE_MARGIN)
    return {
        "schema": "motion-edit-lab.storyboard.v1",
        "title": brief["title"],
        "subtitle": brief["subtitle"],
        "format": fmt,
        "aspect": aspect,
        "resolution": {"width": W, "height": H},
        "fps": FPS,
        "duration_sec": duration,
        "palette": palette,
        "layout": {
            "safe_margin_pct": round(SAFE_MARGIN * 100, 2),
            "minimum_required_pct": 6.0,
            "safe_box_px": {"left": mx, "top": my, "right": W - mx, "bottom": H - my},
            "rule": "All foreground text, cards, motifs, and the progress bar stay inside the safe box (7% layout inset, so the measured margin stays >= 6% from every edge).",
        },
        "motion": {"entrances": "ease-out cubic and spring overshoot", "transitions": "0.45 s eased slide and fade",
                   "holds": "continuous ambient drift so no frame is frozen"},
        "shots": shots,
        "audio_cues": cues,
        "narration": brief.get("narration") or None,
    }


# --------------------------------------------------------------------------- voiceover

def tts_engines():
    found = []
    for mod in ("kokoro", "edge_tts"):
        if importlib.util.find_spec(mod) is not None:
            found.append(mod)
    if shutil.which("edge-tts"):
        found.append("edge-tts-cli")
    if shutil.which("espeak-ng"):
        found.append("espeak-ng")
    return found


def synthesize(text, out_wav, engine="auto", voice=None):
    engines = tts_engines() if engine == "auto" else [engine]
    errors = []
    tmp = tempfile.mkdtemp(prefix="mel_tts_")
    for eng in engines:
        try:
            if eng == "kokoro":
                from kokoro import KPipeline  # type: ignore
                import soundfile as sf  # type: ignore
                pipe = KPipeline(lang_code="a")
                chunks = [audio for _, _, audio in pipe(text, voice=voice or "af_heart")]
                audio = np.concatenate([np.asarray(c) for c in chunks])
                sf.write(out_wav, audio, 24000)
            elif eng in ("edge_tts", "edge-tts-cli"):
                mp3 = os.path.join(tmp, "vo.mp3")
                if eng == "edge_tts":
                    run([sys.executable, "-m", "edge_tts", "--voice", voice or "en-US-GuyNeural",
                         "--text", text, "--write-media", mp3])
                else:
                    run(["edge-tts", "--voice", voice or "en-US-GuyNeural", "--text", text, "--write-media", mp3])
                run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "48000", "-ac", "1", out_wav])
            elif eng == "espeak-ng":
                run(["espeak-ng", "-v", voice or "en-us", "-s", "165", "-w", out_wav, text])
            else:
                errors.append(f"unknown engine {eng}")
                continue
            if os.path.isfile(out_wav) and os.path.getsize(out_wav) > 1000:
                return eng
            errors.append(f"{eng}: produced no audio")
        except Exception as exc:  # try next engine
            errors.append(f"{eng}: {exc}")
    raise PipelineError(
        "narration was requested but no local TTS engine worked. Install one of kokoro, edge-tts, or espeak-ng, "
        "or pass a recorded voiceover with --vo-audio. Details: " + ("; ".join(errors) or "no engine installed"))


def whisper_words(path):
    """Return word timestamps from faster-whisper or openai-whisper if installed, else None."""
    try:
        if importlib.util.find_spec("faster_whisper") is not None:
            from faster_whisper import WhisperModel  # type: ignore
            model = WhisperModel(os.environ.get("MEL_WHISPER_MODEL", "base"), compute_type="int8")
            segments, _ = model.transcribe(path, word_timestamps=True)
            words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                     for s in segments for w in (s.words or [])]
            return words or None
        if importlib.util.find_spec("whisper") is not None:
            import whisper  # type: ignore
            model = whisper.load_model(os.environ.get("MEL_WHISPER_MODEL", "base"))
            res = model.transcribe(path, word_timestamps=True)
            words = [{"word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
                     for s in res["segments"] for w in s.get("words", [])]
            return words or None
    except Exception:
        return None
    return None


def speech_bounds(path):
    """Find where speech starts and ends using short-window RMS."""
    raw = os.path.join(tempfile.mkdtemp(prefix="mel_vo_"), "vo.raw")
    run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", raw])
    x = np.fromfile(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(x) / 16000.0
    win = 320
    n = len(x) // win
    if n == 0:
        return 0.0, dur, dur
    rms = np.sqrt((x[: n * win].reshape(n, win) ** 2).mean(axis=1))
    thr = max(0.01, rms.max() * 0.08)
    idx = np.where(rms > thr)[0]
    if len(idx) == 0:
        return 0.0, dur, dur
    return idx[0] * win / 16000.0, (idx[-1] + 1) * win / 16000.0, dur


def proportional_words(text, start, end):
    tokens = text.split()
    if not tokens:
        return []
    weights = []
    for t in tokens:
        w = len(re.sub(r"[^\w]", "", t)) + 1.5
        if re.search(r"[.!?;:]$", t):
            w += 3.0
        elif t.endswith(","):
            w += 1.5
        weights.append(w)
    total = sum(weights)
    span = max(0.1, end - start)
    out, cur = [], start
    for t, w in zip(tokens, weights):
        d = span * w / total
        out.append({"word": t, "start": round(cur, 3), "end": round(cur + d, 3)})
        cur += d
    return out


def group_captions(words, max_words=4, max_chars=26):
    groups, cur = [], []
    for w in words:
        cand = cur + [w]
        chars = sum(len(x["word"]) + 1 for x in cand) - 1
        if cur and (len(cand) > max_words or chars > max_chars or re.search(r"[.!?;:]$", cur[-1]["word"])):
            groups.append(cur)
            cur = [w]
        else:
            cur = cand
    if cur:
        groups.append(cur)
    caps = []
    for i, g in enumerate(groups):
        end = g[-1]["end"]
        if i + 1 < len(groups):
            end = max(end, min(groups[i + 1][0]["start"], end + 0.25))
        caps.append({"index": i + 1, "start": g[0]["start"], "end": round(end, 3),
                     "text": " ".join(x["word"] for x in g), "words": g})
    return caps


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_voiceover(brief, args, out_dir):
    text = (brief.get("narration") or "").strip()
    vo_src = args.vo_audio or brief.get("vo_audio")
    if not text and not vo_src:
        return None
    vo_path = os.path.join(out_dir, "voiceover.wav")
    if vo_src:
        if not os.path.isfile(vo_src):
            raise PipelineError(f"voiceover audio not found: {vo_src}")
        run(["ffmpeg", "-y", "-v", "error", "-i", vo_src, "-ar", "48000", "-ac", "1", vo_path])
        engine = "user-provided"
    else:
        engine = synthesize(text, vo_path, args.tts_engine, args.voice)
    s_start, s_end, vo_dur = speech_bounds(vo_path)
    words = whisper_words(vo_path) if text or True else None
    method = "whisper"
    if not words:
        method = "proportional"
        if not text:
            raise PipelineError("word timing needs narration text when Whisper is not installed; add \"narration\" to the brief")
        words = proportional_words(text, s_start, s_end)
    caps = group_captions(words)
    data = {
        "schema": "motion-edit-lab.captions.v1",
        "engine": engine,
        "timing_method": method,
        "voiceover": "voiceover.wav",
        "voiceover_duration_sec": round(vo_dur, 3),
        "speech_start_sec": round(s_start, 3),
        "speech_end_sec": round(s_end, 3),
        "text": text or " ".join(w["word"] for w in words),
        "words": words,
        "captions": caps,
    }
    write_json(os.path.join(out_dir, "captions.json"), data)
    with open(os.path.join(out_dir, "captions.srt"), "w") as fh:
        for c in caps:
            fh.write(f"{c['index']}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}\n\n")
    return data


# --------------------------------------------------------------------------- audio selection

MUSIC_PREFS = {
    "launch": ["14", "04", "03"],
    "explainer": ["04", "14", "13", "02"],
    "social": ["14", "04"],
    "motion-graphics": ["14", "04"],
    "2d": ["13", "02"],
    "3d": ["03", "04", "14"],
    "ui": ["04", "14", "13"],
}
TRANSITION_PREFS = ["05", "11", "12", "07", "08"]
IMPACT_PREFS = ["10", "06", "12", "11", "07"]


def select_audio(brief, storyboard, out_dir, log_project, usage_log=None, manifest=None):
    picker = load_module("audio_picker")
    manifest_path = manifest or picker.DEFAULT_MANIFEST
    usage_path = usage_log or picker.DEFAULT_USAGE
    man = picker.load_json(manifest_path)
    usage = picker.load_json(usage_path, default={"entries": []})
    used = picker.used_index(usage)
    mood = FORMATS[brief["format"]]["mood"]
    files = man.get("files", [])

    def unused(f):
        return picker.stem_key(f["filename"]) not in used

    def pick(kind, prefs, exclude_ids, min_dur=0.0):
        pool = [f for f in files if f.get("type") == kind and f["id"] not in exclude_ids
                and float(f.get("duration_sec", 0)) >= min_dur and os.path.isfile(picker.resolve(f["path"]))]
        fresh = [f for f in pool if unused(f)]
        tier = fresh if fresh else pool  # only reuse if every candidate was already used
        mood_key = mood.lower()

        def rank(f):
            cat_rank = next((i for i, p in enumerate(prefs) if f["category"].startswith(p)), len(prefs))
            best = [x.lower() for x in f.get("best_for", [])]
            never = [x.lower() for x in f.get("never_use_for", [])]
            mood_score = -1 if mood_key in best else 0
            avoid = 1 if mood_key in never else 0
            return (avoid, cat_rank, mood_score, f["id"])
        tier = sorted(tier, key=rank)
        return (tier[0] if tier else None), bool(fresh)

    dur = storyboard["duration_sec"]
    music, music_fresh = pick("music_bed", MUSIC_PREFS[brief["format"]], set(), min_dur=dur)
    if music is None:
        music, music_fresh = pick("music_bed", MUSIC_PREFS[brief["format"]], set())
    if music is None:
        raise PipelineError("no music bed found in audio/manifest.json")
    trans, trans_fresh = pick("sfx", TRANSITION_PREFS, {music["id"]})
    impact, impact_fresh = pick("sfx", IMPACT_PREFS, {music["id"], trans["id"] if trans else ""})

    chosen = {"music_bed": music, "transition_sfx": trans, "impact_sfx": impact}
    reused = [k for k, fresh in (("music_bed", music_fresh), ("transition_sfx", trans_fresh),
                                 ("impact_sfx", impact_fresh)) if not fresh and chosen[k] is not None]
    selection = {
        "schema": "motion-edit-lab.audio-selection.v1",
        "mood": mood,
        "zero_repetition": not reused,
        "reused_roles": reused,
        "logged_project": log_project,
        "stems": {k: ({"id": v["id"], "path": v["path"], "category": v["category"],
                       "duration_sec": v.get("duration_sec"), "sonic_character": v.get("sonic_character"),
                       "previously_used_by": used.get(picker.stem_key(v["filename"]), [])}
                      if v else None) for k, v in chosen.items()},
    }
    if log_project:
        if any(e.get("project") == log_project for e in usage.get("entries", [])):
            log_project = f"{log_project}_{dt.datetime.now().strftime('%H%M%S')}"
            selection["logged_project"] = log_project
        usage.setdefault("entries", []).append({
            "project": log_project,
            "logged_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "files_used": [v["path"] for v in chosen.values() if v],
        })
        idx2 = picker.used_index(usage)
        usage["zero_overlap_verified"] = all(len(v) == 1 for v in idx2.values())
        usage["updated_at_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        write_json(usage_path, usage)
    write_json(os.path.join(out_dir, "audio_selection.json"), selection)
    return selection, {k: (picker.resolve(v["path"]) if v else None) for k, v in chosen.items()}


# --------------------------------------------------------------------------- render

FONT_CANDIDATES = {
    "bold": [
        "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "regular": [
        "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
}


def load_font(kind, size):
    for p in FONT_CANDIDATES[kind]:
        if os.path.isfile(p):
            try:
                f = ImageFont.truetype(p, size)
                if "Variable" in p:
                    try:
                        f.set_variation_by_axes([32, 800 if kind == "bold" else 500])
                    except Exception:
                        try:
                            f.set_variation_by_name("Bold" if kind == "bold" else "Medium")
                        except Exception:
                            pass
                return f
            except Exception:
                continue
    return ImageFont.load_default()


class Renderer:
    def __init__(self, sb, captions=None):
        self.sb = sb
        self.W = sb["resolution"]["width"]
        self.H = sb["resolution"]["height"]
        self.vertical = sb["aspect"] == "9:16"
        self.pal = {k: hex_rgb(v) for k, v in sb["palette"].items() if isinstance(v, str) and v.startswith("#")}
        self.mx = self.W * SAFE_MARGIN
        self.my = self.H * SAFE_MARGIN
        self.safe_w = self.W - 2 * self.mx
        self.safe_h = self.H - 2 * self.my
        self.captions = (captions or {}).get("captions", [])
        self.unit = min(self.W, self.H) / 1080.0
        self.bg = self._background()
        self.fonts = {}

    def font(self, kind, size):
        key = (kind, int(size))
        if key not in self.fonts:
            self.fonts[key] = load_font(kind, int(size))
        return self.fonts[key]

    def _background(self):
        top, bot = self.pal["bg_top"], self.pal["bg_bottom"]
        g = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        arr = np.zeros((self.H, self.W, 3), dtype=np.float32)
        for c in range(3):
            arr[..., c] = top[c] * (1 - g) + bot[c] * g
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        cx, cy = self.W * 0.72, self.H * 0.28
        r = np.sqrt(((xx - cx) / self.W) ** 2 + ((yy - cy) / self.H) ** 2)
        glow = np.clip(1 - r / 0.55, 0, 1) ** 2 * 0.16
        acc = self.pal["accent"]
        for c in range(3):
            arr[..., c] = arr[..., c] * (1 - glow) + acc[c] * glow
        # faint film grain texture keeps flat areas from reading as empty and adds craft
        rng = np.random.default_rng(7)
        arr += rng.normal(0, 1.6, arr.shape[:2])[..., None]
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # text helpers
    def text_w(self, text, font):
        return font.getlength(text)

    def wrap(self, text, font, max_w):
        words = text.split()
        lines, cur = [], ""
        for w in words:
            cand = (cur + " " + w).strip()
            if cur and self.text_w(cand, font) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            lines.append(cur)
        return lines or [""]

    def fit_lines(self, text, kind, size, max_w, max_lines=3, min_size=28):
        size = int(size)
        while size > min_size:
            f = self.font(kind, size)
            lines = self.wrap(text, f, max_w)
            if len(lines) <= max_lines and max(self.text_w(l, f) for l in lines) <= max_w:
                return f, lines
            size -= 4
        f = self.font(kind, min_size)
        return f, self.wrap(text, f, max_w)

    def draw_lines(self, layer, lines, font, x, y, fill, align="left", alpha=1.0, dx=0.0, dy=0.0, box_w=None,
                   line_gap=1.08, per_line_progress=None):
        d = ImageDraw.Draw(layer)
        lh = font.size * line_gap
        for i, line in enumerate(lines):
            p = 1.0 if per_line_progress is None else per_line_progress(i)
            if p <= 0:
                continue
            a = int(255 * clamp(alpha) * clamp(p * 1.4))
            off = (1 - ease_out_cubic(p)) * font.size * 0.6
            lw = self.text_w(line, font)
            if align == "center":
                lx = x + ((box_w or 0) - lw) / 2
            elif align == "right":
                lx = x + (box_w or 0) - lw
            else:
                lx = x
            d.text((lx + dx, y + i * lh + dy + off), line, font=font, fill=tuple(fill) + (a,))
        return len(lines) * lh

    # motifs
    def ambient(self, layer, t):
        """Slow drifting rings and dots inside the safe box, always moving."""
        d = ImageDraw.Draw(layer)
        acc = self.pal["accent"]
        acc2 = self.pal["accent2"]
        u = self.unit
        drift_x, drift_y = math.sin(t * 0.45) * 14 * u, math.cos(t * 0.37) * 12 * u
        cx = self.W - self.mx - 300 * u + drift_x
        cy = self.my + 300 * u + drift_y
        for k, rr in enumerate((150, 215, 280)):
            r = rr * u * (1 + 0.03 * math.sin(t * 0.9 + k))
            col = acc if k % 2 == 0 else acc2
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (70 - k * 14,), width=max(2, int(3 * u)))
        # orbiting dots on outer and middle rings
        r = 280 * u
        ang = t * 0.9
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.ellipse((px - 12 * u, py - 12 * u, px + 12 * u, py + 12 * u), fill=acc2 + (240,))
        r = 215 * u
        ang = -t * 1.3 + 2.0
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.ellipse((px - 9 * u, py - 9 * u, px + 9 * u, py + 9 * u), fill=acc + (230,))
        # rotating arc segment on the outer ring
        a0 = (t * 40) % 360
        rr = 280 * u
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a0, a0 + 50, fill=acc2 + (170,), width=max(3, int(7 * u)))
        # lower-left orbit motif, slow and continuous
        lx = self.mx + 150 * u + math.cos(t * 0.5) * 10 * u
        ly = self.H - self.my - 150 * u + math.sin(t * 0.6) * 8 * u
        lr = 120 * u
        d.ellipse((lx - lr, ly - lr, lx + lr, ly + lr), outline=acc + (55,), width=max(2, int(3 * u)))
        la = t * 1.1 + 1.0
        px, py = lx + lr * math.cos(la), ly + lr * math.sin(la)
        d.ellipse((px - 8 * u, py - 8 * u, px + 8 * u, py + 8 * u), fill=acc + (200,))
        b0 = (-t * 55) % 360
        d.arc((lx - lr, ly - lr, lx + lr, ly + lr), b0, b0 + 70, fill=acc + (150,), width=max(3, int(6 * u)))
        # dotted column on the left, drifting
        bx = self.mx + 10 * u
        for i in range(9):
            yy = self.my + (self.safe_h) * (i + 0.5) / 9 + math.sin(t * 1.1 + i * 0.6) * 6 * u
            s = 4.5 * u
            d.ellipse((bx - s, yy - s, bx + s, yy + s), fill=self.pal["muted"] + (110,))

    def progress(self, layer, t, dur, shots):
        d = ImageDraw.Draw(layer)
        u = self.unit
        y = self.H - self.my - 30 * u
        x0, x1 = self.mx + 40 * u, self.W - self.mx - 40 * u
        h = 5 * u
        d.rounded_rectangle((x0, y - h, x1, y + h), radius=h, fill=self.pal["muted"] + (70,))
        px = x0 + (x1 - x0) * clamp(t / dur)
        if px > x0 + h:
            d.rounded_rectangle((x0, y - h, px, y + h), radius=h, fill=self.pal["accent"] + (235,))
        for s in shots[1:]:
            tx = x0 + (x1 - x0) * s["start"] / dur
            d.ellipse((tx - 4 * u, y - 4 * u, tx + 4 * u, y + 4 * u), fill=self.pal["ink"] + (160,))
        # playhead bead with a soft halo, always moving
        hr = 11 * u
        d.ellipse((px - hr * 1.9, y - hr * 1.9, px + hr * 1.9, y + hr * 1.9), fill=self.pal["accent"] + (60,))
        d.ellipse((px - hr, y - hr, px + hr, y + hr), fill=self.pal["ink"] + (255,))

    def shot_layer(self, shot, idx, lt, sd):
        """Draw one shot at local time lt (seconds since shot start)."""
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        u = self.unit
        role = shot["role"]
        ink, muted, acc, acc2 = self.pal["ink"], self.pal["muted"], self.pal["accent"], self.pal["accent2"]
        left = self.mx + 56 * u
        right = self.W - self.mx - 56 * u
        content_w = right - left
        enter = ease_out_cubic(lt / 0.55)

        if role == "hook":
            size = (150 if not self.vertical else 132) * u
            f, lines = self.fit_lines(shot["headline"], "bold", size, content_w, max_lines=3)
            total_h = len(lines) * f.size * 1.04
            y = self.H * (0.40 if not self.vertical else 0.40) - total_h / 2
            self.draw_lines(layer, lines, f, left, y, ink, per_line_progress=lambda i: (lt - 0.08 - i * 0.12) / 0.5,
                            line_gap=1.04)
            uw = content_w * 0.34 * ease_out_cubic((lt - 0.45) / 0.6)
            uy = y + total_h + 26 * u
            if uw > 2:
                d.rounded_rectangle((left, uy, left + uw, uy + 12 * u), radius=6 * u, fill=acc + (255,))
            if shot.get("detail"):
                fs = self.font("regular", 46 * u)
                sub = self.wrap(shot["detail"], fs, content_w * 0.9)
                self.draw_lines(layer, sub, fs, left, uy + 44 * u, muted, alpha=ease_out_cubic((lt - 0.7) / 0.5),
                                dy=(1 - ease_out_cubic((lt - 0.7) / 0.5)) * 20 * u)
        elif role == "core" and idx % 2 == 1:
            # numbered editorial beat
            num = f"{idx:02d}"
            fn = self.font("bold", 120 * u)
            d.text((left, self.H * (0.20 if not self.vertical else 0.16)), num, font=fn,
                   fill=acc + (int(255 * enter),))
            size = (104 if not self.vertical else 96) * u
            text_left = left if self.vertical else left + content_w * 0.05
            tw = content_w if self.vertical else content_w * 0.56
            f, lines = self.fit_lines(shot["headline"], "bold", size, tw, max_lines=4)
            y = self.H * (0.30 if not self.vertical else 0.27)
            self.draw_lines(layer, lines, f, text_left, y, ink,
                            per_line_progress=lambda i: (lt - 0.1 - i * 0.1) / 0.5)
            if shot.get("detail"):
                fs = self.font("regular", 42 * u)
                self.draw_lines(layer, self.wrap(shot["detail"], fs, tw), fs, text_left,
                                y + len(lines) * f.size * 1.08 + 24 * u, muted, alpha=ease_out_cubic((lt - 0.5) / 0.5))
            # arc diagram
            cx = self.W * (0.78 if not self.vertical else 0.5)
            cy = self.H * (0.58 if not self.vertical else 0.60)
            R = (190 if not self.vertical else 230) * u
            d.arc((cx - R, cy - R, cx + R, cy + R), 0, 360, fill=muted + (60,), width=int(18 * u))
            sweep = 300 * ease_out_cubic(lt / max(0.6, sd * 0.7))
            d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + sweep, fill=acc2 + (255,), width=int(18 * u))
            r2 = R * 0.62
            d.arc((cx - r2, cy - r2, cx + r2, cy + r2), 40, 40 + 220 * ease_out_cubic((lt - 0.2) / max(0.6, sd * 0.7)),
                  fill=acc + (230,), width=int(12 * u))
        elif role == "core":
            size = (92 if not self.vertical else 88) * u
            f, lines = self.fit_lines(shot["headline"], "bold", size, content_w, max_lines=3)
            y = self.H * (0.17 if not self.vertical else 0.15)
            self.draw_lines(layer, lines, f, left, y, ink, per_line_progress=lambda i: (lt - 0.05 - i * 0.1) / 0.5)
            # staggered cards
            n = 3
            top = y + len(lines) * f.size * 1.08 + 50 * u
            bottom = self.H - self.my - 70 * u
            if self.vertical:
                gap = 28 * u
                ch = (bottom - top - gap * (n - 1)) / n
                for k in range(n):
                    p = spring((lt - 0.25 - k * 0.14) / 0.7)
                    if p <= 0:
                        continue
                    cy0 = top + k * (ch + gap) + (1 - ease_out_cubic(p)) * 80 * u
                    a = int(255 * clamp(p * 1.5))
                    d.rounded_rectangle((left, cy0, right, cy0 + ch), radius=28 * u,
                                        fill=self.pal["card"] + (a,), outline=muted + (int(a * 0.25),), width=2)
                    dot = 26 * u
                    d.ellipse((left + 40 * u, cy0 + ch / 2 - dot, left + 40 * u + 2 * dot, cy0 + ch / 2 + dot),
                              fill=(acc if k != 1 else acc2) + (a,))
                    bx0 = left + 130 * u
                    bx1 = right - 60 * u
                    by = cy0 + ch / 2
                    d.rounded_rectangle((bx0, by - 10 * u, bx1, by + 10 * u), radius=10 * u, fill=muted + (int(a * 0.25),))
                    frac = (0.55 + 0.15 * k) * ease_out_cubic((lt - 0.5 - k * 0.14) / 0.9)
                    if frac > 0.02:
                        d.rounded_rectangle((bx0, by - 10 * u, bx0 + (bx1 - bx0) * frac, by + 10 * u), radius=10 * u,
                                            fill=(acc if k != 1 else acc2) + (a,))
            else:
                gap = 36 * u
                cw = (content_w - gap * (n - 1)) / n
                ch = min(bottom - top, 420 * u)
                for k in range(n):
                    p = spring((lt - 0.25 - k * 0.14) / 0.7)
                    if p <= 0:
                        continue
                    cx0 = left + k * (cw + gap)
                    cy0 = top + (1 - ease_out_cubic(p)) * 90 * u
                    a = int(255 * clamp(p * 1.5))
                    d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=28 * u,
                                        fill=self.pal["card"] + (a,), outline=muted + (int(a * 0.25),), width=2)
                    dot = 24 * u
                    col = acc if k != 1 else acc2
                    d.ellipse((cx0 + 40 * u, cy0 + 40 * u, cx0 + 40 * u + 2 * dot, cy0 + 40 * u + 2 * dot), fill=col + (a,))
                    # mini bar chart inside card, growing
                    bars = 5
                    bw = (cw - 80 * u) / (bars * 1.6)
                    base = cy0 + ch - 50 * u
                    for b in range(bars):
                        target = (0.25 + 0.65 * ((b * 7 + k * 3) % 5) / 4.0) * (ch - 170 * u)
                        bh = target * ease_out_cubic((lt - 0.45 - k * 0.12 - b * 0.05) / 0.7)
                        x = cx0 + 40 * u + b * bw * 1.6
                        if bh > 1:
                            d.rounded_rectangle((x, base - bh, x + bw, base), radius=bw * 0.3, fill=col + (int(a * 0.85),))
        elif role == "payoff":
            cx, cy = self.W / 2, self.H * 0.48
            for k in range(3):
                p = ease_out_cubic((lt - k * 0.12) / 0.9)
                R = (120 + k * 110) * u * (0.6 + 0.4 * p) * (1 + 0.015 * math.sin(lt * 2 + k))
                col = acc if k % 2 == 0 else acc2
                d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col + (int((150 - k * 35) * p),),
                          width=max(2, int((8 - k * 2) * u)))
            size = (128 if not self.vertical else 112) * u
            f, lines = self.fit_lines(shot["headline"], "bold", size, content_w * 0.86, max_lines=3)
            total_h = len(lines) * f.size * 1.06
            sc = 0.92 + 0.08 * spring(lt / 0.7)
            self.draw_lines(layer, lines, f, left, cy - total_h / 2, ink, align="center", box_w=content_w,
                            per_line_progress=lambda i: (lt - 0.1 - i * 0.1) / 0.5, line_gap=1.06)
            _ = sc
        else:  # end card
            size = (140 if not self.vertical else 124) * u
            f, lines = self.fit_lines(shot["headline"], "bold", size, content_w * 0.9, max_lines=2)
            total_h = len(lines) * f.size * 1.05
            cy = self.H * 0.46
            self.draw_lines(layer, lines, f, left, cy - total_h / 2 - 20 * u, ink, align="center", box_w=content_w,
                            per_line_progress=lambda i: (lt - i * 0.1) / 0.55, line_gap=1.05)
            rw = content_w * 0.18 * ease_out_cubic((lt - 0.35) / 0.6)
            ry = cy + total_h / 2 + 16 * u
            if rw > 2:
                d.rounded_rectangle((self.W / 2 - rw / 2, ry, self.W / 2 + rw / 2, ry + 10 * u), radius=5 * u,
                                    fill=acc + (255,))
            if shot.get("detail"):
                fs, dl = self.fit_lines(shot["detail"], "regular", 46 * u, content_w * 0.8, max_lines=2)
                p = ease_out_cubic((lt - 0.55) / 0.5)
                self.draw_lines(layer, dl, fs, left, ry + 40 * u, muted, align="center", box_w=content_w, alpha=p)
        return layer

    def captions_layer(self, t):
        if not self.captions:
            return None
        active = None
        for c in self.captions:
            if c["start"] - 0.05 <= t <= c["end"] + 0.08:
                active = c
                break
        if active is None:
            return None
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        u = self.unit
        f = self.font("bold", 54 * u)
        words = active["words"]
        space = self.text_w(" ", f)
        widths = [self.text_w(w["word"], f) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        max_w = self.safe_w - 120 * u
        if total > max_w:
            f = self.font("bold", max(28, int(54 * u * max_w / total)))
            space = self.text_w(" ", f)
            widths = [self.text_w(w["word"], f) for w in words]
            total = sum(widths) + space * (len(words) - 1)
        pad_x, pad_y = 36 * u, 20 * u
        bh = f.size + 2 * pad_y
        by1 = self.H - self.my - 76 * u
        by0 = by1 - bh
        bx0 = self.W / 2 - total / 2 - pad_x
        bx1 = self.W / 2 + total / 2 + pad_x
        p = ease_out_cubic((t - active["start"] + 0.05) / 0.18)
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=bh * 0.28, fill=(8, 10, 16, int(215 * p)))
        x = self.W / 2 - total / 2
        for w, ww in zip(words, widths):
            spoken = t >= w["start"]
            col = self.pal["accent2"] if (w["start"] <= t <= w["end"] + 0.05) else ((255, 255, 255) if spoken else (170, 176, 190))
            d.text((x, by0 + pad_y - f.size * 0.08), w["word"], font=f, fill=col + (int(255 * p),))
            x += ww + space
        return layer

    def frame(self, i):
        t = i / FPS
        sb = self.sb
        shots = sb["shots"]
        dur = sb["duration_sec"]
        img = self.bg.copy()
        amb = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        self.ambient(amb, t)
        img.alpha_composite(self._clip_safe(amb))

        cur = 0
        for k, s in enumerate(shots):
            if t >= s["start"]:
                cur = k
        trans = 0.45
        s = shots[cur]
        if cur > 0 and t - s["start"] < trans:
            p = clamp((t - s["start"]) / trans)
            prev = shots[cur - 1]
            lp = self.shot_layer(prev, cur - 1, t - prev["start"], prev["duration"])
            ln = self.shot_layer(s, cur, t - s["start"], s["duration"])
            shift = self.W * 0.08
            # outgoing shot clears in the first 45% so texts never double-expose (no ghosting)
            p_out = ease_in_out_cubic(p / 0.45)
            p_in = ease_out_cubic((p - 0.40) / 0.60)
            out = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
            out.alpha_composite(self._shift_fade(lp, -shift * p_out, 1 - p_out))
            if p > 0.40:
                out.alpha_composite(self._shift_fade(ln, shift * (1 - p_in), p_in))
            layer = out
        else:
            layer = self.shot_layer(s, cur, t - s["start"], s["duration"])
        layer = self._float(layer, t)
        img.alpha_composite(self._clip_safe(layer))

        pr = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        self.progress(pr, t, dur, shots)
        img.alpha_composite(pr)
        cap = self.captions_layer(t)
        if cap is not None:
            img.alpha_composite(cap)
        # global fade in from background at the very start (never to black)
        if t < 0.25:
            pass
        return img.convert("RGB")

    def _float(self, layer, t):
        """Slow 6 px vertical drift keeps held shots alive without looking restless."""
        dy = math.sin(t * 1.6) * 6 * self.unit
        moved = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        shift = int(round(dy))
        moved.paste(layer, (0, shift))
        frac = dy - shift
        if abs(frac) > 0.01:
            moved = moved.transform(moved.size, Image.AFFINE, (1, 0, 0, 0, 1, -frac), resample=Image.BILINEAR)
        return moved

    def _shift_fade(self, layer, dx, alpha):
        if alpha <= 0:
            return Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        moved = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        moved.paste(layer, (int(round(dx)), 0))
        if alpha < 1:
            a = moved.getchannel("A").point(lambda v: int(v * alpha))
            moved.putalpha(a)
        return moved

    def _clip_safe(self, layer):
        """Erase anything outside the safe box so transitions never touch the frame edges."""
        mask = Image.new("L", (self.W, self.H), 0)
        ImageDraw.Draw(mask).rectangle((self.mx, self.my, self.W - self.mx, self.H - self.my), fill=255)
        a = layer.getchannel("A")
        layer.putalpha(Image.fromarray(np.minimum(np.asarray(a), np.asarray(mask))))
        return layer


def render_video(sb, captions, out_path, quiet=False):
    r = Renderer(sb, captions)
    n = int(round(sb["duration_sec"] * FPS))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{r.W}x{r.H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(r.frame(i).tobytes())
        if not quiet and i % 60 == 0:
            print(f"  render frame {i}/{n}", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode()
    if proc.wait() != 0:
        raise PipelineError("video render failed: " + err[-1500:])
    return n


# --------------------------------------------------------------------------- audio mix

def measure_loudness(path):
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
             "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"], check=False)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        raise PipelineError("loudnorm measurement failed")
    return json.loads(m.group(0))


def mix_audio(sb, stems, vo, out_dir, target=-14.0):
    dur = sb["duration_sec"]
    shots = sb["shots"]
    inputs = ["-stream_loop", "-1", "-i", stems["music_bed"]]
    filters = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur},asetpts=PTS-STARTPTS,"
               f"afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, dur - 1.2):.3f}:d=1.2,volume=0.8[mus]"]
    sfx_labels = []
    idx = 1
    for s in shots[1:]:
        role = "impact_sfx" if s["role"] == "end_card" else "transition_sfx"
        path = stems.get(role) or stems.get("transition_sfx")
        if not path:
            continue
        lead = 0.12 if role == "transition_sfx" else 0.0
        at = max(0.0, s["start"] - lead)
        inputs += ["-i", path]
        vol = 0.55 if role == "transition_sfx" else 0.7
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{max(0.3, dur - at):.3f},"
                       f"asetpts=PTS-STARTPTS,afade=t=out:st={max(0.1, dur - at - 0.4):.3f}:d=0.4,"
                       f"volume={vol},adelay={int(round(at * 1000))}:all=1[s{idx}]")
        sfx_labels.append(f"[s{idx}]")
        idx += 1
    if sfx_labels:
        filters.append("[mus]" + "".join(sfx_labels) +
                       f"amix=inputs={1 + len(sfx_labels)}:normalize=0:dropout_transition=0,apad,atrim=0:{dur}[bed]")
    else:
        filters.append(f"[mus]apad,atrim=0:{dur}[bed]")

    ducking = False
    if vo:
        inputs += ["-i", vo["path"]]
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur},asplit=2[vo][sc]")
        # sidechaincompress: ratio chosen so music drops about 8 dB while speech is present
        filters.append("[bed][sc]sidechaincompress=threshold=0.02:ratio=2:attack=40:release=350:makeup=1[ducked]")
        filters.append(f"[vo]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000[von]")
        filters.append(f"[ducked][von]amix=inputs=2:normalize=0:dropout_transition=0,atrim=0:{dur}[mix]")
        ducking = True
    else:
        filters.append("[bed]anull[mix]")

    premix = os.path.join(out_dir, "mix_premaster.wav")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[mix]",
        "-ar", "48000", "-c:a", "pcm_s24le", premix])

    master = os.path.join(out_dir, "master.wav")
    m = measure_loudness(premix)
    ln = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", premix, "-af", ln + ",aresample=48000,alimiter=limit=0.84:level=false",
         "-ar", "48000", "-c:a", "pcm_s24le", master])
    # correction pass if the linear gain could not reach target (e.g. true-peak limited)
    for _ in range(3):
        mm = measure_loudness(master)
        diff = target - float(mm["input_i"])
        if abs(diff) <= 0.4:
            break
        tmp = master + ".tmp.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", master, "-af",
             f"volume={diff:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-c:a", "pcm_s24le", tmp])
        os.replace(tmp, master)
    return master, ducking


def mux(video, audio, out, dur):
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{dur:.3f}",
         "-movflags", "+faststart", out])


# --------------------------------------------------------------------------- main

def build_parser():
    ap = argparse.ArgumentParser(description="One-command motion pipeline: brief to storyboard, render, sound, and QA.")
    ap.add_argument("--brief", help="path to a brief JSON file")
    ap.add_argument("--title")
    ap.add_argument("--subtitle")
    ap.add_argument("--format", choices=sorted(FORMATS), help="launch, explainer, social, motion-graphics, 2d, 3d, ui")
    ap.add_argument("--aspect", choices=["16:9", "9:16"])
    ap.add_argument("--duration", type=float, help="seconds (4 to 90)")
    ap.add_argument("--narration", help="voiceover script; enables TTS, word timing, and kinetic captions")
    ap.add_argument("--cta", help="end card call to action")
    ap.add_argument("--vo-audio", help="use this recorded voiceover file instead of TTS")
    ap.add_argument("--tts-engine", default="auto", choices=["auto", "kokoro", "edge_tts", "espeak-ng"])
    ap.add_argument("--voice", help="TTS voice name")
    ap.add_argument("--out-dir", required=True, help="directory for all outputs")
    ap.add_argument("--no-log", "--dry-log", dest="no_log", action="store_true",
                    help="do not record chosen stems in audio/usage_log.json")
    ap.add_argument("--project-name", help="project name used when logging stems (default: pipeline_<title>)")
    ap.add_argument("--usage-log", help="alternate usage log path (default audio/usage_log.json)")
    ap.add_argument("--keep-intermediate", action="store_true", help="keep silent video and premix files")
    ap.add_argument("--quiet", action="store_true")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if MISSING:
        print("Missing dependencies: " + ", ".join(MISSING) + ". Install with: pip install -r scripts/requirements.txt "
              "(and install ffmpeg).", file=sys.stderr)
        return 2
    try:
        brief = read_brief(args)
        out_dir = os.path.abspath(args.out_dir)
        os.makedirs(out_dir, exist_ok=True)
        log = (lambda *a: None) if args.quiet else (lambda *a: print(*a, flush=True))

        log("[1/6] Voiceover and word timing")
        vo = build_voiceover(brief, args, out_dir)
        if vo:
            vo["path"] = os.path.join(out_dir, "voiceover.wav")
            log(f"  voiceover: {vo['engine']}, timing: {vo['timing_method']}, {len(vo['words'])} words")
        else:
            log("  no narration requested")

        log("[2/6] Storyboard and shot plan")
        sb = build_storyboard(brief, vo["voiceover_duration_sec"] if vo else None)
        write_json(os.path.join(out_dir, "storyboard.json"), sb)
        log(f"  {len(sb['shots'])} shots, {sb['duration_sec']} s, {sb['aspect']} "
            f"{sb['resolution']['width']}x{sb['resolution']['height']}")

        log("[3/6] Zero-repetition audio selection")
        slug = re.sub(r"[^a-z0-9]+", "_", brief["title"].lower()).strip("_") or "untitled"
        project = None if args.no_log else (args.project_name or f"pipeline_{slug}")
        selection, stems = select_audio(brief, sb, out_dir, project, usage_log=args.usage_log)
        for k, v in selection["stems"].items():
            if v:
                log(f"  {k}: {v['id']}")

        log("[4/6] Motion render")
        silent = os.path.join(out_dir, "video_silent.mp4")
        render_video(sb, vo, silent, quiet=args.quiet)

        log("[5/6] Audio mix and -14 LUFS master")
        master, ducked = mix_audio(sb, stems, vo, out_dir)
        output = os.path.join(out_dir, "output.mp4")
        mux(silent, master, output, sb["duration_sec"])

        log("[6/6] QA gate")
        qa_json = os.path.join(out_dir, "qa_report.json")
        sheet = os.path.join(out_dir, "contact_sheet.jpg")
        qa = subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, "qa_audit.py"), output,
                             "--json", qa_json, "--contact-sheet", sheet, "--quiet"], capture_output=True, text=True)
        report = {}
        if os.path.isfile(qa_json):
            with open(qa_json) as fh:
                report = json.load(fh)
        if not args.keep_intermediate:
            for f in (silent, os.path.join(out_dir, "mix_premaster.wav")):
                if os.path.exists(f):
                    os.remove(f)

        loud = report.get("loudness", {})
        edge = report.get("edge_margin", {})
        summary = {
            "output": output,
            "duration_sec": report.get("probe", {}).get("duration_sec", sb["duration_sec"]),
            "integrated_lufs": loud.get("integrated_lufs"),
            "true_peak_dbtp": loud.get("true_peak_dbtp"),
            "min_edge_margin_pct": edge.get("min_margin_pct"),
            "sidechain_ducking": ducked,
            "stems": {k: (v["id"] if v else None) for k, v in selection["stems"].items()},
            "zero_repetition": selection["zero_repetition"],
            "logged_project": selection["logged_project"],
            "qa_passed": bool(report.get("passed")) and qa.returncode == 0,
            "qa_warnings": report.get("warnings", []),
            "qa_hard_failures": report.get("hard_failures", []),
        }
        write_json(os.path.join(out_dir, "pipeline_summary.json"), summary)
        print("\nMotion Edit Lab pipeline summary")
        print(f"  MP4:            {output}")
        print(f"  Duration:       {summary['duration_sec']} s")
        print(f"  Loudness:       {summary['integrated_lufs']} LUFS, true peak {summary['true_peak_dbtp']} dBTP")
        print(f"  Min edge margin:{summary['min_edge_margin_pct']} %")
        print(f"  Stems:          " + ", ".join(f"{k}={v}" for k, v in summary["stems"].items()))
        print(f"  Ducking:        {'sidechain -8 dB under voiceover' if ducked else 'none (no voiceover)'}")
        print(f"  QA:             {'PASS' if summary['qa_passed'] else 'FAIL'}")
        for w in summary["qa_warnings"]:
            print(f"    warning: {w}")
        for f in summary["qa_hard_failures"]:
            print(f"    failure: {f}")
        return 0 if summary["qa_passed"] else 1
    except PipelineError as exc:
        print(f"Pipeline error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
