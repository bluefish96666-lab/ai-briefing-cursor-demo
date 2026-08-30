import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DryRunSmokeTests(unittest.TestCase):
    def test_cli_markdown_contains_must_read_heading(self):
        result = subprocess.run(
            [
                sys.executable,
                "briefing.py",
                "--dry-run",
                "--no-history",
                "--format",
                "markdown",
                "--no-save",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## 今日必须看", result.stdout)

    def test_cli_html_contains_navigation_shell(self):
        result = subprocess.run(
            [
                sys.executable,
                "briefing.py",
                "--dry-run",
                "--no-history",
                "--format",
                "html",
                "--no-save",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('id="briefing-search"', result.stdout)
        self.assertIn("栏目导航", result.stdout)
        self.assertIn("AI 产业链全景", result.stdout)


if __name__ == "__main__":
    unittest.main()
