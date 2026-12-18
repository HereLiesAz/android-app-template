#!/usr/bin/env python3
"""Regression tests for scripts/render-contracts.py (plain asserts; run: python3 scripts/test_render_contracts.py)."""
import hashlib
import importlib.util
import re
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("rc", Path(__file__).with_name("render-contracts.py"))
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

# Names must match what the central workflows declare, or the contract never binds.
assert rc.NAMES == {
    "android-github-release": "Android GitHub Release", "android-play-release": "Android Play Release",
    "desktop-package": "Desktop Package", "github-pages-deploy": "GitHub Pages Deploy",
    "multi-platform-app-release": "Multi-Platform App Release",
}
for slug, name in rc.NAMES.items():
    text = rc.contract(slug, "My App")
    assert f"\nname: {name}\n" in text and text.startswith("# My App: built, signed and published by HereLiesAz/workflows"), slug
    assert "permissions: {}" in text and "workflow_dispatch:" in text and "runs-on: ubuntu-latest" in text
    assert "version.properties" not in text, "a push trigger on the file the release workflows commit would loop"
    assert rc.contract(slug, "My App") == text, "rendering is deterministic (its hash is registered centrally)"
    assert rc.sha256(text) == hashlib.sha256(text.encode()).hexdigest()

# Only the workflows meant to run on push have a push trigger; Play, desktop and multi-platform are manual.
assert "push:" in rc.contract("android-github-release", "A") and "push:" in rc.contract("github-pages-deploy", "A")
for manual in ("android-play-release", "desktop-package", "multi-platform-app-release"):
    assert "push:" not in rc.contract(manual, "A"), manual
assert '"androidApp/**"' in rc.contract("android-github-release", "A") and '"webApp/**"' in rc.contract("github-pages-deploy", "A")

# Different apps have different hashes (the app name is part of the contract), same app is stable.
assert rc.sha256(rc.contract("android-github-release", "A")) != rc.sha256(rc.contract("android-github-release", "B"))

# Profiles use this template's module layout and the paths the central workflows glob.
gh = rc.profile("android-github-release", "My App", "com.me.app")
assert gh["build_command"] == "./gradlew :androidApp:assembleRelease --no-daemon --stacktrace"
assert gh["artifact_glob"] == "androidApp/build/outputs/apk/release/*.apk" and gh["app_name"] == "My App"
play = rc.profile("android-play-release", "My App", "com.me.app")
assert play["package_name"] == "com.me.app" and play["publish_on_push"] is False and play["aab_glob"].endswith("*.aab")
assert play["mapping_file"] == "androidApp/build/outputs/mapping/release/mapping.txt", "R8 mapping.txt is mandatory for Play"
assert rc.profile("github-pages-deploy", "A", "p")["site_dir"] == "webApp/build/dist/wasmJs/productionExecutable"
assert rc.profile("github-pages-deploy", "A", "p")["build_command"].startswith("./gradlew :webApp:wasmJsBrowserDistribution")
rows = rc.profile("desktop-package", "A", "p")["matrix"]["include"]
assert [r["os"] for r in rows] == ["ubuntu-latest", "macos-latest", "windows-latest"]
assert all(":desktopApp:package" in r["build"] and r["path"].startswith("desktopApp/build/compose/binaries/main/") for r in rows)
assert rc.profile("multi-platform-app-release", "A", "p") is None

# The printed snippet carries the hash and a Python-valid profile.
sn = rc.snippet("android-play-release", "My App", "com.me.app")
digest = rc.sha256(rc.contract("android-play-release", "My App"))
assert f'"{digest}",' in sn and f'"{digest}": {{' in sn and "PLAY_TRACKS" in sn, sn
assert '"publish_on_push": False' in sn and '"inject_signing_args": True' in sn and '"tracks": PLAY_TRACKS' in sn, sn
assert re.search(r'"package_name": "com\.me\.app"', sn)

# --write puts exactly the rendered text on disk, for the chosen workflows only.
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "wf"
    assert rc.main(["--name", "My App", "--package", "com.me.app", "--write", "--out", str(out)]) == 0
    assert sorted(p.name for p in out.iterdir()) == ["android-github-release.yml", "android-play-release.yml"], "default is the Android pair"
    assert (out / "android-play-release.yml").read_text() == rc.contract("android-play-release", "My App")
    out2 = Path(tmp) / "all"
    assert rc.main(["--name", "My App", "--package", "com.me.app", "--all", "--write", "--out", str(out2)]) == 0
    assert len(list(out2.iterdir())) == 5
print("render-contracts ok")
