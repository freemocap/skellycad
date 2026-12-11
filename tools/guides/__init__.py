"""Shared Product Guide compiler & utilities for SkellyCAD standalone releases.

Every product release compiles from Markdown + scene assets + STLs into a
100% self-contained, offline interactive HTML guide, a balanced Letter PDF,
and a single canonical portable ZIP archive.
"""
from __future__ import annotations

from pathlib import Path

GUIDES_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUIDES_DIR.parents[1]
ASSETS_DIR = GUIDES_DIR / "assets"
THREE_BUNDLE_PATH = ASSETS_DIR / "three.bundle.min.js"

__all__ = [
    "ASSETS_DIR",
    "GUIDES_DIR",
    "REPO_ROOT",
    "THREE_BUNDLE_PATH",
]
