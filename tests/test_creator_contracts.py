"""Offline, synthetic cases for the editorial checks. No publication or media claims."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
VIDEO = SKILLS / "produce-social-video"
ARTICLE = SKILLS / "wechat-article-studio"


class ContractTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False)
        path.write_text(content, encoding="utf-8")
        return path

    def cli(self, skill, script, *args, error=None):
        result = subprocess.run(
            [sys.executable, "-B", str(skill / "scripts" / script), *map(str, args)],
            cwd=self.root, capture_output=True, text=True,
        )
        output = result.stdout + result.stderr
        if error is None:
            self.assertEqual(result.returncode, 0, output)
        else:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(error, output)
        return result.stdout

    def test_locked_copy_and_voice_queue(self):
        data = json.loads((VIDEO / "assets/approved-brief.example.json").read_text())
        original = self.write("original.txt", "有两台机器。\n猜猜哪台先停？")
        text = original.read_text()
        pre = data["preproduction"]
        pre.update(copy_mode="locked", original_sha256=hashlib.sha256(original.read_bytes()).hexdigest())
        pre["artifacts"]["original"] = original.name
        self.write("preproduction-plan.md", "Synthetic test plan")
        self.write(pre["artifacts"]["script"], text.replace("\n", ""))
        brief = self.write("brief.json", data)
        command = [VIDEO, "public_preflight.py", "brief", brief]
        bindings = json.loads(self.cli(*command, "--bindings"))
        # Test fixture only. Never use this synthetic review for production.
        record = dict(bindings=bindings, decision="advance", independent=True, unresolved=[])
        for field in ("author", "reviewer", "comparison", "new_evidence", "source_locator",
                      "why_now", "opening", "first_exit", "payoff", "forward_to", "countercase"):
            record[field] = "test fixture " + field
        self.write("brief.review.json", record)
        self.cli(VIDEO, "validate_brief.py", brief)
        queue = self.write("queue.txt", text)
        self.cli(*command, "--tts-text", queue)
        self.write("queue.txt", "有两台机器。")
        self.cli(*command, "--tts-text", queue, error="TTS queue differs")
        self.write(pre["artifacts"]["script"], "有三台机器。")
        self.cli(VIDEO, "init_project.py", "project", "--brief-file", brief, "--confirmed",
                 "--subject", data["editorial"]["topic"], error="locked narration differs")
        self.assertFalse((self.root / "project").exists())
        pre["copy_mode"] = "rewrite"
        self.write("brief.json", data)
        self.cli(*command, error="rewrite_authorization")
        pre["rewrite_authorization"] = "Test only, change one number."
        self.write("brief.json", data)
        self.cli(*command, error="stale editorial")

    def test_caption_timing_and_languages(self):
        cue = {"start": 0, "end": 3, "zh": "工厂开门了。", "en": "The factory opened."}
        path = self.write("sample.json", [cue])
        cmd = [VIDEO, "validate_caption_semantics.py", "--strict", "--bilingual",
               "--require-timing", path]
        self.cli(*cmd)
        for field, value, error in (("zh", "", "missing-language"), ("en_start", 1, "unsynced"),
                                    ("zh", "工厂\n开门", "explicit-line-break")):
            with self.subTest(field=field, value=value):
                self.write(path.name, [{**cue, field: value}])
                self.cli(*cmd, error=error)

    def test_article_scores_and_review_binding(self):
        body = "---\ntype: article\nchannel: wechat\nstatus: draft\ntitle: 测试\ndescription: "
        body += "测试" * 35 + "\ncover: covers/甲-封面.png\ncover_text: 测试封面\n---\n测试正文"
        article = self.write("甲-正文.md", body)
        for name in ("甲-发布信息.md", "covers/甲-封面.png", "covers/prompts/甲-封面提示词.md"):
            self.write(name, "nonempty fixture for structural validation only")
        doc = (ARTICLE / "references/content-quality-gate.md").read_text()
        template = doc.split("```md\n")[1].split("```")[0]
        template = template.replace("<哈希>", hashlib.sha256(article.read_bytes()).hexdigest())
        template = template.replace("<轮次>", "1").replace("<分数>", "80").replace("<状态>", "PASS")
        cmd = [ARTICLE, "validate_package.py", self.root]

        def score(values):
            card = template.replace("<合计>", str(sum(values)))
            for index, value in enumerate(values):
                card = card.replace("<分>", str(value), 1).replace("<证据>", f"fixture {index}", 1)
            self.write("甲-内容自检.md", card)

        for i, label in enumerate(("标题与首屏兑现", "持续阅读", "阅读爽感与作者判断", "自然传播", "证据与边界")):
            with self.subTest(dimension=label):
                points = [20] * 5
                points[i] = 15
                score(points)
                self.cli(*cmd, error=label)
        score([16, 17, 17, 17, 17])
        self.cli(*cmd, error="公众号总分")
        score([17] * 5)
        self.cli(*cmd)
        self.write(article.name, body + "修改")
        self.cli(*cmd, error="正文SHA256")


if __name__ == "__main__":
    unittest.main()
