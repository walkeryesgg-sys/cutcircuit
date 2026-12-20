"""Behavioral and encoded-media regression tests; no claims of creative acceptance."""
import argparse
import copy
import importlib.util
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("clips", Path(__file__).resolve().parents[1] / "scripts/clips.py")
clips = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(clips)


def plan():
    return {"version": 1, "clip_id": "test", "title": "Test, not creative acceptance",
            "canvas": {"width": 320, "height": 180, "fps": 30},
            "editorial": {"viewer_reason": "test source selection", "promise": "red then blue",
                          "payoff": "blue appears", "share_reason": "technical regression",
                          "context_check": "synthetic source", "opening_choice": "red first",
                          "openings": [{"source_start": .5, "idea": "red first"},
                                       {"source_start": 4.5, "idea": "blue first"}]},
            "intervals": [{"start": .5, "end": 1.5, "why": "retain red"},
                          {"start": 4.5, "end": 5.5, "why": "retain blue", "join_reason": "omit green for test"}]}


def project():
    return {"version": 1, "source": {"path": "/unused", "sha256": "x", "duration": 6,
            "width": 320, "height": 180, "video_index": 0, "audio_index": 1},
            "cues": [{"id": "a", "start": .6, "end": 1.4, "text": "red", "translation": "红色"},
                     {"id": "b", "start": 4.6, "end": 5.4, "text": "blue", "translation": "蓝色"}]}


class DataTests(unittest.TestCase):
    def test_subtitle_map_after_omission(self):
        t = clips.compile_plan(project(), plan())
        self.assertEqual(t["total_frames"], 60)
        self.assertAlmostEqual(t["captions"][1]["start"], 1.1)
        self.assertEqual(t["captions"][1]["translation"], "蓝色")

    def test_cut_through_caption_rejected(self):
        p = plan()
        p["intervals"][0]["start"] = 1
        with self.assertRaisesRegex(clips.ClipError, "cuts through"):
            clips.compile_plan(project(), p)

    def test_unknown_edit_features_are_rejected(self):
        for key, value in (("speed", 2), ("mute", True), ("crop_mode", "track-face")):
            with self.subTest(key=key):
                p = plan()
                p["intervals"][0][key] = value
                with self.assertRaisesRegex(clips.ClipError, "unsupported fields"):
                    clips.compile_plan(project(), p)
        p = plan()
        p["music"] = "missing.mp3"
        with self.assertRaisesRegex(clips.ClipError, "unsupported fields"):
            clips.compile_plan(project(), p)

    def test_edited_cues_are_revalidated(self):
        p = project()
        p["cues"].insert(1, {"id": "c", "start": .7, "end": 1.2, "text": "overlap"})
        with self.assertRaisesRegex(clips.ClipError, "overlapping"):
            clips.compile_plan(p, plan())

    def test_source_clock_offset_rejected(self):
        p = project()
        p["source"].update(video_start=0, audio_start=.978667)
        with self.assertRaisesRegex(clips.ClipError, "common clock"):
            clips.compile_plan(p, plan())
        low_rate = plan()
        low_rate["canvas"]["fps"] = 1
        with self.assertRaisesRegex(clips.ClipError, "common clock"):
            clips.compile_plan(p, low_rate)

    def test_overlap_reorder_crop_and_nan_rejected(self):
        for mutation in ("overlap", "reorder", "crop", "nan", "bounds", "editorial"):
            with self.subTest(mutation=mutation):
                p = plan()
                if mutation == "overlap":
                    p["intervals"][1].update(start=1, end=1.5)
                    p["allow_reorder"] = True
                elif mutation == "reorder":
                    p["intervals"].reverse()
                    p["intervals"][1]["join_reason"] = "reorder"
                elif mutation == "crop":
                    p["intervals"][0]["crop"] = [0, 0, 320, 100]
                elif mutation == "nan":
                    p["intervals"][0]["start"] = float("nan")
                elif mutation == "bounds":
                    p["intervals"][1]["end"] = 7
                else:
                    del p["editorial"]["payoff"]
                with self.assertRaises(clips.ClipError):
                    clips.compile_plan(project(), p)

    def test_srt_offset_and_overlap(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "source.srt"
            path.write_text("1\n00:02:00,100 --> 00:02:01,100\nHello\n", encoding="utf-8")
            cues = clips.normalize_transcript(path, 6, 120)
            self.assertAlmostEqual(cues[0]["start"], .1)
            path.write_text("1\n00:00:00,100 --> 00:00:01,100\na\n\n2\n00:00:01,000 --> 00:00:02,000\nb", encoding="utf-8")
            with self.assertRaisesRegex(clips.ClipError, "overlap"):
                clips.normalize_transcript(path, 6)

    def test_ass_text_cannot_inject_tags(self):
        p = project()
        p["cues"][0]["text"] = r"{\pos(1,2)} test\Nfake"
        t = clips.compile_plan(p, plan())
        _, ass = clips.subtitles(t)
        self.assertNotIn(r"{\pos", ass)
        self.assertIn("｛＼pos", ass)

    def test_vtt_and_whisper_import(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "source.vtt"
            path.write_text("WEBVTT\n\n00:00.100 --> 00:01.000 align:start\n<c>Hello &amp; goodbye</c>\n", encoding="utf-8")
            self.assertEqual(clips.normalize_transcript(path, 6)[0]["text"], "Hello & goodbye")
            path = path.with_suffix(".json")
            path.write_text(json.dumps({"segments": [{"start": .1, "end": 1., "text": "hello", "words": []}]}))
            self.assertEqual(clips.normalize_transcript(path, 6)[0]["text"], "hello")


class EncodedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="clips test 中文 '")
        cls.root = Path(cls.temp.name)
        cls.source = cls.root / "source ' 中文.mp4"
        cmd = [clips.binary("ffmpeg"), "-hide_banner", "-v", "error", "-n"]
        for color in ("red", "green", "blue"):
            cmd += ["-f", "lavfi", "-i", f"color=c={color}:s=320x180:r=30:d=2"]
        cmd += ["-f", "lavfi", "-i", "aevalsrc=sin(2*PI*if(lt(t\\,2)\\,440\\,if(lt(t\\,4)\\,660\\,880))*t):s=48000:d=6",
                "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-map", "3:a",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "90", "-c:a", "aac", str(cls.source)]
        clips.run(cmd)
        p = project()
        p["source"].update(clips.stream_info(clips.probe(cls.source)))
        p["source"].update(path=str(cls.source), sha256=clips.digest(cls.source))
        cls.timeline = cls.root / "timeline.json"
        clips.write_json(cls.timeline, clips.compile_plan(p, plan()))
        cls.output = cls.root / "output ' 中文.mp4"
        cls.args = argparse.Namespace(timeline=str(cls.timeline), out=str(cls.output), burn_captions=False, reuse=False)
        cls.result = clips.render(cls.args)
        cls.receipt = Path(cls.result["receipt"])

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_exact_visual_order_after_seek(self):
        for at, channel in ((.5, 0), (1.5, 2)):
            raw = subprocess.run([clips.binary("ffmpeg"), "-v", "error", "-ss", str(at), "-i", str(self.output),
                                  "-frames:v", "1", "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                                 capture_output=True, check=True).stdout
            self.assertGreater(raw[channel], 180)
            self.assertLess(raw[(channel+1) % 3], 50)

    def test_audio_uses_same_source_ranges(self):
        for start, expected in ((.15, 440), (1.15, 880)):
            data = subprocess.run([clips.binary("ffmpeg"), "-v", "error", "-ss", str(start), "-i", str(self.output),
                                   "-t", "0.5", "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                                  capture_output=True, check=True).stdout
            samples = struct.unpack("<" + "h" * (len(data)//2), data)
            crossings = sum(a <= 0 < b for a, b in zip(samples, samples[1:]))
            frequency = crossings / (len(samples) / 8000)
            self.assertAlmostEqual(frequency, expected, delta=5)

    def test_qa_and_missing_release_evidence(self):
        report = self.root / "qa.json"
        result = clips.qa(argparse.Namespace(receipt=str(self.receipt), out=str(report)))
        self.assertTrue(result["passed"], result)
        review = self.root / "review.json"
        receipt = clips.read_json(self.receipt)
        clips.write_json(review, {"output_sha256": receipt["output_sha256"],
                                 "timeline_sha256": receipt["timeline_sha256"], "independent": True,
                                 "reviewer": "TEST FIXTURE; not actual review", "checks": {}})
        with self.assertRaisesRegex(clips.ClipError, "Review incomplete"):
            clips.release_check(argparse.Namespace(receipt=str(self.receipt), qa=str(report), review=str(review)))

    def test_reuse_no_overwrite_and_tamper(self):
        with self.assertRaisesRegex(clips.ClipError, "already exists"):
            clips.render(self.args)
        args = copy.copy(self.args)
        args.reuse = True
        self.assertTrue(clips.render(args)["reused"])
        receipt = clips.read_json(self.receipt)
        bad = self.root / "bad-receipt.json"
        receipt["output_sha256"] = "0" * 64
        clips.write_json(bad, receipt)
        with self.assertRaisesRegex(clips.ClipError, "output changed"):
            clips.verify_receipt(bad)

    def test_gallery_escapes_paths(self):
        gallery = self.root / "preview.html"
        clips.gallery(argparse.Namespace(receipts=[str(self.receipt)], out=str(gallery)))
        self.assertIn("%20", gallery.read_text())
        self.assertIn("controls", gallery.read_text())

    def test_burned_bilingual_and_portrait_crop(self):
        filters = clips.run([clips.binary("ffmpeg"), "-hide_banner", "-filters"]).stdout
        if not clips.re.search(r"\sass\s", filters):
            self.skipTest("Installed ffmpeg has no libass; capability explicitly unavailable")
        p = project()
        p["source"].update(clips.stream_info(clips.probe(self.source)))
        p["source"].update(path=str(self.source), sha256=clips.digest(self.source))
        edit = plan()
        edit["canvas"].update(width=180, height=320)
        for item in edit["intervals"]:
            item["crop"] = [110, 0, 100, 178]
        timeline = self.root / "portrait.json"
        clips.write_json(timeline, clips.compile_plan(p, edit))
        output = self.root / "portrait.mp4"
        result = clips.render(argparse.Namespace(timeline=str(timeline), out=str(output), burn_captions=True, reuse=False))
        self.assertTrue(clips.read_json(result["receipt"])["burn_captions"])
        info = clips.stream_info(clips.probe(output))
        self.assertEqual((info["width"], info["height"]), (180, 320))
        raw = subprocess.run([clips.binary("ffmpeg"), "-v", "error", "-ss", "0.5", "-i", str(output),
                              "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                             capture_output=True, check=True).stdout
        # Anti-aliasing and 4:2:0 chroma over red reduce the minimum channel at
        # this deliberately tiny output size; red itself has no bright G/B.
        white = sum(1 for i in range(0, len(raw), 3) if min(raw[i:i+3]) > 160)
        self.assertGreater(white, 10, "Encoded captions should contain visible white glyph pixels")


if __name__ == "__main__":
    unittest.main()
