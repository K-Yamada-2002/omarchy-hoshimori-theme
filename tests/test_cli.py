from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CommandLineTest(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", "sky/kasane.py", *args],
                              cwd=ROOT, text=True, capture_output=True)

    def test_help_and_status(self):
        help_text = self.cli("--help")
        self.assertEqual(help_text.returncode, 0)
        self.assertIn("preview a wallpaper offline", help_text.stdout)
        report = self.cli("status", "--config", "sky/location.toml",
                          "--at", "2026-12-24T21:45+09:00")
        self.assertEqual(report.returncode, 0, report.stderr)
        for label in ("Sun", "Moon", "Azimuth", "Altitude", "Illuminated"):
            self.assertIn(label, report.stdout)

    def test_preview_requires_destination(self):
        result = self.cli("preview")
        self.assertEqual(result.returncode, 2)
        self.assertIn("preview requires --output", result.stderr)
