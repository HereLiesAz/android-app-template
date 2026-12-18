#!/usr/bin/env python3
"""Render this app's trigger contracts for the central workflows, and the snippets the central PR needs.

Why this exists: HereLiesAz/workflows binds a workflow to its real implementation only when the sha256 of the
repository's trigger-contract file is registered in the central catalog (scripts/semantic_catalog.py) together
with a build profile. An unregistered contract is bound to an inert hand-off that does nothing. So onboarding is
always two steps, in this order:

  1. python3 scripts/render-contracts.py --name "My App" --package com.me.app          (prints hashes + snippets)
  2. open a PR in HereLiesAz/workflows with those snippets; merge it
  3. python3 scripts/render-contracts.py --name "My App" --package com.me.app --write  (commit the contract files)

Never commit the contract files before the central PR has merged. See docs/CENTRAL_WORKFLOWS.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

# Display names exactly as the central workflows declare them.
NAMES = {
    "android-github-release": "Android GitHub Release",
    "android-play-release": "Android Play Release",
    "desktop-package": "Desktop Package",
    "github-pages-deploy": "GitHub Pages Deploy",
    "multi-platform-app-release": "Multi-Platform App Release",
}
SUMMARY = {
    "android-github-release": "a GitHub Release with the signed APK.",
    "android-play-release": "Google Play on the shared tracks. Manual only: Play needs the app created and its first bundle uploaded by hand.",
    "desktop-package": "native desktop installers (Linux .deb, macOS .dmg, Windows .msi). Manual only.",
    "github-pages-deploy": "the web app (PWA) published to this repository's GitHub Pages.",
    "multi-platform-app-release": "one release combining the Android, desktop and web artifacts. Manual only.",
}
# push paths per workflow; None = manual dispatch only. version.properties is excluded on purpose: the central
# release workflows commit it, and a push trigger on it would loop.
PUSH_PATHS = {
    "android-github-release": ["androidApp/**", "shared/**", "gradle/**", "*.gradle.kts", "gradle.properties"],
    "android-play-release": None,
    "desktop-package": None,
    "github-pages-deploy": ["webApp/**", "shared/**", "gradle/**", "*.gradle.kts", "gradle.properties"],
    "multi-platform-app-release": None,
}
ENABLED_BY_DEFAULT = ("android-github-release", "android-play-release")


def contract(slug: str, app_name: str) -> str:
    lines = [
        f"# {app_name}: built, signed and published by HereLiesAz/workflows",
        f"# (.github/workflows/{slug}.yml): {SUMMARY[slug]}",
        "# This file is the trigger contract; the central sync replaces it with a tracker.",
        f"name: {NAMES[slug]}",
        "permissions: {}",
        "on:",
    ]
    paths = PUSH_PATHS[slug]
    if paths:
        lines += ["  push:", "    branches: [main]", "    paths:", *[f'      - "{p}"' for p in paths]]
    lines += [
        "  workflow_dispatch:",
        "jobs:",
        "  hand-off:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        f'      - run: echo "{app_name} {NAMES[slug]} runs centrally in HereLiesAz/workflows."',
    ]
    return "\n".join(lines) + "\n"


def profile(slug: str, app_name: str, package: str) -> dict | None:
    if slug == "android-github-release":
        return {"signing": "raw-jks", "java_version": "21", "google_services": "none", "inject_signing_args": True,
                "build_command": "./gradlew :androidApp:assembleRelease --no-daemon --stacktrace",
                "artifact_glob": "androidApp/build/outputs/apk/release/*.apk",
                "mapping_file": "androidApp/build/outputs/mapping/release/mapping.txt", "persist_version": False, "app_name": app_name}
    if slug == "android-play-release":
        return {"signing": "raw-jks", "java_version": "21", "google_services": "none", "inject_signing_args": True, "package_name": package,
                "build_command": "./gradlew :androidApp:bundleRelease --no-daemon --stacktrace",
                "aab_glob": "androidApp/build/outputs/bundle/release/*.aab",
                "mapping_file": "androidApp/build/outputs/mapping/release/mapping.txt",
                "publish_on_push": False, "publish_default": True, "tracks": "PLAY_TRACKS", "release_app_name": app_name}
    if slug == "desktop-package":
        def row(os_: str, artifact: str, task: str, path: str) -> dict:
            return {"os": os_, "artifact": artifact, "path": path, "prepare": "sudo apt-get update && sudo apt-get install -y fakeroot" if "ubuntu" in os_ else "",
                    "build": f"chmod +x gradlew && ./gradlew :desktopApp:{task} --build-cache --stacktrace"}
        return {"java_version": "21", "use_gradle_setup": True, "version_mode": "none", "cancel_in_progress": False, "release_mode": "none",
                "matrix": {"include": [
                    row("ubuntu-latest", "desktop-linux-deb", "packageDeb", "desktopApp/build/compose/binaries/main/deb/*.deb"),
                    row("macos-latest", "desktop-macos-dmg", "packageDmg", "desktopApp/build/compose/binaries/main/dmg/*.dmg"),
                    row("windows-latest", "desktop-windows-msi", "packageMsi", "desktopApp/build/compose/binaries/main/msi/*.msi")]}}
    if slug == "github-pages-deploy":
        return {"java_version": "21", "build_command": "./gradlew :webApp:wasmJsBrowserDistribution --no-daemon",
                "site_dir": "webApp/build/dist/wasmJs/productionExecutable"}
    return None  # multi-platform-app-release: profile keys depend on which artifacts to combine; see docs/CENTRAL_WORKFLOWS.md


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def snippet(slug: str, app_name: str, package: str) -> str:
    text = contract(slug, app_name)
    digest = sha256(text)
    prof = profile(slug, app_name, package)
    out = [f"# ---- {NAMES[slug]} ({slug}) ----", f"# sha256 {digest}",
           "# 1) in SEMANTIC_WORKFLOWS[\".github/workflows/" + slug + ".yml\"][\"source_hashes\"]:",
           f"            # <owner>/<repo>:.github/workflows/{slug}.yml", f'            "{digest}",']
    if prof is None:
        out.append("# 2) no profile snippet for this workflow; choose its profile keys per docs/CENTRAL_WORKFLOWS.md")
    else:
        body = json.dumps(prof, indent=4).replace('"PLAY_TRACKS"', "PLAY_TRACKS").replace("true", "True").replace("false", "False")
        out += ["# 2) in PURPOSE_PROFILES:", f'    "{digest}": {body},']
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help='display name, e.g. "My App"')
    ap.add_argument("--package", required=True, help="Android application id, e.g. com.me.app")
    ap.add_argument("--workflow", action="append", choices=sorted(NAMES), help="repeatable; default: the Android pair. Use 'all' via --all")
    ap.add_argument("--all", action="store_true", help="include the desktop, Pages and multi-platform extras")
    ap.add_argument("--write", action="store_true", help="write the contract files into .github/workflows (only after the central PR has merged)")
    ap.add_argument("--out", type=Path, default=Path(".github/workflows"))
    args = ap.parse_args(argv)
    slugs = args.workflow or (sorted(NAMES) if args.all else list(ENABLED_BY_DEFAULT))
    if args.write:
        args.out.mkdir(parents=True, exist_ok=True)
        for slug in slugs:
            (args.out / f"{slug}.yml").write_text(contract(slug, args.name), encoding="utf-8")
            print(f"wrote {args.out / (slug + '.yml')}  sha256 {sha256(contract(slug, args.name))}")
        print("Remember: these only bind once their hashes are registered in HereLiesAz/workflows.", file=sys.stderr)
        return 0
    for slug in slugs:
        print(snippet(slug, args.name, args.package))
    print("Paste these into a HereLiesAz/workflows PR (scripts/semantic_catalog.py), merge it, then re-run with --write.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
