#!/usr/bin/env python3
"""Turn this template into a new app: package, application id, display name, project name.

    python3 scripts/rename.py --package com.me.app --name "My App"

Replaces `com.hereliesaz.templateapp`, `Template App`, `TemplateApp` in text files, moves the source directories to
match the new package, and refuses to run twice on a renamed tree. Review `git diff` afterwards. Then replace the icons
(androidApp/src/main/res and webApp/src/wasmJsMain/resources/icons) and run scripts/render-contracts.py.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

OLD_PACKAGE = "com.hereliesaz.templateapp"
OLD_NAME = "Template App"
OLD_PROJECT = "TemplateApp"
TEXT_SUFFIXES = {".kt", ".kts", ".xml", ".md", ".toml", ".properties", ".yml", ".yaml", ".json", ".html", ".webmanifest", ".js", ".pro", ".txt"}
SKIP_DIRS = {".git", ".gradle", "build", ".kotlin", ".idea", "node_modules", "kotlin-js-store"}


def valid_package(p: str) -> bool:
    return re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", p) is not None


def project_name(display: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", display.title()) or OLD_PROJECT


def walk(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS):
            yield p


def rename(root: Path, package: str, name: str) -> list[str]:
    if not valid_package(package):
        raise ValueError(f"invalid package {package!r} (lowercase, dotted, at least two segments)")
    if not name.strip() or "\n" in name or '"' in name or "<" in name or "&" in name:
        raise ValueError("display name must be non-empty and contain no quotes, angle brackets, ampersands or newlines")
    old_path = OLD_PACKAGE.replace(".", "/")
    if not any(old_path in p.as_posix() for p in walk(root)) and not any(OLD_PACKAGE in p.read_text(encoding="utf-8", errors="ignore") for p in walk(root) if p.suffix in TEXT_SUFFIXES):
        raise RuntimeError("nothing to rename: this tree already looks renamed")
    proj = project_name(name)
    changed: list[str] = []
    for p in walk(root):
        if p.suffix not in TEXT_SUFFIXES or p.name == "rename.py" or p.name == "test_rename.py":
            continue
        text = p.read_text(encoding="utf-8")
        new = text.replace(OLD_PACKAGE, package).replace(OLD_NAME, name).replace(OLD_PROJECT, proj)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed.append(p.relative_to(root).as_posix())
    # move com/hereliesaz/templateapp -> the new package path under every source root
    new_path = package.replace(".", "/")
    for d in sorted(root.rglob("templateapp"), key=lambda x: -len(x.parts)):
        if d.is_dir() and d.as_posix().endswith(old_path) and not (set(d.relative_to(root).parts) & SKIP_DIRS):
            dest = Path(str(d)[: -len(old_path)]) / new_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(d), str(dest))
            changed.append(f"{d.relative_to(root).as_posix()} -> {dest.relative_to(root).as_posix()}")
            parent = d.parent
            while parent != root and not any(parent.iterdir()):  # drop emptied com/hereliesaz
                parent.rmdir()
                parent = parent.parent
    return changed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--package", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    try:
        changed = rename(args.root, args.package, args.name)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("\n".join(changed))
    print(f"{len(changed)} change(s). Review `git diff`, replace the icons, then run scripts/render-contracts.py.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
