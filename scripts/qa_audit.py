#!/usr/bin/env python3
"""Pre-delivery visual and audio QA for motion videos.

Runs a probe, a per-frame edge-margin sweep, frozen-frame and empty-canvas
streak detection, SSIM / luminance flicker detection, a rendered-pixel
WCAG 2.2 AA contrast audit, an EBU R128 loudness check, and an optional
timestamped contact sheet.

Usage:
    python3 scripts/qa_audit.py examples/03-3d-animation-optica-lens.mp4
    python3 scripts/qa_audit.py video.mp4 --json qa.json --contact-sheet qa.jpg

Exit codes:
    0  no hard failures (warnings may be present)
    1  one or more hard failures
    2  usage error, missing file, or missing dependency (ffmpeg / numpy / scipy / Pillow)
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
    from scipy import ndimage
except ImportError:  # pragma: no cover
    ndimage = None
    MISSING.append("scipy")
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    Image = None
    MISSING.append("Pillow")

for _tool in ("ffmpeg", "ffprobe"):
    if shutil.which(_tool) is None:
        MISSING.append(_tool)

ANALYSIS_WIDTH = 480


class QAError(Exception):
    pass


def run(cmd):
    return subprocess.run(cmd, capture_output=True)


def probe(path):
    p = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    if p.returncode != 0:
        raise QAError("ffprobe failed: " + p.stderr.decode(errors="replace").strip())
    data = json.loads(p.stdout.decode())
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v is None:
        raise QAError("no video stream found")

    def fps_of(s):
        for key in ("avg_frame_rate", "r_frame_rate"):
            val = s.get(key, "0/0")
            try:
                n, d = val.split("/")
                if float(d) != 0 and float(n) != 0:
                    return float(n) / float(d)
            except ValueError:
                pass
        return 0.0

    duration = float(data.get("format", {}).get("duration") or v.get("duration") or 0.0)
    info = {
        "file": os.path.basename(path),
        "container": data.get("format", {}).get("format_name"),
        "duration_sec": round(duration, 3),
        "size_bytes": int(data.get("format", {}).get("size") or 0),
        "video": {
            "codec": v.get("codec_name"),
            "profile": v.get("profile"),
            "width": int(v.get("width", 0)),
            "height": int(v.get("height", 0)),
            "fps": round(fps_of(v), 3),
            "pix_fmt": v.get("pix_fmt"),
            "duration_sec": round(float(v.get("duration") or duration), 3),
        },
        "audio": None,
    }
    if a is not None:
        info["audio"] = {
            "codec": a.get("codec_name"),
            "sample_rate": int(a.get("sample_rate", 0)),
            "channels": int(a.get("channels", 0)),
            "duration_sec": round(float(a.get("duration") or duration), 3),
        }
    w, h = info["video"]["width"], info["video"]["height"]
    info["aspect"] = "9:16" if h > w else ("1:1" if h == w else "16:9")
    return info


def decode_frames(path, fps, width, src_w, src_h):
    """Decode the clip to RGB frames sampled at fps and scaled to width."""
    h = int(round(width * src_h / src_w))
    h += h % 2
    p = run(["ffmpeg", "-v", "error", "-i", path, "-vf",
             f"fps={fps},scale={width}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    if p.returncode != 0 or not p.stdout:
        raise QAError("ffmpeg frame decode failed: " + p.stderr.decode(errors="replace").strip()[-400:])
    arr = np.frombuffer(p.stdout, np.uint8)
    n = arr.size // (width * h * 3)
    return arr[: n * width * h * 3].reshape(n, h, width, 3)


def spans_from_mask(mask, fps, merge_gap_sec=0.0):
    """Return [(start_sec, end_sec)] for runs of True in a per-transition mask.

    Transition i sits between frame i and frame i+1, so a run covering
    transitions s..e-1 spans frames s..e, i.e. time s/fps .. (e+1)/fps.
    """
    runs = []
    s = None
    n = len(mask)
    for i in range(n):
        if mask[i] and s is None:
            s = i
        if s is not None and (not mask[i] or i == n - 1):
            e = i if not mask[i] else i + 1
            runs.append([s, e])
            s = None
    merged = []
    for r in runs:
        if merged and (r[0] - merged[-1][1]) / fps <= merge_gap_sec:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [(a / fps, (b + 1) / fps) for a, b in merged]


def gradient_magnitude(img):
    mags = []
    for c in range(3):
        ch = img[..., c].astype(np.float32)
        mags.append(np.hypot(ndimage.sobel(ch, axis=1), ndimage.sobel(ch, axis=0)))
    return np.max(mags, axis=0)


def foreground_mask(img, edge_threshold):
    """Isolate foreground elements: strong edges, closed, holes filled, specks removed."""
    mag = gradient_magnitude(img)
    edges = mag > edge_threshold
    closed = ndimage.binary_closing(edges, structure=np.ones((3, 3)), iterations=2)
    filled = ndimage.binary_fill_holes(closed)
    lab, n = ndimage.label(filled)
    if n == 0:
        return filled, edges
    H, W = filled.shape
    sizes = ndimage.sum(filled, lab, range(1, n + 1))
    keep_ids = [k for k, s in enumerate(sizes, 1) if s >= 0.0015 * H * W]
    return np.isin(lab, keep_ids), edges


def border_detail_fraction(edges):
    """Share of the outer border band covered by edges (high for full-bleed illustration)."""
    H, W = edges.shape
    b = max(2, int(round(0.015 * W)))
    band = np.concatenate([edges[:b].ravel(), edges[-b:].ravel(), edges[:, :b].ravel(), edges[:, -b:].ravel()])
    return float(band.mean())


def edge_margin_sweep(frames, fps_sample, edge_threshold, warn_pct, hard_pct):
    H, W = frames.shape[1:3]
    samples = []
    for i, img in enumerate(frames):
        t = i / fps_sample
        mask, edges = foreground_mask(img, edge_threshold)
        cols = np.where(mask.any(axis=0))[0]
        rows = np.where(mask.any(axis=1))[0]
        if len(cols) == 0:
            samples.append({"time_sec": round(t, 3), "empty": True})
            continue
        m = {
            "left": cols[0] / W,
            "right": (W - 1 - cols[-1]) / W,
            "top": rows[0] / H,
            "bottom": (H - 1 - rows[-1]) / H,
        }
        side = min(m, key=m.get)
        min_margin = m[side] * 100.0
        sides_touching = [k for k, v in m.items() if v * 100.0 < hard_pct]
        full_bleed = len(sides_touching) >= 2 and border_detail_fraction(edges) > 0.08
        status = "ok"
        if min_margin < hard_pct:
            status = "hard"
        elif min_margin < warn_pct:
            status = "warning"
        samples.append({
            "time_sec": round(t, 3),
            "margins_pct": {k: round(v * 100.0, 2) for k, v in m.items()},
            "min_margin_pct": round(min_margin, 2),
            "closest_side": side,
            "sides_under_hard_pct": sides_touching,
            "foreground_coverage": round(float(mask.mean()), 3),
            "likely_full_bleed": bool(full_bleed),
            "status": status,
        })
    valid = [s for s in samples if not s.get("empty")]
    hard = [s for s in valid if s["status"] == "hard"]
    warn = [s for s in valid if s["status"] == "warning"]

    def group(items):
        out = []
        for s in items:
            if out and s["time_sec"] - out[-1]["end_sec"] <= 1.0 / fps_sample + 1e-6 and s["closest_side"] == out[-1]["closest_side"]:
                out[-1]["end_sec"] = s["time_sec"]
                if s["min_margin_pct"] < out[-1]["min_margin_pct"]:
                    out[-1]["min_margin_pct"] = s["min_margin_pct"]
                out[-1]["likely_full_bleed"] = out[-1]["likely_full_bleed"] and s["likely_full_bleed"]
            else:
                out.append({"start_sec": s["time_sec"], "end_sec": s["time_sec"],
                            "closest_side": s["closest_side"], "min_margin_pct": s["min_margin_pct"],
                            "likely_full_bleed": s["likely_full_bleed"]})
        return out

    overall = min(valid, key=lambda s: s["min_margin_pct"]) if valid else None
    return {
        "sample_fps": fps_sample,
        "frames_sampled": len(samples),
        "edge_threshold": edge_threshold,
        "warning_below_pct": warn_pct,
        "hard_below_pct": hard_pct,
        "min_margin_pct": overall["min_margin_pct"] if overall else None,
        "min_margin_at_sec": overall["time_sec"] if overall else None,
        "min_margin_side": overall["closest_side"] if overall else None,
        "hard_flag_count": len(hard),
        "warning_count": len(warn),
        "hard_flag_spans": group(hard),
        "warning_spans": group(warn),
        "samples": samples,
    }


def ssim_map_mean(a, b):
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mu_a = ndimage.gaussian_filter(a, 1.5)
    mu_b = ndimage.gaussian_filter(b, 1.5)
    s_aa = ndimage.gaussian_filter(a * a, 1.5) - mu_a ** 2
    s_bb = ndimage.gaussian_filter(b * b, 1.5) - mu_b ** 2
    s_ab = ndimage.gaussian_filter(a * b, 1.5) - mu_a * mu_b
    num = (2 * mu_a * mu_b + c1) * (2 * s_ab + c2)
    den = (mu_a ** 2 + mu_b ** 2 + c1) * (s_aa + s_bb + c2)
    return float((num / den).mean())


def temporal_analysis(frames, fps, duration, frozen_diff, frozen_min_sec, empty_std, empty_min_sec,
                      lum_jump_pct, ssim_drop, cut_diff):
    g = frames.astype(np.float32).mean(axis=3)
    n = len(g)
    if n < 2:
        return {"error": "not enough frames"}
    diff = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    std = g.std(axis=(1, 2))
    lum = g.mean(axis=(1, 2))
    lum_delta = np.abs(np.diff(lum)) / 255.0 * 100.0
    ssim = np.array([ssim_map_mean(g[i], g[i + 1]) for i in range(n - 1)])
    cuts = diff >= cut_diff

    frozen_mask = diff < frozen_diff
    frozen = []
    for a, b in spans_from_mask(frozen_mask, fps, merge_gap_sec=0.1):
        dur = b - a
        if dur >= frozen_min_sec:
            frozen.append({"start_sec": round(a, 3), "end_sec": round(min(b, duration), 3),
                           "duration_sec": round(dur, 3),
                           "end_card_hold": bool(b >= duration - 0.1)})

    empty_frames = std < empty_std
    empty = []
    s = None
    for i in range(n):
        if empty_frames[i] and s is None:
            s = i
        if s is not None and (not empty_frames[i] or i == n - 1):
            e = i if not empty_frames[i] else i + 1
            dur = (e - s) / fps
            if dur >= empty_min_sec:
                empty.append({"start_sec": round(s / fps, 3), "end_sec": round(e / fps, 3),
                              "duration_sec": round(dur, 3)})
            s = None

    flicker = []
    for i in range(n - 1):
        if cuts[i]:
            continue
        reasons = []
        if lum_delta[i] > lum_jump_pct:
            reasons.append(f"luminance jump {lum_delta[i]:.1f}%")
        if ssim[i] < ssim_drop and 0 < i < n - 2 and ssim[i - 1] - ssim[i] > 0.15 and ssim[i + 1] - ssim[i] > 0.15:
            reasons.append(f"isolated SSIM drop to {ssim[i]:.3f}")
        if reasons:
            flicker.append({"time_sec": round((i + 1) / fps, 3), "reasons": reasons,
                            "ssim": round(float(ssim[i]), 4), "luminance_delta_pct": round(float(lum_delta[i]), 2)})

    return {
        "analysis_fps": fps,
        "frames_analyzed": int(n),
        "frozen_diff_threshold": frozen_diff,
        "frozen_min_sec": frozen_min_sec,
        "frozen_streaks": frozen,
        "empty_std_threshold": empty_std,
        "empty_min_sec": empty_min_sec,
        "empty_canvas_streaks": empty,
        "scene_changes_detected": int(cuts.sum()),
        "flicker_events": flicker,
        "min_ssim_outside_cuts": round(float(ssim[~cuts].min()), 4) if (~cuts).any() else None,
        "max_luminance_delta_pct_outside_cuts": round(float(lum_delta[~cuts].max()), 2) if (~cuts).any() else None,
    }


def rel_luminance(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]


def contrast_ratio(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def contrast_audit(frames, fps_sample, src_h, normal_min=4.5, large_min=3.0):
    """Estimate WCAG contrast of text-like foreground components against local backdrop."""
    H, W = frames.shape[1:3]
    scale = src_h / H
    regions = []
    for i, img in enumerate(frames):
        t = i / fps_sample
        imgf = img.astype(np.float32)
        mag = gradient_magnitude(imgf)
        edges = mag > 60
        grouped = ndimage.binary_dilation(edges, structure=np.ones((3, 3)), iterations=1)
        grouped = ndimage.binary_closing(grouped, structure=np.ones((3, 9)))
        lab, n = ndimage.label(grouped)
        if n == 0:
            continue
        lum = rel_luminance(imgf)
        for k, sl in enumerate(ndimage.find_objects(lab), 1):
            ys, xs = sl
            h = ys.stop - ys.start
            w = xs.stop - xs.start
            if h < 5 or w < 8 or h > 0.25 * H:
                continue
            if w / max(h, 1) < 1.2:
                continue
            comp = lab[sl] == k
            e = edges[sl] & comp
            if e.sum() < 12:
                continue
            sub = imgf[sl]
            inner = ndimage.binary_fill_holes(ndimage.binary_closing(e, iterations=1))
            ring = ndimage.binary_dilation(comp, iterations=4) & ~ndimage.binary_dilation(comp, iterations=1)
            if ring.sum() < 10 or inner.sum() < 6:
                continue
            bg_rgb = np.median(sub[ring], axis=0)
            bg_l = float(rel_luminance(bg_rgb))
            dist = np.linalg.norm(sub - bg_rgb, axis=2)
            fg_sel = inner & (dist > 50)
            if fg_sel.sum() < 6:
                continue
            fill = fg_sel.sum() / comp.size
            if fill > 0.75 or fill < 0.03:
                continue
            fg_l = float(np.median(lum[sl][fg_sel]))
            ratio = contrast_ratio(fg_l, bg_l)
            src_px = h * scale
            large = src_px >= 36
            threshold = large_min if large else normal_min
            regions.append({
                "time_sec": round(t, 3),
                "bbox_norm": [round(xs.start / W, 3), round(ys.start / H, 3), round(xs.stop / W, 3), round(ys.stop / H, 3)],
                "height_src_px": round(float(src_px), 1),
                "size_class": "large" if large else "normal",
                "contrast_ratio": round(float(ratio), 2),
                "required": threshold,
                "pass": bool(ratio >= threshold),
            })
    fails = [r for r in regions if not r["pass"]]
    ratios = [r["contrast_ratio"] for r in regions]
    return {
        "regions_checked": len(regions),
        "regions_failing": len(fails),
        "min_contrast_ratio": min(ratios) if ratios else None,
        "median_contrast_ratio": round(float(np.median(ratios)), 2) if ratios else None,
        "normal_text_min": normal_min,
        "large_text_min": large_min,
        "failing_regions": sorted(fails, key=lambda r: r["contrast_ratio"])[:40],
        "note": "Heuristic: text-like high-gradient components measured against their local backdrop. Confirm borderline regions by eye.",
    }


def loudness(path, has_audio, target=-14.0, tolerance=1.5, max_tp=-1.0):
    if not has_audio:
        return {"has_audio": False, "pass": False, "reason": "no audio stream"}
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", "0:a:0",
             "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"])
    text = p.stderr.decode(errors="replace")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", text, re.S)
    if not m:
        return {"has_audio": True, "pass": False, "reason": "loudnorm output not parsed"}
    d = json.loads(m.group(0))
    i_lufs = float(d["input_i"])
    tp = float(d["input_tp"])
    lra = float(d["input_lra"])
    issues = []
    if abs(i_lufs - target) > tolerance:
        issues.append(f"integrated {i_lufs:.1f} LUFS outside {target:.1f} +/- {tolerance:.1f}")
    if tp > max_tp + 1e-6:
        issues.append(f"true peak {tp:.2f} dBTP above {max_tp:.1f} dBTP")
    return {
        "has_audio": True,
        "integrated_lufs": i_lufs,
        "true_peak_dbtp": tp,
        "loudness_range_lu": lra,
        "target_lufs": target,
        "tolerance_lu": tolerance,
        "max_true_peak_dbtp": max_tp,
        "issues": issues,
        "pass": not issues,
    }


def _font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def contact_sheet(path, out, duration, cols, rows, src_w, src_h):
    count = cols * rows
    times = [(k + 0.5) * duration / count for k in range(count)]
    tile_w = 480 if src_w >= src_h else 270
    tile_h = int(round(tile_w * src_h / src_w))
    label_h = 26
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
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(18, 18, 20))
        draw.text((x + 8, y + tile_h + 4), f"{t:6.2f}s", fill=(240, 240, 240), font=font)
        if c:
            draw.line([x, y, x, y + tile_h], fill=(60, 60, 64))
    sheet.save(out, quality=90)
    return {"path": out, "grid": f"{cols}x{rows}", "timestamps_sec": [round(t, 2) for t in times]}


def audit(args):
    info = probe(args.video)
    v = info["video"]
    duration = info["duration_sec"]
    fps = v["fps"] or 30.0
    failures, warnings = [], []

    if v["pix_fmt"] and v["pix_fmt"] != "yuv420p":
        warnings.append(f"pixel format is {v['pix_fmt']}, most platforms expect yuv420p")
    if info["audio"] is None:
        failures.append("no audio stream")
    elif abs(info["audio"]["duration_sec"] - v["duration_sec"]) > 0.05:
        warnings.append("audio and video durations differ by more than 0.05 s")

    sampled = decode_frames(args.video, args.sample_fps, ANALYSIS_WIDTH, v["width"], v["height"])
    edge = edge_margin_sweep(sampled, args.sample_fps, args.edge_threshold, args.warn_margin, args.hard_margin)
    if edge["hard_flag_count"]:
        failures.append(f"edge margin under {args.hard_margin}% in {edge['hard_flag_count']} sampled frames "
                        f"(min {edge['min_margin_pct']}% {edge['min_margin_side']} at {edge['min_margin_at_sec']}s)")
    if edge["warning_count"]:
        warnings.append(f"edge margin under {args.warn_margin}% in {edge['warning_count']} sampled frames")

    analysis_fps = min(fps, args.temporal_fps)
    temporal_frames = decode_frames(args.video, analysis_fps, 320, v["width"], v["height"])
    temporal = temporal_analysis(temporal_frames, analysis_fps, duration, args.frozen_diff, args.frozen_min_sec,
                                 args.empty_std, args.empty_min_sec, args.lum_jump, args.ssim_drop, args.cut_diff)
    interior_frozen = [s for s in temporal.get("frozen_streaks", []) if not s["end_card_hold"]]
    if interior_frozen:
        failures.append(f"{len(interior_frozen)} frozen-frame streak(s) longer than {args.frozen_min_sec}s")
    end_holds = [s for s in temporal.get("frozen_streaks", []) if s["end_card_hold"]]
    if end_holds:
        warnings.append(f"static end hold of {end_holds[-1]['duration_sec']}s (check it is a deliberate end card)")
    if temporal.get("empty_canvas_streaks"):
        failures.append(f"{len(temporal['empty_canvas_streaks'])} empty-canvas streak(s) longer than {args.empty_min_sec}s")
    if temporal.get("flicker_events"):
        warnings.append(f"{len(temporal['flicker_events'])} possible flicker event(s)")

    contrast = contrast_audit(sampled, args.sample_fps, v["height"])
    if contrast["regions_failing"]:
        msg = f"{contrast['regions_failing']} of {contrast['regions_checked']} text-like regions below WCAG AA"
        (failures if args.strict_contrast else warnings).append(msg)

    loud = loudness(args.video, info["audio"] is not None, args.target_lufs, args.lufs_tolerance, args.max_true_peak)
    if not loud["pass"] and info["audio"] is not None:
        failures.append("loudness: " + "; ".join(loud.get("issues", [loud.get("reason", "failed")])))

    sheet = None
    if args.contact_sheet:
        cols, rows = (int(x) for x in args.grid.lower().split("x"))
        sheet = contact_sheet(args.video, args.contact_sheet, duration, cols, rows, v["width"], v["height"])

    if args.strict and warnings:
        failures.extend("strict: " + w for w in warnings)

    return {
        "tool": "qa_audit",
        "probe": info,
        "edge_margin": edge,
        "temporal": temporal,
        "contrast": contrast,
        "loudness": loud,
        "contact_sheet": sheet,
        "warnings": warnings,
        "hard_failures": failures,
        "passed": not failures,
    }


def print_summary(r):
    p = r["probe"]
    v = p["video"]
    print(f"QA audit: {p['file']}")
    a = p["audio"]
    audio_txt = f"{a['codec']} {a['sample_rate']} Hz {a['channels']}ch" if a else "none"
    print(f"  Video: {v['width']}x{v['height']} ({p['aspect']}), {v['fps']} fps, {v['codec']} {v['profile']}, "
          f"{v['pix_fmt']}, {p['duration_sec']} s | Audio: {audio_txt}")
    e = r["edge_margin"]
    print(f"  Edge margin ({e['sample_fps']} fps sampling, {e['frames_sampled']} frames): min {e['min_margin_pct']}% "
          f"on {e['min_margin_side']} at {e['min_margin_at_sec']}s | hard flags {e['hard_flag_count']} | warnings {e['warning_count']}")
    for s in e["hard_flag_spans"][:12]:
        tag = " (likely full-bleed art)" if s["likely_full_bleed"] else ""
        print(f"    HARD  {s['start_sec']:.2f}s to {s['end_sec']:.2f}s  {s['closest_side']} {s['min_margin_pct']}%{tag}")
    for s in e["warning_spans"][:8]:
        print(f"    WARN  {s['start_sec']:.2f}s to {s['end_sec']:.2f}s  {s['closest_side']} {s['min_margin_pct']}%")
    t = r["temporal"]
    print(f"  Temporal ({t.get('analysis_fps')} fps): frozen streaks {len(t.get('frozen_streaks', []))}, "
          f"empty-canvas streaks {len(t.get('empty_canvas_streaks', []))}, flicker events {len(t.get('flicker_events', []))}, "
          f"scene changes {t.get('scene_changes_detected')}")
    for s in t.get("frozen_streaks", []):
        print(f"    frozen {s['start_sec']}s to {s['end_sec']}s ({s['duration_sec']}s){' end hold' if s['end_card_hold'] else ''}")
    for s in t.get("empty_canvas_streaks", []):
        print(f"    empty  {s['start_sec']}s to {s['end_sec']}s ({s['duration_sec']}s)")
    for s in t.get("flicker_events", [])[:8]:
        print(f"    flicker at {s['time_sec']}s: {', '.join(s['reasons'])}")
    c = r["contrast"]
    print(f"  Contrast: {c['regions_checked']} text-like regions, {c['regions_failing']} below WCAG AA, "
          f"min ratio {c['min_contrast_ratio']}, median {c['median_contrast_ratio']}")
    for f in c["failing_regions"][:6]:
        print(f"    low contrast {f['contrast_ratio']}:1 (needs {f['required']}:1, {f['size_class']}) at {f['time_sec']}s bbox {f['bbox_norm']}")
    l = r["loudness"]
    if l.get("has_audio") and "integrated_lufs" in l:
        print(f"  Loudness: {l.get('integrated_lufs')} LUFS integrated, true peak {l.get('true_peak_dbtp')} dBTP, "
              f"LRA {l.get('loudness_range_lu')} LU -> {'PASS' if l['pass'] else 'FAIL'}")
    else:
        print("  Loudness: " + l.get("reason", "unavailable"))
    if r["contact_sheet"]:
        print(f"  Contact sheet: {r['contact_sheet']['path']} ({r['contact_sheet']['grid']})")
    for w in r["warnings"]:
        print(f"  WARNING: {w}")
    for f in r["hard_failures"]:
        print(f"  FAIL: {f}")
    print("  RESULT: " + ("PASS" if r["passed"] else "FAIL"))


def build_parser():
    ap = argparse.ArgumentParser(description="Pre-delivery visual and audio QA for motion videos.")
    ap.add_argument("video", help="path to the MP4 (or any ffmpeg-readable video)")
    ap.add_argument("--json", metavar="PATH", help="write the full JSON report here (use '-' for stdout)")
    ap.add_argument("--contact-sheet", metavar="PATH", help="write a labeled timestamped contact sheet image")
    ap.add_argument("--grid", default="4x3", help="contact sheet grid COLSxROWS (default 4x3)")
    ap.add_argument("--sample-fps", type=float, default=2.0, help="frames per second sampled for edge and contrast sweeps (default 2)")
    ap.add_argument("--temporal-fps", type=float, default=30.0, help="max fps decoded for frozen/flicker checks (default 30)")
    ap.add_argument("--edge-threshold", type=float, default=100.0, help="gradient threshold for foreground edges (default 100)")
    ap.add_argument("--warn-margin", type=float, default=3.0, help="edge margin warning threshold in percent (default 3)")
    ap.add_argument("--hard-margin", type=float, default=1.0, help="edge margin hard-flag threshold in percent (default 1)")
    ap.add_argument("--frozen-diff", type=float, default=0.15, help="mean abs frame diff (0-255) below which frames count as frozen (default 0.15)")
    ap.add_argument("--frozen-min-sec", type=float, default=1.5, help="frozen streak duration that fails (default 1.5)")
    ap.add_argument("--empty-std", type=float, default=6.0, help="luma std dev below which a frame counts as empty (default 6)")
    ap.add_argument("--empty-min-sec", type=float, default=0.25, help="empty-canvas streak duration that fails (default 0.25)")
    ap.add_argument("--lum-jump", type=float, default=8.0, help="1-frame luminance jump percent flagged as flicker outside cuts (default 8)")
    ap.add_argument("--ssim-drop", type=float, default=0.6, help="SSIM below which an isolated dip counts as flicker (default 0.6)")
    ap.add_argument("--cut-diff", type=float, default=20.0, help="mean abs frame diff treated as a scene cut (default 20)")
    ap.add_argument("--target-lufs", type=float, default=-14.0)
    ap.add_argument("--lufs-tolerance", type=float, default=1.5)
    ap.add_argument("--max-true-peak", type=float, default=-1.0)
    ap.add_argument("--strict-contrast", action="store_true", help="treat WCAG contrast failures as hard failures")
    ap.add_argument("--strict", action="store_true", help="treat every warning as a hard failure")
    ap.add_argument("--quiet", action="store_true", help="suppress the human-readable summary")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if MISSING:
        print("Missing dependencies: " + ", ".join(MISSING) + ". Install with: pip install -r scripts/requirements.txt "
              "(and install ffmpeg).", file=sys.stderr)
        return 2
    if not os.path.isfile(args.video):
        print(f"File not found: {args.video}", file=sys.stderr)
        return 2
    try:
        report = audit(args)
    except QAError as exc:
        print(f"QA error: {exc}", file=sys.stderr)
        return 2
    if not args.quiet and args.json != "-":
        print_summary(report)
    if args.json:
        text = json.dumps(report, indent=2)
        if args.json == "-":
            print(text)
        else:
            with open(args.json, "w") as fh:
                fh.write(text + "\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
