#!/usr/bin/env python3
"""Unified CLI for listing, building, and verifying SkellyCAD Product Guides.

Run from the repository root:
    python -B tools/guides/build.py --list
    python -B tools/guides/build.py --all
    python -B tools/guides/build.py freemocap-camera-cube-enclosure --no-pdf
    python -B tools/guides/build.py --check
"""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from guides import REPO_ROOT
from guides.packaging import discover_releases


def find_builder_script(release_dir: Path, slug: str) -> Path | None:
    cand = release_dir / f"build-{slug}.py"
    return cand if cand.is_file() else None


def cmd_list(root: Path) -> int:
    releases = discover_releases(root)
    if not releases:
        print("No releases found.")
        return 0
    print(f"{'SLUG':42s} {'CATEGORY':15s} {'STATUS':16s} {'GUIDE':20s} {'BUILDER'}")
    print("-" * 108)
    for rel_dir, m in releases:
        slug = m.get("slug", rel_dir.name)
        builder = find_builder_script(rel_dir, slug)
        b_label = builder.name if builder else "(print-pack only)"
        print(
            f"{slug:42s} {str(m.get('category', '-')):15s} "
            f"{str(m.get('release_status', '-')):16s} "
            f"{str(m.get('guide_status', '-')):20s} {b_label}"
        )
    return 0


def cmd_check(root: Path) -> int:
    releases = discover_releases(root)
    ok = True
    for rel_dir, m in releases:
        slug = m.get("slug", rel_dir.name)
        for key in ("entry_markdown", "interactive_html", "printable_pdf"):
            val = m.get(key)
            if val and not (rel_dir / val).is_file():
                print(f"[FAIL] {slug}: missing {key} -> {val}")
                ok = False
        stls_dir = rel_dir / m.get("stls_dir", "stls/")
        stls = list(stls_dir.rglob("*.stl")) if stls_dir.is_dir() else []
        if not stls:
            print(f"[FAIL] {slug}: no .stl files in {stls_dir}")
            ok = False
        else:
            print(f"[OK]   {slug}: {len(stls)} STLs | guide={m.get('guide_status')}")
    return 0 if ok else 1


def cmd_build(root: Path, targets: list[str], *, build_all: bool, no_pdf: bool, no_zip: bool) -> int:
    releases = discover_releases(root)
    by_slug = {m.get("slug", d.name): (d, m) for d, m in releases}

    if build_all:
        selected = [
            (d, m) for d, m in releases
            if find_builder_script(d, m.get("slug", d.name)) is not None
        ]
    else:
        selected = []
        for t in targets:
            if t not in by_slug:
                print(f"ERROR: Unknown release slug `{t}`. Run `--list` to see valid slugs.", file=sys.stderr)
                return 2
            selected.append(by_slug[t])

    if not selected:
        print("No buildable guides selected.")
        return 0

    for rel_dir, m in selected:
        slug = m.get("slug", rel_dir.name)
        builder = find_builder_script(rel_dir, slug)
        if builder is None:
            print(f"SKIP: `{slug}` is currently print-pack-only (no interactive guide builder yet).")
            continue
        cmd = [sys.executable, "-B", str(builder)]
        if no_pdf:
            cmd.append("--no-pdf")
        if no_zip:
            cmd.append("--no-zip")
        print(f"=== Building {slug} ===")
        res = subprocess.run(cmd, cwd=str(root))
        if res.returncode != 0:
            return res.returncode
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("slugs", nargs="*", help="One or more release slugs to build")
    ap.add_argument("--list", action="store_true", help="List all product releases and guide statuses")
    ap.add_argument("--all", action="store_true", help="Build all releases that have a guide builder")
    ap.add_argument("--check", action="store_true", help="Verify manifests, deliverables, and STLs")
    ap.add_argument("--no-pdf", action="store_true", help="Skip headless browser PDF rendering")
    ap.add_argument("--no-zip", action="store_true", help="Skip portable ZIP archive rebuild")
    args = ap.parse_args(argv)

    if args.list:
        return cmd_list(REPO_ROOT)
    if args.check:
        return cmd_check(REPO_ROOT)
    if args.all or args.slugs:
        return cmd_build(
            REPO_ROOT,
            args.slugs,
            build_all=args.all,
            no_pdf=args.no_pdf,
            no_zip=args.no_zip,
        )
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
