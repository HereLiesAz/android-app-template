#!/usr/bin/env python3
"""Test generated offline cache contents without requiring Gradle or a browser."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("prepare-pwa.py").resolve()


class PreparePwaTest(unittest.TestCase):
    def test_scoped_precache_and_content_version(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            site = root / "shared/build/dist/wasmJs/productionExecutable"
            site.mkdir(parents=True)
            for name, contents in {
                "index.html": "<html></html>",
                "templateApp.js": "console.log('one');",
                "app.wasm": "wasm fixture",
                "two words.txt": "asset",
            }.items():
                (site / name).write_text(contents, encoding="utf-8")

            def generate():
                subprocess.run([sys.executable, str(SCRIPT)], cwd=root, check=True)
                return (site / "service-worker.js").read_text(encoding="utf-8")

            first = generate()
            assets = json.loads(re.search(r"const ASSETS = (.*);", first).group(1))
            self.assertEqual(assets, [
                "./app.wasm", "./index.html", "./templateApp.js", "./two%20words.txt",
            ])
            self.assertIn("self.registration.scope + VERSION", first)
            self.assertTrue((site / ".nojekyll").is_file())
            self.assertEqual(first, generate())
            (site / "app.wasm").write_text("changed", encoding="utf-8")
            self.assertNotEqual(
                re.search(r"const VERSION = (.*);", first).group(1),
                re.search(r"const VERSION = (.*);", generate()).group(1),
            )

    def test_missing_distribution_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run(
                [sys.executable, str(SCRIPT)], cwd=temporary, capture_output=True
            )
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
