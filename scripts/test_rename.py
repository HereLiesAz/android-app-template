#!/usr/bin/env python3
"""Regression tests for scripts/rename.py (plain asserts; run: python3 scripts/test_rename.py)."""
import importlib.util
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rename", HERE / "rename.py")
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)

assert rn.valid_package("com.me.app") and rn.valid_package("a.b") and not rn.valid_package("App") and not rn.valid_package("com") and not rn.valid_package("com.Me.app")
assert rn.project_name("my cool app!") == "MyCoolApp" and rn.project_name("!!!") == "TemplateApp"

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "t"
    shutil.copytree(HERE.parent, root, ignore=shutil.ignore_patterns(".git", "build", ".gradle", ".kotlin", "node_modules", "kotlin-js-store"))
    before = (root / "androidApp/src/main/AndroidManifest.xml").read_text()
    assert "com.hereliesaz.templateapp" in (root / "androidApp/build.gradle.kts").read_text()

    for bad_pkg, bad_name in (("Bad", "X"), ("com.me.app", ""), ("com.me.app", 'Say "hi"'), ("com.me.app", "A & B")):
        try:
            rn.rename(root, bad_pkg, bad_name)
        except ValueError:
            continue
        raise AssertionError((bad_pkg, bad_name))
    assert (root / "androidApp/build.gradle.kts").read_text().count("com.hereliesaz.templateapp") >= 1, "a rejected rename changes nothing"

    changed = rn.rename(root, "com.me.app", "My App")
    assert changed and any("->" in c for c in changed), changed
    gradle = (root / "androidApp/build.gradle.kts").read_text()
    assert 'namespace = "com.me.app"' in gradle and 'applicationId = "com.me.app"' in gradle and "templateapp" not in gradle
    assert 'android:label="@string/app_name"' in (root / "androidApp/src/main/AndroidManifest.xml").read_text()
    assert "<string name=\"app_name\">My App</string>" in (root / "androidApp/src/main/res/values/strings.xml").read_text()
    assert (root / "androidApp/src/main/java/com/me/app/MainActivity.kt").is_file()
    assert not (root / "androidApp/src/main/java/com/hereliesaz").exists(), "emptied directories are removed"
    assert (root / "shared/src/commonMain/kotlin/com/me/app/shared/App.kt").is_file()
    assert "package com.me.app.shared" in (root / "shared/src/commonMain/kotlin/com/me/app/shared/App.kt").read_text()
    assert 'rootProject.name = "MyApp"' in (root / "settings.gradle.kts").read_text()
    assert "Template App" not in (root / "webApp/src/wasmJsMain/resources/manifest.webmanifest").read_text()
    leftovers = [p for p in root.rglob("*") if p.is_file() and p.suffix in rn.TEXT_SUFFIXES and p.name not in ("rename.py", "test_rename.py", "render-contracts.py", "test_render_contracts.py", "CENTRAL_WORKFLOWS.md", "AGENTS.md", ".agents.md", "README.md", "lessons.md", "todo.md")
                 and "com.hereliesaz.templateapp" in p.read_text(errors="ignore")]
    assert not leftovers, leftovers

    try:
        rn.rename(root, "com.other.app", "Other")
        raise AssertionError("a second run must refuse")
    except RuntimeError:
        pass
print("rename ok")
