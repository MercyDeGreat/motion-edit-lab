#!/usr/bin/env python3
"""Reverse-engineering analyzer for reference motion videos.

Probes metadata, detects shot cuts with ffmpeg scdet, computes cuts per minute
and shot-length statistics, measures EBU R128 loudness, estimates audio onsets
and beat cadence from the audio envelope, measures cut-to-onset sync against a
Monte Carlo chance baseline, and writes a timestamped contact sheet plus a
structured JSON report for the Motion Edit Lab technique library workflow.

Usage:
    python3 scripts/analyze_video.py reference.mp4 --out-dir analysis/reference
    python3 scripts/analyze_video.py reference.mp4 --json stats.json

Exit codes: 0 success, 2 usage error, missing file, or missing dependency.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

MISSING = []
try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None
    MISSING.append("numpy")
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    Image = None
    MISSING.append("Pillow")
for _tool in ("ffmpeg", "ffprobe"):
    if shutil.which(_tool) is None:
        MISSING.append(_tool)


def run(cmd):
    return subprocess.run(cmd, capture_output=True)


def probe(path):
    p = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    if p.returncode != 0:
        raise RuntimeError("ffprobe failed: " + p.stderr.decode(errors="replace").strip())
    data = json.loads(p.stdout.decode())
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v is None:
        raise RuntimeError("no video stream found")

    def fps_of(s):
        for key in ("avg_frame_rate", "r_frame_rate"):
            try:
                n, d = s.get(key, "0/0").split("/")
                if float(d) and float(n):
                    return float(n) / float(d)
            except ValueError:
                pass
        return 0.0

    duration = float(data.get("format", {}).get("duration") or v.get("duration") or 0.0)
    w, h = int(v["width"]), int(v["height"])
    return {
        "file": os.path.basename(path),
        "duration_sec": round(duration, 3),
        "width": w,
        "height": h,
        "aspect": "9:16" if h > w else ("1:1" if h == w else "16:9"),
        "fps": round(fps_of(v), 3),
        "video_codec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "has_audio": a is not None,
        "audio_codec": a.get("codec_name") if a else None,
        "audio_sample_rate": int(a["sample_rate"]) if a else None,
        "audio_channels": int(a["channels"]) if a else None,
    }


def detect_cuts(path, threshold, min_gap):
    """Scene cuts from ffmpeg scdet. Returns list of {time_sec, score}."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf",
             f"scdet=threshold={threshold}", "-an", "-f", "null", "-"])
    text = p.stderr.decode(errors="replace")
    cuts = []
    for m in re.finditer(r"lavfi\.scd\.score:\s*([0-9.]+),\s*lavfi\.scd\.time:\s*([0-9.]+)", text):
        cuts.append({"time_sec": round(float(m.group(2)), 3), "score": round(float(m.group(1)), 2)})
    cuts.sort(key=lambda c: c["time_sec"])
    merged = []
    for c in cuts:
        if c["time_sec"] <= 0.05:
            continue
        if merged and c["time_sec"] - merged[-1]["time_sec"] < min_gap:
            if c["score"] > merged[-1]["score"]:
                merged[-1] = c
            continue
        merged.append(c)
    return merged


def shot_stats(cuts, duration):
    bounds = [0.0] + [c["time_sec"] for c in cuts if c["time_sec"] < duration] + [duration]
    lengths = [round(b - a, 3) for a, b in zip(bounds, bounds[1:]) if b - a > 1e-3]
    arr = np.array(lengths) if lengths else np.array([duration])
    n_cuts = len(bounds) - 2
    return {
        "shot_count": len(lengths),
        "cut_count": n_cuts,
        "cuts_per_minute": round(n_cuts / duration * 60.0, 2) if duration else None,
        "average_shot_length_sec": round(float(arr.mean()), 3),
        "median_shot_length_sec": round(float(np.median(arr)), 3),
        "shortest_shot_sec": round(float(arr.min()), 3),
        "longest_shot_sec": round(float(arr.max()), 3),
        "shots": [
            {"index": i + 1, "start_sec": round(a, 3), "end_sec": round(b, 3), "duration_sec": round(b - a, 3)}
            for i, (a, b) in enumerate(zip(bounds, bounds[1:])) if b - a > 1e-3
        ],
    }


def loudness(path, has_audio):
    if not has_audio:
        return None
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", "0:a:0",
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = p.stderr.decode(errors="replace")
    summary = text[text.rfind("Summary:"):] if "Summary:" in text else text
    def grab(pattern):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None
    return {
        "integrated_lufs": grab(r"I:\s*(-?[0-9.]+|-inf)\s*LUFS"),
        "loudness_range_lu": grab(r"LRA:\s*(-?[0-9.]+)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*(-?[0-9.]+|-inf)\s*dBFS"),
    }


def audio_envelope(path, sr=22050, hop=256):
    p = run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(sr),
             "-f", "f32le", "-"])
    x = np.frombuffer(p.stdout, np.float32)
    if x.size < hop * 4:
        return None, None, None
    n = x.size // hop
    frames = x[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    win = np.hanning(hop * 2)
    spec = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, hop * 2)[::hop] * win, axis=1))
    spec = spec[:n]
    logspec = np.log1p(spec * 10.0)
    flux = np.maximum(np.diff(logspec, axis=0), 0).sum(axis=1)
    flux = np.concatenate([[0.0], flux])
    times = np.arange(len(flux)) * hop / sr
    return times, flux, rms


def detect_onsets(times, flux, sensitivity=1.5, min_gap=0.08):
    if flux is None or len(flux) < 8:
        return []
    k = 16
    kernel = np.ones(k) / k
    local = np.convolve(flux, kernel, mode="same")
    thresh = local * sensitivity + 0.05 * flux.max()
    peaks = []
    for i in range(1, len(flux) - 1):
        if flux[i] > thresh[i] and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            t = float(times[i])
            if peaks and t - peaks[-1]["time_sec"] < min_gap:
                if flux[i] > peaks[-1]["_s"]:
                    peaks[-1] = {"time_sec": round(t, 3), "_s": float(flux[i])}
                continue
            peaks.append({"time_sec": round(t, 3), "_s": float(flux[i])})
    return [{"time_sec": p["time_sec"], "strength": round(p["_s"], 3)} for p in peaks]


def estimate_tempo(times, flux):
    if flux is None or len(flux) < 64:
        return None
    env = flux - flux.mean()
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    dt = float(times[1] - times[0])
    best = None
    for bpm in np.arange(50.0, 200.0, 0.5):
        lag = 60.0 / bpm / dt
        i = int(round(lag))
        if 1 <= i < len(ac) - 1:
            val = ac[i]
            if best is None or val > best[1]:
                best = (float(bpm), float(val))
    if best is None or ac[0] <= 0:
        return None
    return {"bpm": best[0], "confidence": round(max(0.0, best[1] / ac[0]), 3)}


def cut_onset_sync(cuts, onsets, duration, window=0.08, trials=1000, seed=7):
    if not cuts or not onsets:
        return None
    ct = np.array([c["time_sec"] for c in cuts])
    ot = np.array([o["time_sec"] for o in onsets])
    def frac(ts):
        d = np.abs(ts[:, None] - ot[None, :]).min(axis=1)
        return float((d <= window).mean())
    raw = frac(ct)
    rng = np.random.default_rng(seed)
    chance = float(np.mean([frac(np.sort(rng.uniform(0, duration, size=len(ct)))) for _ in range(trials)]))
    offsets = [round(float(ot[np.abs(ot - t).argmin()] - t), 3) for t in ct]
    return {
        "window_ms": int(window * 1000),
        "cuts_within_window_pct": round(raw * 100, 1),
        "chance_baseline_pct": round(chance * 100, 1),
        "lift_over_chance_pp": round((raw - chance) * 100, 1),
        "monte_carlo_trials": trials,
        "nearest_onset_offsets_sec": offsets,
    }


def _font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def contact_sheet(path, out, times, src_w, src_h, cols=4):
    tile_w = 480 if src_w >= src_h else 270
    tile_h = int(round(tile_w * src_h / src_w))
    label_h = 26
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + label_h)), (18, 18, 20))
    draw = ImageDraw.Draw(sheet)
    font = _font(16)
    for k, t in enumerate(times):
        p = run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                 "-vf", f"scale={tile_w}:{tile_h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        if len(p.stdout) < tile_w * tile_h * 3:
            continue
        im = Image.frombytes("RGB", (tile_w, tile_h), p.stdout[: tile_w * tile_h * 3])
        r, c = divmod(k, cols)
        x, y = c * tile_w, r * (tile_h + label_h)
        sheet.paste(im, (x, y))
        draw.text((x + 8, y + tile_h + 4), f"{t:6.2f}s", fill=(240, 240, 240), font=font)
    sheet.save(out, quality=90)


def sheet_times(shots, cuts, duration, max_tiles=20):
    times = set()
    for k in range(12):
        times.add(round((k + 0.5) * duration / 12, 3))
    for s in shots:
        times.add(round((s["start_sec"] + s["end_sec"]) / 2, 3))
    for c in cuts:
        times.add(round(min(duration - 0.05, c["time_sec"] + 0.05), 3))
    times = sorted(t for t in times if 0 <= t < duration)
    if len(times) > max_tiles:
        idx = np.linspace(0, len(times) - 1, max_tiles).round().astype(int)
        times = [times[i] for i in sorted(set(idx))]
    return times


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reverse-engineering analyzer for reference motion videos.")
    ap.add_argument("video")
    ap.add_argument("--out-dir", help="directory for stats.json and contact_sheet.jpg (default: current directory)")
    ap.add_argument("--json", help="explicit path for the JSON report")
    ap.add_argument("--contact-sheet", help="explicit path for the contact sheet")
    ap.add_argument("--scene-threshold", type=float, default=10.0, help="ffmpeg scdet threshold (default 10)")
    ap.add_argument("--min-cut-gap", type=float, default=0.2, help="merge cuts closer than this many seconds (default 0.2)")
    ap.add_argument("--no-contact-sheet", action="store_true")
    args = ap.parse_args(argv)

    if MISSING:
        print("Missing dependencies: " + ", ".join(MISSING) + ". Install with: pip install -r scripts/requirements.txt "
              "(and install ffmpeg).", file=sys.stderr)
        return 2
    if not os.path.isfile(args.video):
        print(f"File not found: {args.video}", file=sys.stderr)
        return 2

    out_dir = args.out_dir or "."
    os.makedirs(out_dir, exist_ok=True)
    json_path = args.json or os.path.join(out_dir, "stats.json")
    sheet_path = args.contact_sheet or os.path.join(out_dir, "contact_sheet.jpg")

    try:
        meta = probe(args.video)
    except RuntimeError as exc:
        print(f"Analysis error: {exc}", file=sys.stderr)
        return 2
    duration = meta["duration_sec"]
    cuts = detect_cuts(args.video, args.scene_threshold, args.min_cut_gap)
    shots = shot_stats(cuts, duration)
    loud = loudness(args.video, meta["has_audio"])

    audio = {"onsets": [], "onset_count": 0, "tempo": None}
    sync = None
    if meta["has_audio"]:
        times, flux, rms = audio_envelope(args.video)
        onsets = detect_onsets(times, flux)
        audio = {
            "onsets": onsets,
            "onset_count": len(onsets),
            "onsets_per_minute": round(len(onsets) / duration * 60.0, 2) if duration else None,
            "tempo": estimate_tempo(times, flux),
        }
        sync = cut_onset_sync(cuts, onsets, duration)

    sheet_info = None
    if not args.no_contact_sheet:
        ts = sheet_times(shots["shots"], cuts, duration)
        contact_sheet(args.video, sheet_path, ts, meta["width"], meta["height"])
        sheet_info = {"path": sheet_path, "timestamps_sec": ts}

    report = {
        "tool": "analyze_video",
        "schema": "motion-edit-lab.video-analysis.v1",
        "source": os.path.basename(args.video),
        "metadata": meta,
        "cuts": cuts,
        "scene_threshold": args.scene_threshold,
        "shot_stats": {k: v for k, v in shots.items() if k != "shots"},
        "shots": shots["shots"],
        "loudness": loud,
        "audio": audio,
        "cut_onset_sync": sync,
        "contact_sheet": sheet_info,
        "notes": [
            "Cuts come from ffmpeg scdet; spot-check against the contact sheet, since morphs and text swaps can over- or under-count.",
            "Onsets and tempo are estimated from spectral flux of the audio envelope; verify by ear.",
            "Technique families are assigned by a human or assistant after reviewing the contact sheet; this file holds the measurements.",
        ],
    }
    with open(json_path, "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")

    print(f"Analysis: {meta['file']}")
    print(f"  {meta['width']}x{meta['height']} ({meta['aspect']}), {meta['fps']} fps, {duration} s, "
          f"audio: {'yes' if meta['has_audio'] else 'no'}")
    ss = report["shot_stats"]
    print(f"  Cuts: {ss['cut_count']} ({ss['cuts_per_minute']}/min), shots {ss['shot_count']}, "
          f"median shot {ss['median_shot_length_sec']} s, range {ss['shortest_shot_sec']} to {ss['longest_shot_sec']} s")
    if cuts:
        print("  Cut times: " + ", ".join(f"{c['time_sec']:.2f}s" for c in cuts))
    if loud:
        print(f"  Loudness: {loud['integrated_lufs']} LUFS, LRA {loud['loudness_range_lu']} LU, true peak {loud['true_peak_dbtp']} dBTP")
    if audio["onset_count"]:
        tempo = audio["tempo"]
        print(f"  Onsets: {audio['onset_count']}" + (f", tempo estimate {tempo['bpm']} BPM" if tempo else ""))
    if sync:
        print(f"  Cut-to-onset sync within {sync['window_ms']} ms: {sync['cuts_within_window_pct']}% "
              f"(chance {sync['chance_baseline_pct']}%, lift {sync['lift_over_chance_pp']} pp)")
    print(f"  JSON: {json_path}")
    if sheet_info:
        print(f"  Contact sheet: {sheet_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
