#!/usr/bin/env python3
"""Tests for the technique library, gallery builder, and review studio.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from html.parser import HTMLParser

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO, "scripts")
LIBRARY = os.path.join(REPO, "library", "techniques.json")
GALLERY = os.path.join(REPO, "gallery", "index.html")
TOKYO = os.path.join(REPO, "examples", "01-motion-graphics-tokyo-rail.mp4")

EM_DASH = "\u2014"
BANNED = ("godsm" + "ercy", "open" + "sea", "cry" + "pto")
LOCAL_PATH = "/work" + "space/"


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class _TagCheck(HTMLParser):
    VOID = {"meta", "link", "br", "img", "input", "hr", "circle", "path", "source"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append("unexpected </%s> (open: %s)" % (tag, self.stack[-3:]))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


class LibraryTests(unittest.TestCase):
    def test_library_has_83_families_and_is_public_safe(self):
        raw = read_text(LIBRARY)
        lib = json.loads(raw)
        fams = lib["families"]
        self.assertEqual(len(fams), 83)
        self.assertEqual(lib.get("family_count"), 83)
        self.assertEqual(len({f["id"] for f in fams}), 83)
        for f in fams:
            for key in ("id", "name", "category", "cluster", "description", "why_it_works",
                        "timing_pacing", "use_when", "avoid_when", "preview", "prompt"):
                self.assertTrue(str(f.get(key, "")).strip(), "%s missing %s" % (f.get("id"), key))
            for e in f["examples"]:
                self.assertTrue(e["url"].startswith("http"), e["url"])
        self.assertNotIn(EM_DASH, raw)
        low = raw.lower()
        for b in BANNED:
            self.assertNotIn(b, low)
        self.assertNotIn(LOCAL_PATH, raw)


class GalleryTests(unittest.TestCase):
    def test_build_gallery_runs_and_contains_all_families(self):
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "index.html")
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "build_gallery.py"), "--out", out],
                               capture_output=True, text=True, cwd=REPO)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            html = read_text(out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        lib = json.loads(read_text(LIBRARY))
        m = re.search(r'<script type="application/json" id="library-data">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        embedded = json.loads(m.group(1).replace("<\\/", "</"))
        self.assertEqual(len(embedded["families"]), 83)
        for f in lib["families"]:
            self.assertIn('"id": "%s"' % f["id"], m.group(1))
        pm = re.search(r'<script type="application/json" id="preview-data">(.*?)</script>', html, re.S)
        previews = json.loads(pm.group(1).replace("<\\/", "</"))
        for f in lib["families"]:
            self.assertIn(f["preview"], previews, f["id"])
        self.assertIn("83 technique families", html)
        self.assertIn('id="search"', html)
        self.assertIn('id="pills"', html)
        self.assertIn('id="theme"', html)
        self.assertNotIn(EM_DASH, html)
        checker = _TagCheck()
        checker.feed(html)
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])

    def test_committed_gallery_is_up_to_date(self):
        self.assertTrue(os.path.isfile(GALLERY))
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "index.html")
            subprocess.run([sys.executable, os.path.join(SCRIPTS, "build_gallery.py"), "--out", out],
                           capture_output=True, text=True, cwd=REPO, check=True)
            self.assertEqual(read_text(out), read_text(GALLERY),
                             "gallery/index.html is stale; run python3 scripts/build_gallery.py")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_check_mode(self):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "build_gallery.py"), "--check"],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("83 families", p.stdout)


def http(url, method="GET", data=None, headers=None):
    body = None
    hdrs = dict(headers or {})
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.notes = os.path.join(cls.tmp, "review_notes.json")
        cls.proc = subprocess.Popen(
            [sys.executable, os.path.join(SCRIPTS, "review_studio.py"), TOKYO,
             "--notes", cls.notes, "--port", "0", "--no-browser"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=REPO)
        cls.base = None
        deadline = time.time() + 20
        while time.time() < deadline:
            line = cls.proc.stdout.readline()
            if not line:
                break
            m = re.search(r"Review studio: (http://\S+?)/?\s*$", line)
            if m:
                cls.base = m.group(1).rstrip("/")
                break
        if not cls.base:
            cls.proc.kill()
            raise RuntimeError("review studio did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
        if cls.proc.stdout:
            cls.proc.stdout.close()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_01_root_serves_studio(self):
        status, headers, body = http(self.base + "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("Content-Type", ""))
        text = body.decode("utf-8")
        self.assertIn("Review Studio", text)
        self.assertIn("Copy Revision Prompt", text)
        self.assertNotIn(EM_DASH, text)

    def test_02_gallery_served(self):
        status, headers, body = http(self.base + "/gallery/")
        self.assertEqual(status, 200)
        self.assertIn("Technique Gallery", body.decode("utf-8"))

    def test_03_info(self):
        status, _, body = http(self.base + "/api/info")
        self.assertEqual(status, 200)
        info = json.loads(body)
        self.assertEqual(info["video"]["file"], "01-motion-graphics-tokyo-rail.mp4")
        self.assertEqual(info["video"]["width"], 1920)
        self.assertAlmostEqual(info["video"]["fps"], 30.0, places=2)
        self.assertGreaterEqual(len(info["videos"]), 5)
        self.assertEqual(info["categories"], ["timing", "layout", "copy", "audio", "motion", "other"])

    def test_04_video_range(self):
        status, headers, body = http(self.base + "/video", headers={"Range": "bytes=0-1023"})
        self.assertEqual(status, 206)
        self.assertEqual(len(body), 1024)
        size = os.path.getsize(TOKYO)
        self.assertEqual(headers.get("Content-Range"), "bytes 0-1023/%d" % size)
        self.assertEqual(headers.get("Accept-Ranges"), "bytes")
        status, headers, body = http(self.base + "/video")
        self.assertEqual(status, 200)
        self.assertEqual(len(body), size)
        status, _, _ = http(self.base + "/video", headers={"Range": "bytes=%d-" % (size + 10)})
        self.assertEqual(status, 416)

    def test_05_notes_lifecycle_and_export(self):
        pin = {"x_pct": 42.5, "y_pct": 18.0, "time_sec": 3.2, "frame": 96,
               "category": "timing", "note": "Hold the title two frames longer."}
        status, _, body = http(self.base + "/api/notes", "POST", pin)
        self.assertEqual(status, 201, body)
        saved = json.loads(body)["note"]
        nid = saved["id"]
        self.assertEqual(saved["number"], 1)

        status, _, body = http(self.base + "/api/notes")
        self.assertEqual(status, 200)
        notes = json.loads(body)["notes"]
        match = [n for n in notes if n["id"] == nid]
        self.assertEqual(len(match), 1)
        for key, val in pin.items():
            self.assertEqual(match[0][key], val)
        with open(self.notes, encoding="utf-8") as fh:
            on_disk = json.load(fh)
        self.assertTrue(any(n["id"] == nid for n in on_disk["notes"]))

        status, _, body = http(self.base + "/api/notes", "POST",
                              {"id": nid, "note": "Hold the title four frames longer.", "category": "motion"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["note"]["note"], "Hold the title four frames longer.")

        status, headers, body = http(self.base + "/api/export-prompt")
        self.assertEqual(status, 200)
        prompt = body.decode("utf-8")
        self.assertIn("00:03.200", prompt)
        self.assertIn("frame 96", prompt)
        self.assertIn("Hold the title four frames longer.", prompt)
        self.assertIn("x 42.5%", prompt)
        self.assertNotIn(EM_DASH, prompt)

        status, _, body = http(self.base + "/api/notes/" + nid, "DELETE")
        self.assertEqual(status, 200)
        status, _, body = http(self.base + "/api/notes")
        self.assertFalse(any(n["id"] == nid for n in json.loads(body)["notes"]))
        status, _, _ = http(self.base + "/api/notes/" + nid, "DELETE")
        self.assertEqual(status, 404)

    def test_06_select_example_and_bad_paths(self):
        status, _, body = http(self.base + "/api/select", "POST", {"video": "05-launch-video-arc-studio-9x16.mp4"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["video"]["height"], 1920)
        status, _, body = http(self.base + "/api/select", "POST", {"video": "01-motion-graphics-tokyo-rail.mp4"})
        self.assertEqual(status, 200)
        status, _, _ = http(self.base + "/gallery/../README.md")
        self.assertIn(status, (403, 404))
        status, _, _ = http(self.base + "/does-not-exist")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
