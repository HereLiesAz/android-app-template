#!/usr/bin/env python3
"""Test scripts/rename.py on a throwaway copy of the template (no Gradle needed)."""
import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
spec = importlib.util.spec_from_file_location("rename", HERE / "rename.py")
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)

UUID = "11111111-2222-4333-8444-555555555555"


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if (REPO / f).is_file()]


def copy_template(dest: Path) -> None:
    for rel in tracked_files():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, target)


class Validation(unittest.TestCase):
    def test_package(self):
        for ok in ("com.me.app", "a.b", "org.example.my_app2"):
            self.assertTrue(rn.valid_package(ok), ok)
        for bad in ("App", "com", "com.Me.app", "com.me.in", "com.me.class", "1com.me", "com..me", "com.me.", ""):
            self.assertFalse(rn.valid_package(bad), bad)

    def test_name_and_repository(self):
        self.assertTrue(rn.valid_name("My App"))
        for bad in ("", "  ", 'Say "hi"', "A & B", "<b>", "a\\b", "line\nbreak", "$HOME"):
            self.assertFalse(rn.valid_name(bad), bad)
        self.assertTrue(rn.valid_repository("me/my-app.2"))
        for bad in ("me", "me/", "/app", "a/b/c", "me/my app"):
            self.assertFalse(rn.valid_repository(bad), bad)

    def test_derived_names(self):
        self.assertEqual(rn.project_name("my cool app!"), "MyCoolApp")
        self.assertEqual(rn.project_name("iOS Tools"), "IOSTools")
        self.assertEqual(rn.project_name("2048"), "TemplateApp", "a name starting with a digit is not a valid identifier")
        self.assertEqual(rn.project_name("!!!"), "TemplateApp")
        self.assertEqual(rn.linux_package_name("My Cool App!"), "my-cool-app")
        self.assertEqual(rn.linux_package_name("!!!"), "template-app")


class Rename(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "t"
        copy_template(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def test_rejected_input_changes_nothing(self):
        before = {rel: self.read(rel) for rel in tracked_files() if (self.root / rel).suffix in rn.CODE_SUFFIXES}
        cases = [("Bad", "X", None, None), ("com.me.app", "", None, None), ("com.me.app", 'Say "hi"', None, None),
                 ("com.me.app", "My App", "not-a-repo", None), ("com.me.app", "My App", None, "nope"), ("com.me.app", "My App", None, rn.OLD_UUID)]
        for pkg, name, repo, uid in cases:
            with self.assertRaises(ValueError, msg=(pkg, name, repo, uid)):
                rn.rename(self.root, pkg, name, repo, uid)
        self.assertEqual(before, {rel: self.read(rel) for rel in before})

    def test_full_rename(self):
        changed = rn.rename(self.root, "com.me.app", "My App", "me/my-app", UUID)
        self.assertTrue(changed)

        shared = self.read("shared/build.gradle.kts")
        self.assertIn('val desktopPackage = "com.me.app"', shared)
        self.assertIn('namespace = "com.me.app.shared"', shared)
        self.assertIn('mainClass = "com.me.app.DesktopMainKt"', shared)
        self.assertIn(f'upgradeUuid = "{UUID}"', shared)
        self.assertNotIn(rn.OLD_UUID, shared)
        self.assertIn('linux { packageName = "my-app" }', shared)

        app = self.read("app/build.gradle.kts")
        self.assertIn('namespace = "com.me.app"', app)
        self.assertIn('applicationId = "com.me.app"', app)

        props = self.read("gradle.properties")
        self.assertIn("appName=My App", props)
        self.assertIn("appRepository=me/my-app", props)
        self.assertEqual(self.read("settings.gradle.kts").count('rootProject.name = "MyApp"'), 1)

        # the composable, its file and every caller agree
        self.assertTrue((self.root / "shared/src/commonMain/kotlin/com/me/app/MyApp.kt").is_file())
        self.assertFalse(list(self.root.rglob("TemplateApp.kt")))
        self.assertIn("fun MyApp(title: String = \"My App\")", self.read("shared/src/commonMain/kotlin/com/me/app/MyApp.kt"))
        self.assertIn("MyApp()", self.read("shared/src/desktopMain/kotlin/com/me/app/DesktopMain.kt"))
        self.assertIn('title = "My App"', self.read("shared/src/desktopMain/kotlin/com/me/app/DesktopMain.kt"))
        self.assertIn("MyApp(", self.read("app/src/main/java/com/me/app/MainActivity.kt"))
        self.assertIn("Theme.MyApp", self.read("app/src/main/res/values/styles.xml"))
        self.assertIn("Theme.MyApp", self.read("app/src/main/AndroidManifest.xml"))

        # web
        self.assertIn("<title>My App</title>", self.read("shared/src/wasmJsMain/resources/index.html"))
        self.assertIn('"name": "My App"', self.read("shared/src/wasmJsMain/resources/manifest.webmanifest"))

        # every source set moved, old directories gone
        for rel in ("app/src/main/java", "app/src/githubUpdates/kotlin", "app/src/playUpdates/kotlin",
                    "shared/src/commonMain/kotlin", "shared/src/desktopMain/kotlin", "shared/src/wasmJsMain/kotlin"):
            self.assertTrue(list((self.root / rel / "com/me/app").glob("*.kt")), rel)
            self.assertFalse((self.root / rel / "com/hereliesaz").exists(), rel)

        # the update-check guards that skip the *template's* repository are deliberately untouched
        for rel in ("app/src/githubUpdates/kotlin/com/me/app/AppUpdates.kt", "app/src/playUpdates/kotlin/com/me/app/AppUpdates.kt"):
            self.assertIn('"HereLiesAz/android-app-template"', self.read(rel))

        # README prose is not rewritten, but its entry-point command is
        readme = self.read("README.md")
        self.assertTrue(readme.startswith("# Android App Template"))
        self.assertNotIn(rn.OLD_PACKAGE, readme)

        # nothing of the template's identity is left in code or config
        leftovers = []
        for p in rn._walk(self.root):
            if p.suffix in rn.CODE_SUFFIXES and p.name != "AppUpdates.kt":
                text = p.read_text(encoding="utf-8", errors="ignore")
                for old in (rn.OLD_PACKAGE, rn.OLD_NAME, rn.OLD_PROJECT, rn.OLD_UUID):
                    if old in text:
                        leftovers.append((p.relative_to(self.root).as_posix(), old))
        self.assertEqual(leftovers, [])

    def test_repository_left_alone_without_flag_and_uuid_is_random(self):
        rn.rename(self.root, "com.me.app", "My App")
        self.assertIn("appRepository=HereLiesAz/android-app-template", self.read("gradle.properties"))
        found = re.search(r'upgradeUuid = "([^"]+)"', self.read("shared/build.gradle.kts")).group(1)
        self.assertRegex(found, r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
        self.assertNotEqual(found, rn.OLD_UUID)

    def test_untouched_files(self):
        before = {rel: (self.root / rel).read_bytes() for rel in (".version-state.json", "version.properties", "gradle/wrapper/gradle-wrapper.jar", "scripts/prepare-pwa.py")
                  if (self.root / rel).exists()}
        rn.rename(self.root, "com.me.app", "My App")
        self.assertEqual(before, {rel: (self.root / rel).read_bytes() for rel in before})

    def test_second_run_refuses(self):
        rn.rename(self.root, "com.me.app", "My App")
        with self.assertRaises(RuntimeError):
            rn.rename(self.root, "com.other.app", "Other")

    def test_cli(self):
        self.assertEqual(rn.main(["--root", str(self.root), "--package", "Bad", "--name", "X"]), 2)
        self.assertEqual(rn.main(["--root", str(self.root), "--package", "com.me.app", "--name", "My App", "--repository", "me/app", "--uuid", UUID]), 0)
        self.assertEqual(rn.main(["--root", str(self.root), "--package", "com.x.y", "--name", "X"]), 2)


if __name__ == "__main__":
    unittest.main()
