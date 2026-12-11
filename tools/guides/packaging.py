"""PDF rendering, canonical ZIP packaging, and manifest discovery for Product Guides."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from . import REPO_ROOT


def find_browser() -> Path | None:
    """Locate a local Edge or Chrome binary for headless Letter PDF rendering."""
    for p in (
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ):
        if p.exists():
            return p
    for name in ("msedge", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def build_pdf(
    html_path: Path,
    pdf_path: Path,
    *,
    prefix: str = "fmc_guide_pdf_",
    timeout: int = 90,
) -> bool:
    """Render a standalone HTML guide into a printable Letter PDF via headless browser."""
    browser = find_browser()
    if browser is None:
        print(f"WARN: No headless Edge/Chrome found; skipping {pdf_path.name}.")
        return False
    tmp_dir = Path(tempfile.mkdtemp(prefix=prefix))
    try:
        cmd = [
            str(browser),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--user-data-dir={tmp_dir}",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if res.returncode != 0 or not pdf_path.exists():
            print("ERROR rendering PDF:", res.stderr or res.stdout)
            return False
        print(f"Wrote {pdf_path.name} ({pdf_path.stat().st_size:,} bytes)")
        return True
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def build_zip(
    release_dir: Path,
    zip_path: Path,
    slug: str,
    *,
    exclude_dirs: set[str] | None = None,
    exclude_files: set[str] | None = None,
) -> None:
    """Create one canonical portable share ZIP excluding build scripts and viewer caches."""
    ex_dirs = set(exclude_dirs) if exclude_dirs is not None else {"viewer", "__pycache__"}
    ex_files = set(exclude_files) if exclude_files is not None else set()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(release_dir):
            dirs[:] = [d for d in sorted(dirs) if d not in ex_dirs]
            for fn in sorted(files):
                if fn in ex_files or fn.endswith(".pyc") or fn.startswith("build-"):
                    continue
                full = Path(root_dir) / fn
                arc = Path(slug) / full.relative_to(release_dir)
                zf.write(full, str(arc))
    print(f"Wrote {zip_path.name} ({zip_path.stat().st_size:,} bytes)")


def discover_releases(root: Path = REPO_ROOT) -> list[tuple[Path, dict]]:
    """Return all `(release_dir, manifest)` pairs under `releases/*/*/`."""
    rel_root = root / "releases"
    found: list[tuple[Path, dict]] = []
    if not rel_root.is_dir():
        return found
    for mpath in sorted(rel_root.glob("*/*/manifest.json")):
        data = json.loads(mpath.read_text(encoding="utf-8"))
        found.append((mpath.parent, data))
    return found
