import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "daily-briefing"


class CursorSkillTests(unittest.TestCase):
    def test_root_and_skill_describe_two_stage_rule(self):
        root_skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        bundled = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

        for text in (root_skill, bundled, agents):
            self.assertIn("生成今日早报", text)
            self.assertIn("daily briefing", text)
            self.assertIn("dry-run", text)
            self.assertIn("不得", text)
            self.assertTrue(
                "候选包" in text or "候选" in text,
                "skill should mention the candidate packet",
            )
            self.assertIn("Telegram", text)

        self.assertIn("$daily-briefing", root_skill)
        self.assertIn("$daily-briefing", bundled)
        self.assertIn("Python", agents)

    def test_runner_is_local_and_portable(self):
        runner = SKILL_DIR / "scripts" / "run-daily-briefing.sh"
        source = runner.read_text(encoding="utf-8")

        self.assertTrue(os.access(runner, os.X_OK))
        self.assertNotIn("/Users/rion", source)
        self.assertNotIn("ai-daily-briefing.git", source)
        self.assertNotIn("git clone", source)
        self.assertIn("briefing.py", source)

    def test_runner_generates_markdown_in_dry_run(self):
        runner = SKILL_DIR / "scripts" / "run-daily-briefing.sh"
        result = subprocess.run(
            [
                "bash",
                str(runner),
                "--dry-run",
                "--no-history",
                "--no-save",
                "--format",
                "markdown",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# Rion 每日早报", result.stdout)
        self.assertIn("## 今日必须看", result.stdout)
        self.assertIn("## AI 产业链全景", result.stdout)
        self.assertIn("](", result.stdout)

    def test_runner_writes_both_formats_by_default(self):
        runner = SKILL_DIR / "scripts" / "run-daily-briefing.sh"
        with tempfile.TemporaryDirectory() as tmpdir:
            env = os.environ.copy()
            env["DAILY_BRIEFING_OUTPUT_DIR"] = tmpdir
            result = subprocess.run(
                ["bash", str(runner), "--dry-run", "--no-history"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=180,
                env=env,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            md_files = list(Path(tmpdir).glob("briefing_*.md"))
            html_files = list(Path(tmpdir).glob("briefing_*.html"))
            self.assertEqual(len(md_files), 1)
            self.assertEqual(len(html_files), 1)
            markdown = md_files[0].read_text(encoding="utf-8")
            html = html_files[0].read_text(encoding="utf-8")
            self.assertIn("## 今日必须看", markdown)
            self.assertIn("briefing-search", html)
            self.assertIn("栏目导航", html)

    def test_markdown_to_html_renderer_is_portable(self):
        renderer = SKILL_DIR / "scripts" / "render-briefing-html.py"
        source = renderer.read_text(encoding="utf-8")

        self.assertTrue(os.access(renderer, os.X_OK))
        self.assertNotIn("/Users/rion", source)
        self.assertNotIn(".codex", source)
        self.assertIn("briefing_html", source)

        with tempfile.TemporaryDirectory() as tmpdir:
            markdown = Path(tmpdir) / "briefing.md"
            output = Path(tmpdir) / "briefing.html"
            markdown.write_text(
                "# AI 简报\n\n## 今日必须看\n\n"
                "1. [官方更新](https://example.com)\n\n"
                "   示例公司发布了新功能。\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    "python3",
                    str(renderer),
                    str(markdown),
                    "--output-file",
                    str(output),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.is_file())
            self.assertIn("briefing-search", output.read_text(encoding="utf-8"))

    def test_summary_validator_accepts_specific_chinese_explanation(self):
        validator = SKILL_DIR / "scripts" / "validate-briefing.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            markdown = Path(tmpdir) / "briefing.md"
            markdown.write_text(
                "# 简报\n\n"
                "1. [Claude Code 更新](https://example.com/release)\n"
                "   Anthropic 修复了 MCP OAuth 重定向错误，Slack 等预注册客户端可以恢复登录。\n"
                "   `官方确认`\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                ["python3", str(validator), str(markdown)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("检查通过", result.stdout)

    def test_summary_validator_rejects_missing_or_generic_explanation(self):
        validator = SKILL_DIR / "scripts" / "validate-briefing.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            markdown = Path(tmpdir) / "briefing.md"
            markdown.write_text(
                "# 简报\n\n"
                "1. [产品更新](https://example.com/product)\n"
                "   来源：示例公司\n\n"
                "2. [行业新闻](https://example.com/news)\n"
                "   这条围绕行业新闻展开，可作为 AI 行业观察。\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                ["python3", str(validator), str(markdown)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 1)
        self.assertIn("只有元数据", result.stderr)
        self.assertIn("过于空泛", result.stderr)


if __name__ == "__main__":
    unittest.main()
