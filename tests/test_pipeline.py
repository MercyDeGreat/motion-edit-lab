#!/usr/bin/env python3
"""Tests for Move #2: plugin/install manifests, skill frontmatter, and scripts/run_pipeline.py."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO, "scripts")
SKILLS = os.path.join(REPO, "skills")
PY = sys.executable


def load(rel):
    with open(os.path.join(REPO, rel)) as fh:
        return json.load(fh)


def frontmatter(path):
    with open(path) as fh:
        text = fh.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    data = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            data[k.strip()] = v
    return data


def ffprobe_streams(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    return json.loads(p.stdout)


class TestPluginManifests(unittest.TestCase):
    def test_claude_plugin_manifest(self):
        p = load(".claude-plugin/plugin.json")
        self.assertRegex(p["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertTrue(p.get("description"))
        self.assertRegex(p.get("version", ""), r"^\d+\.\d+\.\d+$")

    def test_claude_marketplace_manifest(self):
        m = load(".claude-plugin/marketplace.json")
        for key in ("name", "owner", "plugins"):
            self.assertIn(key, m)
        self.assertIn("name", m["owner"])
        self.assertTrue(m["plugins"])
        plugin = load(".claude-plugin/plugin.json")
        for entry in m["plugins"]:
            self.assertIn("name", entry)
            self.assertTrue(entry["source"].startswith("./"), entry["source"])
            root = os.path.join(REPO, entry["source"])
            self.assertTrue(os.path.isdir(os.path.join(root, "skills")))
        self.assertEqual(m["plugins"][0]["name"], plugin["name"])

    def test_codex_and_agent_plugin_manifests(self):
        c = load(".codex-plugin/plugin.json")
        self.assertEqual(c["name"], "motion-edit-lab")
        self.assertTrue(os.path.isdir(os.path.join(REPO, c["skills"])))
        a = load(".agents/plugins/marketplace.json")
        self.assertEqual(a["plugins"][0]["name"], "motion-edit-lab")
        self.assertEqual(a["plugins"][0]["source"]["path"], "./")
        g = load("plugin.json")
        self.assertEqual(g["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertRegex(g["name"], r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")

    def test_all_18_skill_frontmatters(self):
        dirs = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
        self.assertEqual(len(dirs), 18)
        for d in dirs:
            self.assertRegex(d, r"^[a-z0-9]+(-[a-z0-9]+)*$", d)
            fm = frontmatter(os.path.join(SKILLS, d, "SKILL.md"))
            self.assertIsNotNone(fm, d)
            self.assertTrue(fm.get("name"), d)
            self.assertTrue(fm.get("description"), d)
            self.assertLessEqual(len(fm["description"]), 1024, d)

    def test_readme_documents_install_commands(self):
        with open(os.path.join(REPO, "README.md")) as fh:
            readme = fh.read()
        for cmd in ("npx skills add MercyDeGreat/motion-edit-lab",
                    "/plugin marketplace add MercyDeGreat/motion-edit-lab",
                    "codex plugin marketplace add MercyDeGreat/motion-edit-lab"):
            self.assertIn(cmd, readme)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg required")
class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="mel_pipeline_")
        cls.out = os.path.join(cls.tmp, "sample")
        cls.usage = os.path.join(REPO, "audio", "usage_log.json")
        with open(cls.usage, "rb") as fh:
            cls.usage_before = fh.read()
        cls.proc = subprocess.run(
            [PY, os.path.join(SCRIPTS, "run_pipeline.py"), "--brief", os.path.join(SCRIPTS, "sample_brief.json"),
             "--out-dir", cls.out, "--no-log"], capture_output=True, text=True, timeout=900)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_pipeline_exit_and_outputs(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stdout + self.proc.stderr)
        for name in ("storyboard.json", "output.mp4", "qa_report.json", "contact_sheet.jpg",
                     "audio_selection.json", "pipeline_summary.json"):
            p = os.path.join(self.out, name)
            self.assertTrue(os.path.isfile(p), name)
            self.assertGreater(os.path.getsize(p), 0, name)

    def test_storyboard_structure(self):
        with open(os.path.join(self.out, "storyboard.json")) as fh:
            sb = json.load(fh)
        roles = [s["role"] for s in sb["shots"]]
        self.assertEqual(roles[0], "hook")
        self.assertIn("core", roles)
        self.assertEqual(roles[-2], "payoff")
        self.assertEqual(roles[-1], "end_card")
        self.assertGreaterEqual(sb["layout"]["safe_margin_pct"], 6.0)
        for a, b in zip(sb["shots"], sb["shots"][1:]):
            self.assertAlmostEqual(a["end"], b["start"], places=3)
        self.assertTrue(sb["audio_cues"])

    def test_output_streams_and_loudness(self):
        info = ffprobe_streams(os.path.join(self.out, "output.mp4"))
        kinds = {s["codec_type"]: s for s in info["streams"]}
        self.assertIn("video", kinds)
        self.assertIn("audio", kinds)
        v = kinds["video"]
        self.assertEqual(v["codec_name"], "h264")
        self.assertEqual(v["pix_fmt"], "yuv420p")
        self.assertEqual(v["r_frame_rate"], "30/1")
        self.assertEqual((v["width"], v["height"]), (1920, 1080))
        with open(os.path.join(self.out, "qa_report.json")) as fh:
            qa = json.load(fh)
        lufs = float(qa["loudness"]["integrated_lufs"])
        self.assertLessEqual(abs(lufs - (-14.0)), 1.5, lufs)
        self.assertLessEqual(float(qa["loudness"]["true_peak_dbtp"]), -1.0)

    def test_qa_gate_passes(self):
        with open(os.path.join(self.out, "qa_report.json")) as fh:
            qa = json.load(fh)
        self.assertTrue(qa["passed"], qa["hard_failures"])
        self.assertEqual(qa["hard_failures"], [])
        self.assertEqual(qa["edge_margin"]["hard_flag_count"], 0)
        self.assertGreaterEqual(qa["edge_margin"]["min_margin_pct"], 6.0)
        self.assertEqual(qa["temporal"]["empty_canvas_streaks"], [])
        interior = [s for s in qa["temporal"]["frozen_streaks"] if not s["end_card_hold"]]
        self.assertEqual(interior, [])
        p = subprocess.run([PY, os.path.join(SCRIPTS, "qa_audit.py"), os.path.join(self.out, "output.mp4"), "--quiet"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_no_log_keeps_usage_log_untouched(self):
        with open(self.usage, "rb") as fh:
            self.assertEqual(fh.read(), self.usage_before)
        with open(os.path.join(self.out, "audio_selection.json")) as fh:
            sel = json.load(fh)
        self.assertIsNone(sel["logged_project"])
        ids = [v["id"] for v in sel["stems"].values() if v]
        self.assertEqual(len(ids), len(set(ids)))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg required")
class TestPipelineVerticalNarration(unittest.TestCase):
    def test_vertical_with_voiceover_file_and_logging_to_temp_log(self):
        tmp = tempfile.mkdtemp(prefix="mel_pipeline_vo_")
        try:
            vo = os.path.join(tmp, "vo.wav")
            # synthetic 3 s "speech": tone bursts separated by short gaps
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            "sine=frequency=220:duration=3:sample_rate=48000",
                            "-af", "volume='if(lt(mod(t,0.6),0.45),0.6,0.0)':eval=frame", vo], check=True)
            usage_copy = os.path.join(tmp, "usage_log.json")
            shutil.copy(os.path.join(REPO, "audio", "usage_log.json"), usage_copy)
            out = os.path.join(tmp, "vertical")
            p = subprocess.run(
                [PY, os.path.join(SCRIPTS, "run_pipeline.py"), "--title", "Pocket Notes", "--subtitle",
                 "Capture ideas in a tap", "--format", "social", "--aspect", "9:16", "--duration", "8",
                 "--narration", "Capture every idea in a single tap.", "--vo-audio", vo,
                 "--usage-log", usage_copy, "--project-name", "test_vertical_vo", "--out-dir", out],
                capture_output=True, text=True, timeout=900)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            for name in ("storyboard.json", "output.mp4", "qa_report.json", "contact_sheet.jpg",
                         "captions.json", "captions.srt", "voiceover.wav"):
                self.assertTrue(os.path.isfile(os.path.join(out, name)), name)
            info = ffprobe_streams(os.path.join(out, "output.mp4"))
            v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
            self.assertEqual((v["width"], v["height"]), (1080, 1920))
            with open(os.path.join(out, "captions.json")) as fh:
                caps = json.load(fh)
            self.assertEqual(caps["engine"], "user-provided")
            self.assertEqual(len(caps["words"]), 7)
            starts = [w["start"] for w in caps["words"]]
            self.assertEqual(starts, sorted(starts))
            with open(os.path.join(out, "qa_report.json")) as fh:
                qa = json.load(fh)
            self.assertTrue(qa["passed"], qa["hard_failures"])
            self.assertGreaterEqual(qa["edge_margin"]["min_margin_pct"], 6.0)
            self.assertLessEqual(abs(float(qa["loudness"]["integrated_lufs"]) + 14.0), 1.5)
            with open(os.path.join(out, "pipeline_summary.json")) as fh:
                summary = json.load(fh)
            self.assertTrue(summary["sidechain_ducking"])
            with open(usage_copy) as fh:
                logged = json.load(fh)
            self.assertTrue(any(e["project"] == "test_vertical_vo" for e in logged["entries"]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_missing_title_is_usage_error(self):
        tmp = tempfile.mkdtemp(prefix="mel_pipeline_err_")
        try:
            p = subprocess.run([PY, os.path.join(SCRIPTS, "run_pipeline.py"), "--out-dir", tmp, "--no-log"],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertIn("title", p.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
