#!/usr/bin/env python3
"""Automated tests for the Motion Edit Lab scripts.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO, "scripts")
EXAMPLES = os.path.join(REPO, "examples")
AUDIO = os.path.join(REPO, "audio")

TOKYO = os.path.join(EXAMPLES, "01-motion-graphics-tokyo-rail.mp4")
OPTICA = os.path.join(EXAMPLES, "03-3d-animation-optica-lens.mp4")
ARC = os.path.join(EXAMPLES, "05-launch-video-arc-studio-9x16.mp4")


def run_script(name, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, name), *args],
                          capture_output=True, text=True, cwd=REPO)


class AudioPickerTests(unittest.TestCase):
    def test_verify_passes(self):
        p = run_script("audio_picker.py", "--verify", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        res = json.loads(p.stdout)
        self.assertTrue(res["ok"])
        self.assertEqual(res["overlaps"], 0)
        self.assertEqual(res["categories"], 14)
        self.assertGreaterEqual(res["manifest_stems"], 14)

    def test_manifest_paths_are_repo_relative_and_exist(self):
        with open(os.path.join(AUDIO, "manifest.json")) as fh:
            manifest = json.load(fh)
        for f in manifest["files"]:
            self.assertFalse(os.path.isabs(f["path"]), f["path"])
            self.assertTrue(f["path"].startswith("audio/stems/"), f["path"])
            self.assertTrue(os.path.isfile(os.path.join(REPO, f["path"])), f["path"])
            self.assertLess(os.path.getsize(os.path.join(REPO, f["path"])), 50 * 1024 * 1024)

    def test_category_selection(self):
        p = run_script("audio_picker.py", "--category", "05", "--count", "3", "--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        sel = json.loads(p.stdout)["selected"]
        self.assertEqual(len(sel), 3)
        for f in sel:
            self.assertTrue(f["category"].startswith("05"), f["category"])

    def test_exclude_used_and_log_project(self):
        tmp = tempfile.mkdtemp()
        try:
            usage = os.path.join(tmp, "usage_log.json")
            shutil.copy2(os.path.join(AUDIO, "usage_log.json"), usage)
            with open(usage) as fh:
                before = json.load(fh)
            used = {os.path.basename(x) for e in before["entries"] for x in e["files_used"]}

            p = run_script("audio_picker.py", "--usage-log", usage, "--type", "sfx",
                           "--exclude-used", "--count", "2", "--json")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            sel = json.loads(p.stdout)["selected"]
            self.assertEqual(len(sel), 2)
            for f in sel:
                self.assertNotIn(f["filename"], used)

            p = run_script("audio_picker.py", "--usage-log", usage, "--type", "sfx", "--exclude-used",
                           "--count", "2", "--log-project", "unit_test_project", "--json")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            logged = [f["filename"] for f in json.loads(p.stdout)["selected"]]

            with open(usage) as fh:
                after = json.load(fh)
            self.assertEqual(len(after["entries"]), len(before["entries"]) + 1)
            self.assertEqual(after["entries"][-1]["project"], "unit_test_project")

            p = run_script("audio_picker.py", "--usage-log", usage, "--type", "sfx",
                           "--exclude-used", "--count", "50", "--json")
            names = [f["filename"] for f in json.loads(p.stdout)["selected"]]
            for n in logged:
                self.assertNotIn(n, names)

            p = run_script("audio_picker.py", "--usage-log", usage, "--verify")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        finally:
            shutil.rmtree(tmp)

    def test_repo_usage_log_untouched_by_default_runs(self):
        with open(os.path.join(AUDIO, "usage_log.json")) as fh:
            usage = json.load(fh)
        self.assertNotIn("unit_test_project", [e["project"] for e in usage["entries"]])


class QAAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def audit(self, video, *extra):
        out = os.path.join(self.tmp, os.path.basename(video) + ".json")
        p = run_script("qa_audit.py", video, "--json", out, "--quiet", *extra)
        with open(out) as fh:
            return p, json.load(fh)

    def test_tokyo_rail_probe_and_loudness(self):
        p, r = self.audit(TOKYO)
        probe = r["probe"]
        self.assertEqual(probe["video"]["width"], 1920)
        self.assertEqual(probe["video"]["height"], 1080)
        self.assertEqual(probe["video"]["fps"], 30.0)
        self.assertEqual(probe["video"]["pix_fmt"], "yuv420p")
        self.assertIsNotNone(probe["audio"])
        self.assertAlmostEqual(probe["duration_sec"], 18.0, delta=0.1)
        loud = r["loudness"]
        self.assertTrue(loud["pass"], loud)
        self.assertAlmostEqual(loud["integrated_lufs"], -14.0, delta=1.5)
        self.assertLessEqual(loud["true_peak_dbtp"], -1.0)
        self.assertIn(p.returncode, (0, 1))
        self.assertEqual(r["passed"], p.returncode == 0)

    def test_tokyo_rail_contact_sheet(self):
        sheet = os.path.join(self.tmp, "tokyo_sheet.jpg")
        p = run_script("qa_audit.py", TOKYO, "--contact-sheet", sheet, "--grid", "4x3", "--quiet")
        self.assertIn(p.returncode, (0, 1))
        self.assertTrue(os.path.isfile(sheet))
        self.assertGreater(os.path.getsize(sheet), 10000)

    def test_optica_flags_lens_edge_touch_around_6_6s(self):
        p, r = self.audit(OPTICA, "--sample-fps", "5")
        edge = r["edge_margin"]
        hits = [s for s in edge["samples"]
                if not s.get("empty") and 6.0 <= s["time_sec"] <= 7.0
                and s["status"] == "hard" and "right" in s["sides_under_hard_pct"]]
        self.assertTrue(hits, "expected a right-edge hard flag between 6.0s and 7.0s: "
                        + json.dumps([s for s in edge["samples"] if 5.5 <= s["time_sec"] <= 7.5]))
        self.assertEqual(p.returncode, 1)
        self.assertFalse(r["passed"])
        self.assertTrue(any("edge margin" in f for f in r["hard_failures"]))

    def test_optica_default_sampling_flags_right_edge(self):
        _, r = self.audit(OPTICA)
        spans = [s for s in r["edge_margin"]["hard_flag_spans"]
                 if s["closest_side"] == "right" and s["start_sec"] <= 6.6 <= s["end_sec"] + 0.5]
        self.assertTrue(spans, r["edge_margin"]["hard_flag_spans"])

    def test_missing_file_exits_2(self):
        p = run_script("qa_audit.py", "does_not_exist.mp4")
        self.assertEqual(p.returncode, 2)


class AnalyzeVideoTests(unittest.TestCase):
    def test_arc_studio_analysis(self):
        tmp = tempfile.mkdtemp()
        try:
            p = run_script("analyze_video.py", ARC, "--out-dir", tmp)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with open(os.path.join(tmp, "stats.json")) as fh:
                r = json.load(fh)
            self.assertEqual(r["schema"], "motion-edit-lab.video-analysis.v1")
            self.assertAlmostEqual(r["metadata"]["duration_sec"], 15.0, delta=0.1)
            self.assertEqual(r["metadata"]["aspect"], "9:16")
            self.assertGreaterEqual(r["shot_stats"]["cut_count"], 3)
            self.assertGreater(r["shot_stats"]["median_shot_length_sec"], 0)
            self.assertGreater(r["shot_stats"]["cuts_per_minute"], 0)
            self.assertAlmostEqual(r["loudness"]["integrated_lufs"], -14.0, delta=1.5)
            self.assertIsNotNone(r["loudness"]["true_peak_dbtp"])
            self.assertIsNotNone(r["loudness"]["loudness_range_lu"])
            self.assertGreater(r["audio"]["onset_count"], 0)
            self.assertIsNotNone(r["cut_onset_sync"])
            sheet = os.path.join(tmp, "contact_sheet.jpg")
            self.assertTrue(os.path.isfile(sheet))
            self.assertGreater(os.path.getsize(sheet), 10000)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
