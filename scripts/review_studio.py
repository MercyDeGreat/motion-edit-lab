#!/usr/bin/env python3
"""Local click-the-frame review studio.

Serves the review UI (studio/index.html), the technique gallery (gallery/),
and video files with HTTP Range support so HTML5 scrubbing works in every
browser. Review pins are stored in a JSON notes file and can be exported as a
timestamped Markdown revision prompt for an AI coding assistant.

Uses only the Python standard library (ffprobe is used when available).

Usage:
    python3 scripts/review_studio.py [video.mp4] [--qa qa_report.json]
        [--notes review_notes.json] [--port 8765] [--host 127.0.0.1] [--no-browser]

If no video is given, the studio opens on the first MP4 in examples/ and lets
you switch between every example from the UI.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO / "studio"
GALLERY_DIR = REPO / "gallery"
EXAMPLES_DIR = REPO / "examples"
CATEGORIES = ("timing", "layout", "copy", "audio", "motion", "other")
VIDEO_EXTS = {".mp4", ".m4v", ".mov", ".webm"}


def probe_video(path: Path) -> dict:
    info = {"file": path.name, "size_bytes": path.stat().st_size if path.exists() else 0,
            "duration_sec": None, "fps": 30.0, "width": None, "height": None, "has_audio": False}
    if not shutil.which("ffprobe") or not path.exists():
        return info
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate,avg_frame_rate,duration:format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=30)
        data = json.loads(out.stdout or "{}")
    except (subprocess.SubprocessError, ValueError):
        return info
    fmt_dur = (data.get("format") or {}).get("duration")
    if fmt_dur:
        info["duration_sec"] = round(float(fmt_dur), 3)
    for st in data.get("streams", []):
        if st.get("codec_type") == "video" and info["width"] is None:
            info["width"] = st.get("width")
            info["height"] = st.get("height")
            for key in ("avg_frame_rate", "r_frame_rate"):
                rate = st.get(key) or "0/0"
                try:
                    num, den = rate.split("/")
                    if float(den) and float(num):
                        info["fps"] = round(float(num) / float(den), 3)
                        break
                except ValueError:
                    pass
            if info["duration_sec"] is None and st.get("duration"):
                info["duration_sec"] = round(float(st["duration"]), 3)
        if st.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def qa_markers(qa: dict) -> dict:
    """Flatten a qa_audit.py report into timeline markers and a summary."""
    markers = []
    if not isinstance(qa, dict):
        return {"markers": [], "summary": {}}
    em = qa.get("edge_margin") or {}
    for kind, key in (("edge-hard", "hard_flag_spans"), ("edge-warn", "warning_spans")):
        for sp in em.get(key) or []:
            markers.append({
                "type": kind,
                "start_sec": sp.get("start_sec"),
                "end_sec": sp.get("end_sec"),
                "label": "Edge margin %s%% on the %s%s" % (
                    sp.get("min_margin_pct"), sp.get("closest_side"),
                    " (likely full-bleed)" if sp.get("likely_full_bleed") else ""),
            })
    temporal = qa.get("temporal") or {}
    for kind, key in (("frozen", "frozen_streaks"), ("empty", "empty_canvas_streaks")):
        for sp in temporal.get(key) or []:
            if isinstance(sp, dict):
                markers.append({"type": kind, "start_sec": sp.get("start_sec"), "end_sec": sp.get("end_sec"),
                                "label": "%s streak" % ("Frozen" if kind == "frozen" else "Empty canvas")})
    for ev in temporal.get("flicker_events") or []:
        t = ev.get("time_sec") if isinstance(ev, dict) else ev
        markers.append({"type": "flicker", "start_sec": t, "end_sec": t, "label": "Flicker event"})
    for reg in (qa.get("contrast") or {}).get("failing_regions") or []:
        t = reg.get("time_sec")
        markers.append({"type": "contrast", "start_sec": t, "end_sec": t,
                        "label": "Low contrast %s:1 (needs %s:1)" % (reg.get("contrast_ratio"), reg.get("required"))})
    loud = qa.get("loudness") or {}
    summary = {
        "passed": qa.get("passed"),
        "hard_failures": qa.get("hard_failures") or [],
        "warnings": qa.get("warnings") or [],
        "integrated_lufs": loud.get("integrated_lufs"),
        "true_peak_dbtp": loud.get("true_peak_dbtp"),
        "loudness_pass": loud.get("pass"),
        "min_margin_pct": em.get("min_margin_pct"),
        "min_margin_at_sec": em.get("min_margin_at_sec"),
        "frozen_streaks": len(temporal.get("frozen_streaks") or []),
        "empty_canvas_streaks": len(temporal.get("empty_canvas_streaks") or []),
        "flicker_events": len(temporal.get("flicker_events") or []),
    }
    markers = [m for m in markers if m.get("start_sec") is not None]
    markers.sort(key=lambda m: float(m["start_sec"]))
    return {"markers": markers, "summary": summary}


class NotesStore:
    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.Lock()

    def load(self) -> dict:
        empty = {"schema": "motion-edit-lab.review-notes.v1", "notes": []}
        if not self.path.exists():
            return empty
        try:
            data = json.loads(self.path.read_text(encoding="utf-8") or "{}")
        except ValueError:
            return empty
        if isinstance(data, list):
            data = {"notes": data}
        data.setdefault("schema", "motion-edit-lab.review-notes.v1")
        data.setdefault("notes", [])
        return data

    def save(self, data: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)


def fmt_ts(t: float) -> str:
    t = max(0.0, float(t))
    m = int(t // 60)
    s = t - m * 60
    return "%02d:%06.3f" % (m, s)


def _fmt_pct(v) -> str:
    try:
        return "%.1f" % float(v)
    except (TypeError, ValueError):
        return "?"


class Studio:
    def __init__(self, video, qa, notes: Path):
        self.videos = {}
        if EXAMPLES_DIR.is_dir():
            for p in sorted(EXAMPLES_DIR.glob("*.mp4")):
                self.videos[p.name] = p.resolve()
        self.current = None
        if video is not None:
            video = video.resolve()
            key = video.name
            if key in self.videos and self.videos[key] != video:
                key = "%s/%s" % (video.parent.name, video.name)
            self.videos[key] = video
            self.current = key
        elif self.videos:
            self.current = next(iter(self.videos))
        self.qa_path = qa
        self.notes = NotesStore(notes)
        self.probe_cache = {}

    def video_path(self, key):
        if key:
            return self.videos.get(key)
        if self.current:
            return self.videos.get(self.current)
        return None

    def load_qa(self):
        if self.qa_path and self.qa_path.exists():
            try:
                qa = qa_markers(json.loads(self.qa_path.read_text(encoding="utf-8")))
                qa["file"] = self.qa_path.name
                return qa
            except ValueError:
                return {"markers": [], "summary": {}, "error": "QA report is not valid JSON"}
        return None

    def info(self) -> dict:
        vids = [{"id": key, "name": p.name, "example": p.parent == EXAMPLES_DIR.resolve()}
                for key, p in self.videos.items()]
        cur = None
        if self.current and self.current in self.videos:
            if self.current not in self.probe_cache:
                self.probe_cache[self.current] = probe_video(self.videos[self.current])
            cur = dict(self.probe_cache[self.current])
            cur["id"] = self.current
        return {
            "video": cur,
            "videos": vids,
            "qa": self.load_qa(),
            "notes_file": self.notes.path.name,
            "categories": list(CATEGORIES),
            "gallery_url": "/gallery/",
        }

    def export_prompt(self, video_key=None) -> str:
        data = self.notes.load()
        notes = list(data.get("notes", []))
        if video_key:
            notes = [n for n in notes if not n.get("video") or n.get("video") == video_key]
        notes.sort(key=lambda n: (str(n.get("video") or ""), float(n.get("time_sec") or 0)))
        target = video_key or self.current
        lines = ["# Revision request", ""]
        lines.append("Video: `%s`" % (Path(target).name if target else "(no video)"))
        lines.append("Review pins: %d" % len(notes))
        summ = (self.load_qa() or {}).get("summary") or {}
        if summ.get("integrated_lufs") is not None:
            lines.append("QA loudness: %s LUFS integrated, true peak %s dBTP" % (
                summ.get("integrated_lufs"), summ.get("true_peak_dbtp")))
        for f in summ.get("hard_failures") or []:
            lines.append("QA hard failure: %s" % f)
        for w in summ.get("warnings") or []:
            lines.append("QA warning: %s" % w)
        lines.append("")
        if not notes:
            lines.append("No review pins yet. Click a frame in the review studio to add one.")
            lines.append("")
        for i, n in enumerate(notes, 1):
            t = float(n.get("time_sec") or 0)
            fps = float(n.get("fps") or 30)
            frame = n.get("frame")
            if frame is None:
                frame = int(t * fps + 1e-3)
            lines.append("## %d. %s at %s (frame %s)" % (
                n.get("number") or i, str(n.get("category") or "other").capitalize(), fmt_ts(t), frame))
            lines.append("")
            lines.append("- Time: %.3f s" % t)
            lines.append("- Frame: %s (%.3f fps)" % (frame, fps))
            lines.append("- Position: x %s%%, y %s%% of the frame" % (_fmt_pct(n.get("x_pct")), _fmt_pct(n.get("y_pct"))))
            lines.append("- Category: %s" % (n.get("category") or "other"))
            if n.get("video"):
                lines.append("- Video: `%s`" % Path(str(n["video"])).name)
            lines.append("- Fix requested: %s" % (str(n.get("note") or "").strip() or "(no note)"))
            lines.append("")
        lines.append("Please apply each fix at the listed timestamp and position, keep everything else unchanged, "
                     "then re-render and run the QA audit again.")
        return "\n".join(lines) + "\n"


def _clean_note(payload: dict, existing=None) -> dict:
    note = dict(existing or {})
    for key in ("x_pct", "y_pct", "time_sec", "fps"):
        if key in payload and payload[key] is not None:
            note[key] = round(float(payload[key]), 3)
    if payload.get("frame") is not None:
        note["frame"] = int(payload["frame"])
    elif "frame" not in note or (existing is not None and "time_sec" in payload):
        note["frame"] = int(float(note.get("time_sec") or 0) * float(note.get("fps") or 30) + 1e-3)
    if "category" in payload:
        cat = str(payload["category"]).lower().strip()
        note["category"] = cat if cat in CATEGORIES else "other"
    note.setdefault("category", "other")
    if "note" in payload:
        note["note"] = str(payload["note"])
    note.setdefault("note", "")
    if payload.get("video"):
        note["video"] = str(payload["video"])
    for key in ("x_pct", "y_pct"):
        if key in note:
            note[key] = min(100.0, max(0.0, float(note[key])))
    return note


RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


class Handler(BaseHTTPRequestHandler):
    server_version = "MotionEditLabReviewStudio/1.0"
    studio = None

    def log_message(self, fmt, *args):
        if os.environ.get("REVIEW_STUDIO_VERBOSE"):
            super().log_message(fmt, *args)

    def send_bytes(self, body: bytes, ctype: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, obj, status: int = 200):
        self.send_bytes(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

    def send_error_json(self, status: int, msg: str):
        self.send_json({"error": msg}, status)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def serve_file(self, path: Path, allow_range: bool = True):
        if not path.is_file():
            self.send_error_json(404, "not found")
            return
        suffix = path.suffix.lower()
        ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        if suffix in (".mp4", ".m4v"):
            ctype = "video/mp4"
        elif suffix == ".js":
            ctype = "text/javascript; charset=utf-8"
        elif suffix in (".html", ".css", ".md"):
            ctype += "; charset=utf-8"
        size = path.stat().st_size
        rng = self.headers.get("Range") if allow_range else None
        start, end = 0, size - 1
        status = 200
        if rng:
            m = RANGE_RE.match(rng.strip())
            bad = not m or (m.group(1) == "" and m.group(2) == "")
            if not bad:
                if m.group(1) == "":
                    start = max(0, size - int(m.group(2)))
                else:
                    start = int(m.group(1))
                    if m.group(2):
                        end = min(int(m.group(2)), size - 1)
                bad = start >= size or start > end
            if bad:
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % size)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            status = 206
        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(path, "rb") as fh:
            fh.seek(start)
            remaining = length
            while remaining > 0:
                chunk = fh.read(min(256 * 1024, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    break
                remaining -= len(chunk)

    @staticmethod
    def safe_child(base: Path, rel: str):
        rel = urllib.parse.unquote(rel).lstrip("/")
        target = (base / rel).resolve() if rel else base.resolve()
        try:
            target.relative_to(base.resolve())
        except ValueError:
            return None
        return target

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        st = self.studio
        if path in ("/", "/index.html", "/studio", "/studio/"):
            self.serve_file(STUDIO_DIR / "index.html", allow_range=False)
        elif path == "/gallery":
            self.send_response(302)
            self.send_header("Location", "/gallery/")
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif path.startswith("/gallery/"):
            target = self.safe_child(GALLERY_DIR, path[len("/gallery/"):] or "index.html")
            if target and target.is_dir():
                target = target / "index.html"
            if target is None:
                self.send_error_json(403, "forbidden")
            else:
                self.serve_file(target, allow_range=False)
        elif path.startswith("/studio/"):
            target = self.safe_child(STUDIO_DIR, path[len("/studio/"):])
            if target is None:
                self.send_error_json(403, "forbidden")
            else:
                self.serve_file(target)
        elif path == "/video" or path.startswith("/video/"):
            key = query.get("id", [None])[0]
            if path.startswith("/video/") and len(path) > len("/video/"):
                key = urllib.parse.unquote(path[len("/video/"):])
            vp = st.video_path(key)
            if vp is None:
                self.send_error_json(404, "video not found")
            else:
                self.serve_file(vp)
        elif path == "/api/info":
            self.send_json(st.info())
        elif path == "/api/videos":
            self.send_json({"videos": st.info()["videos"], "current": st.current})
        elif path == "/api/notes":
            data = st.notes.load()
            vid = query.get("video", [None])[0]
            if vid:
                data = dict(data, notes=[n for n in data["notes"] if not n.get("video") or n.get("video") == vid])
            self.send_json(data)
        elif path == "/api/export-prompt":
            text = st.export_prompt(query.get("video", [None])[0])
            if query.get("format", ["md"])[0] == "json":
                self.send_json({"prompt": text})
            else:
                self.send_bytes(text.encode("utf-8"), "text/markdown; charset=utf-8")
        elif path == "/favicon.ico":
            self.send_bytes(b"", "image/x-icon", 204)
        else:
            self.send_error_json(404, "not found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        st = self.studio
        try:
            payload = self.read_json()
        except ValueError:
            self.send_error_json(400, "invalid JSON")
            return
        if not isinstance(payload, dict):
            self.send_error_json(400, "expected a JSON object")
            return
        if parsed.path == "/api/select":
            key = str(payload.get("video") or "")
            if key not in st.videos:
                self.send_error_json(404, "unknown video")
                return
            st.current = key
            self.send_json(st.info())
            return
        if parsed.path != "/api/notes":
            self.send_error_json(404, "not found")
            return
        try:
            with st.notes.lock:
                data = st.notes.load()
                notes = data["notes"]
                nid = payload.get("id")
                if nid:
                    for i, n in enumerate(notes):
                        if str(n.get("id")) == str(nid):
                            updated = _clean_note(payload, n)
                            updated["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                            notes[i] = updated
                            st.notes.save(data)
                            self.send_json({"note": updated, "notes": notes})
                            return
                    self.send_error_json(404, "note not found")
                    return
                note = _clean_note(payload)
                note.setdefault("video", st.current)
                note["id"] = uuid.uuid4().hex[:10]
                note["number"] = max([int(n.get("number") or 0) for n in notes] or [0]) + 1
                note["created_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                notes.append(note)
                st.notes.save(data)
                self.send_json({"note": note, "notes": notes}, 201)
        except (TypeError, ValueError) as exc:
            self.send_error_json(400, "invalid note: %s" % exc)

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        st = self.studio
        m = re.match(r"^/api/notes/([^/]+)$", parsed.path)
        if not m:
            self.send_error_json(404, "not found")
            return
        nid = urllib.parse.unquote(m.group(1))
        with st.notes.lock:
            data = st.notes.load()
            before = len(data["notes"])
            data["notes"] = [n for n in data["notes"] if str(n.get("id")) != nid]
            if len(data["notes"]) == before:
                self.send_error_json(404, "note not found")
                return
            st.notes.save(data)
        self.send_json({"deleted": nid, "notes": data["notes"]})


def make_server(studio: Studio, host: str, port: int) -> ThreadingHTTPServer:
    handler = type("StudioHandler", (Handler,), {"studio": studio})
    httpd = ThreadingHTTPServer((host, port), handler)
    httpd.daemon_threads = True
    return httpd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Local click-the-frame review studio for motion videos")
    ap.add_argument("video", nargs="?", help="video to review (default: first MP4 in examples/)")
    ap.add_argument("--qa", help="qa_audit.py JSON report; its flags appear as timeline markers")
    ap.add_argument("--notes", default="review_notes.json", help="notes JSON file (default ./review_notes.json)")
    ap.add_argument("--port", type=int, default=8765, help="port (default 8765, 0 picks a free port)")
    ap.add_argument("--host", default="127.0.0.1", help="bind address (default 127.0.0.1)")
    ap.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    args = ap.parse_args(argv)

    video = None
    if args.video:
        video = Path(args.video)
        if not video.is_file():
            print("error: video not found: %s" % args.video, file=sys.stderr)
            return 2
    qa = Path(args.qa) if args.qa else None
    if qa and not qa.is_file():
        print("error: QA report not found: %s" % args.qa, file=sys.stderr)
        return 2
    if not (STUDIO_DIR / "index.html").is_file():
        print("error: studio/index.html is missing", file=sys.stderr)
        return 2

    studio = Studio(video, qa, Path(args.notes))
    try:
        httpd = make_server(studio, args.host, args.port)
    except OSError as exc:
        print("error: cannot bind %s:%d: %s" % (args.host, args.port, exc), file=sys.stderr)
        return 2
    port = httpd.server_address[1]
    host = "127.0.0.1" if args.host == "0.0.0.0" else args.host
    url = "http://%s:%d/" % (host, port)
    print("Review studio: %s" % url, flush=True)
    print("Technique gallery: %sgallery/" % url, flush=True)
    print("Notes file: %s" % Path(args.notes).resolve(), flush=True)
    if studio.current:
        print("Video: %s" % studio.videos[studio.current].name, flush=True)
    if not args.no_browser:
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
