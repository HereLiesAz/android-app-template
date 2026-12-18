#!/usr/bin/env python3
"""Turn this template into a new app: package, display name, project name, installer identity.

    python3 scripts/rename.py --package com.me.app --name "My App" --repository me/my-app

Changes, everywhere they appear:

  package        com.hereliesaz.templateapp  -> --package   (namespace, application ID, desktop entry point, macOS bundle ID,
                                                              source directories under app/ and shared/)
  display name   Template App                -> --name      (gradle.properties appName, desktop window, web page and manifest)
  project name   TemplateApp                 -> derived     (rootProject.name, the shared composable and its file, the Android theme)
  Linux package  template-app                -> derived     (kebab-case of --name)
  Windows UUID   the template's upgradeUuid  -> a new random UUID (or --uuid). Never reuse one across products.
  repository     appRepository in gradle.properties -> --repository, if given (it drives the Android update check)

Not changed: the update-check guards in AppUpdates.kt that skip the template's own repository, README prose, anything
under .git/build, and this script. Review `git diff`, replace the icons, complete docs/TERMS_OF_SERVICE.md, then follow
docs/WORKFLOWS.md. Refuses to run on a tree that no longer contains the template's identity.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import uuid as uuidlib
from pathlib import Path

OLD_PACKAGE = "com.hereliesaz.templateapp"
OLD_NAME = "Template App"
OLD_PROJECT = "TemplateApp"
OLD_LINUX = "template-app"
OLD_UUID = "d70b696f-b4b7-44e9-aec6-1eb85a7711b8"

CODE_SUFFIXES = {".kt", ".kts", ".xml", ".properties", ".html", ".webmanifest", ".js", ".json", ".svg", ".pro"}
DOC_SUFFIXES = {".md"}  # only the package is rewritten in prose, so commands that name the entry point keep working
SKIP_DIRS = {".git", ".gradle", "build", ".kotlin", ".idea", "node_modules", "kotlin-js-store", "__pycache__"}
SKIP_FILES = {"rename.py", "test_rename.py", ".version-state.json", "gradle-wrapper.jar"}
RESERVED = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const", "continue", "default", "do", "double",
    "else", "enum", "extends", "final", "finally", "float", "for", "goto", "if", "implements", "import", "instanceof", "int", "interface",
    "long", "native", "new", "package", "private", "protected", "public", "return", "short", "static", "strictfp", "super", "switch",
    "synchronized", "this", "throw", "throws", "transient", "try", "void", "volatile", "while", "true", "false", "null",
    "as", "fun", "in", "is", "object", "typealias", "val", "var", "when",
}


def valid_package(p: str) -> bool:
    parts = p.split(".")
    return re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", p) is not None and not (set(parts) & RESERVED)


def valid_name(n: str) -> bool:
    return bool(n.strip()) and not any(c in n for c in '"<>&\\\n\r\t$')


def valid_repository(r: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", r) is not None


def project_name(display: str) -> str:
    """'my cool app' -> 'MyCoolApp'. Keeps existing capitals ('iOS Tools' -> 'IOSTools'); never starts with a digit."""
    words = [w for w in re.split(r"[^A-Za-z0-9]+", display) if w]
    name = "".join(w[:1].upper() + w[1:] for w in words)
    return name if name and not name[0].isdigit() else OLD_PROJECT


def linux_package_name(display: str) -> str:
    words = [w.lower() for w in re.split(r"[^A-Za-z0-9]+", display) if w]
    return "-".join(words) or OLD_LINUX


def _walk(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS) and p.name not in SKIP_FILES:
            yield p


def looks_like_template(root: Path) -> bool:
    old_path = OLD_PACKAGE.replace(".", "/")
    for p in _walk(root):
        if old_path in p.as_posix():
            return True
        if p.suffix in CODE_SUFFIXES | DOC_SUFFIXES and OLD_PACKAGE in p.read_text(encoding="utf-8", errors="ignore"):
            return True
    return False


def rename(root: Path, package: str, name: str, repository: str | None = None, new_uuid: str | None = None) -> list[str]:
    if not valid_package(package):
        raise ValueError(f"invalid package {package!r}: lowercase dotted segments, at least two, none a Kotlin/Java keyword")
    if not valid_name(name):
        raise ValueError("display name must be non-empty and contain none of: quotes, < > & \\ $, newlines, tabs")
    if repository is not None and not valid_repository(repository):
        raise ValueError(f"invalid repository {repository!r}: expected owner/name")
    new_uuid = new_uuid or str(uuidlib.uuid4())
    if re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", new_uuid) is None:
        raise ValueError(f"invalid UUID {new_uuid!r}")
    if new_uuid == OLD_UUID:
        raise ValueError("the Windows upgrade UUID must differ from the template's")
    if not looks_like_template(root):
        raise RuntimeError("nothing to rename: this tree no longer contains the template's package")

    project, linux = project_name(name), linux_package_name(name)
    changed: list[str] = []

    for p in _walk(root):
        if p.suffix not in CODE_SUFFIXES | DOC_SUFFIXES:
            continue
        text = p.read_text(encoding="utf-8")
        if p.suffix in DOC_SUFFIXES:
            new = text.replace(OLD_PACKAGE, package)
        else:
            new = (text.replace(OLD_PACKAGE, package).replace(OLD_NAME, name).replace(OLD_PROJECT, project)
                   .replace(f'packageName = "{OLD_LINUX}"', f'packageName = "{linux}"').replace(OLD_UUID, new_uuid))
            if p.name == "gradle.properties" and repository is not None:
                new = re.sub(r"(?m)^appRepository=.*$", f"appRepository={repository}", new)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed.append(p.relative_to(root).as_posix())

    # file named after the composable
    for p in sorted(root.rglob(f"{OLD_PROJECT}.kt")):
        if not (set(p.relative_to(root).parts) & SKIP_DIRS):
            dest = p.with_name(f"{project}.kt")
            p.rename(dest)
            changed.append(f"{p.relative_to(root).as_posix()} -> {dest.relative_to(root).as_posix()}")

    # source directories, under every source set of every module
    old_path, new_path = OLD_PACKAGE.replace(".", "/"), package.replace(".", "/")
    for d in sorted(root.rglob("templateapp"), key=lambda x: -len(x.parts)):
        if d.is_dir() and d.as_posix().endswith(old_path) and not (set(d.relative_to(root).parts) & SKIP_DIRS):
            dest = Path(str(d)[: -len(old_path)]) / new_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(d), str(dest))
            changed.append(f"{d.relative_to(root).as_posix()} -> {dest.relative_to(root).as_posix()}")
            parent = d.parent
            while parent != root and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent
    return changed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--package", required=True, help="application id, e.g. com.me.app")
    ap.add_argument("--name", required=True, help='display name, e.g. "My App"')
    ap.add_argument("--repository", help="owner/name for the Android update check (gradle.properties appRepository)")
    ap.add_argument("--uuid", help="Windows installer upgrade UUID (default: a new random one)")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    try:
        changed = rename(args.root, args.package, args.name, args.repository, args.uuid)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("\n".join(changed))
    note = "" if args.repository else " appRepository was left unchanged: pass --repository to enable the update check."
    print(f"{len(changed)} change(s). Review `git diff`, replace the icons, complete docs/TERMS_OF_SERVICE.md.{note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
