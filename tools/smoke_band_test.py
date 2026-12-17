"""Tests for smoke_band.py's loader skip: it skips only the band and loader a smoke_skip_<loader>.<band> key names.

Usage: python -I tools/smoke_band_test.py   (from the repo root; CI runs it before the build)
Each case runs smoke_band.py in an empty directory with a made-up gradle.properties. There is no jar there, so a
smoke that isn't skipped stops at "expected exactly one jar" before it could download or start anything.
"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke_band.py")
SKIPPED = 3


def run(properties, band, loader):
    with tempfile.TemporaryDirectory() as root:
        with open(os.path.join(root, "gradle.properties"), "w", encoding="utf-8") as f:
            f.write(properties)
        result = subprocess.run([sys.executable, "-I", SCRIPT, "--band", band, "--loader", loader,
                                 "--work", os.path.join(root, "work")],
                                cwd=root, capture_output=True, text=True, timeout=60)
        return result.returncode, result.stdout + result.stderr


BASE = "band_label.26.3=26.3\nband_label.26.4=26.4\nsmoke_floor.26.3=26.3\nsmoke_floor.26.4=26.4\n"


class SmokeSkipTest(unittest.TestCase):
    def test_skips_the_named_band_and_loader(self):
        code, out = run(BASE + "smoke_skip_quilt.26.4=no Quilt build yet\n", "26.4", "quilt")
        self.assertEqual(SKIPPED, code, out)
        self.assertIn("SKIPPED: quilt on band 26.4: no Quilt build yet", out)

    def test_smokes_another_band(self):
        code, out = run(BASE + "smoke_skip_quilt.26.4=no Quilt build yet\n", "26.3", "quilt")
        self.assertNotEqual(SKIPPED, code, out)
        self.assertNotIn("SKIPPED", out)
        self.assertIn("expected exactly one jar", out)

    def test_smokes_another_loader(self):
        code, out = run(BASE + "smoke_skip_quilt.26.4=no Quilt build yet\n", "26.4", "fabric")
        self.assertNotEqual(SKIPPED, code, out)
        self.assertNotIn("SKIPPED", out)

    def test_an_empty_reason_does_not_skip(self):
        code, out = run(BASE + "smoke_skip_quilt.26.4=\n", "26.4", "quilt")
        self.assertNotEqual(SKIPPED, code, out)
        self.assertNotIn("SKIPPED", out)

    def test_no_key_does_not_skip(self):
        code, out = run(BASE, "26.4", "quilt")
        self.assertNotEqual(SKIPPED, code, out)
        self.assertNotIn("SKIPPED", out)


if __name__ == "__main__":
    unittest.main()
