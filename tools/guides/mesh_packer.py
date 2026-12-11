"""Binary STL readers, quantized 3D mesh packers, and asset inliners for Product Guides."""
from __future__ import annotations

import base64
from collections import defaultdict
import html
from pathlib import Path
import struct
import zlib

from . import THREE_BUNDLE_PATH


def read_binary_stl(path: Path) -> tuple[list[tuple[float, ...]], dict]:
    """Read a binary STL file and return triangle tuples plus bounding-box/volume metrics."""
    with open(path, "rb") as fh:
        fh.read(80)
        count = struct.unpack("<I", fh.read(4))[0]
        tris: list[tuple[float, ...]] = []
        minx = miny = minz = float("inf")
        maxx = maxy = maxz = float("-inf")
        vol = 0.0
        for _ in range(count):
            d = struct.unpack("<12fH", fh.read(50))
            t = (d[3], d[4], d[5], d[6], d[7], d[8], d[9], d[10], d[11])
            tris.append(t)
            for i in (0, 3, 6):
                x, y, z = t[i], t[i + 1], t[i + 2]
                if x < minx:
                    minx = x
                if x > maxx:
                    maxx = x
                if y < miny:
                    miny = y
                if y > maxy:
                    maxy = y
                if z < minz:
                    minz = z
                if z > maxz:
                    maxz = z
            vol += (
                t[0] * (t[4] * t[8] - t[5] * t[7])
                - t[1] * (t[3] * t[8] - t[5] * t[6])
                + t[2] * (t[3] * t[7] - t[4] * t[6])
            ) / 6.0
    if count == 0:
        minx = maxx = miny = maxy = minz = maxz = 0.0
    vol_mm3 = abs(vol)
    metrics = {
        "triangles": count,
        "dx": round(maxx - minx, 1),
        "dy": round(maxy - miny, 1),
        "dz": round(maxz - minz, 1),
        "volume_mm3": round(vol_mm3, 0),
        "volume_cm3": round(vol_mm3 / 1000.0, 1),
    }
    return tris, metrics


def split_loose_components(tris: list[tuple[float, ...]]) -> list[list[tuple[float, ...]]]:
    """Split disconnected mesh shells (e.g., captive print-in-place carrier + holders)."""
    vert_to_tris: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    tri_keys: list[list[tuple[int, int, int]]] = []
    for idx, t in enumerate(tris):
        ks = [
            (round(t[0] * 100), round(t[1] * 100), round(t[2] * 100)),
            (round(t[3] * 100), round(t[4] * 100), round(t[5] * 100)),
            (round(t[6] * 100), round(t[7] * 100), round(t[8] * 100)),
        ]
        tri_keys.append(ks)
        for k in ks:
            vert_to_tris[k].append(idx)

    visited = [False] * len(tris)
    islands: list[list[tuple[float, ...]]] = []
    for start in range(len(tris)):
        if visited[start]:
            continue
        stack = [start]
        visited[start] = True
        comp: list[tuple[float, ...]] = []
        while stack:
            cur = stack.pop()
            comp.append(tris[cur])
            for k in tri_keys[cur]:
                for nb in vert_to_tris[k]:
                    if not visited[nb]:
                        visited[nb] = True
                        stack.append(nb)
        islands.append(comp)
    return islands


def rotate_tris(tris: list[tuple[float, ...]], mode: str | None) -> list[tuple[float, ...]]:
    """Apply simple 90/180-degree display rotations to triangle vertex lists."""
    if mode is None:
        return tris
    out: list[tuple[float, ...]] = []
    for t in tris:
        pts: list[float] = []
        for i in (0, 3, 6):
            x, y, z = t[i], t[i + 1], t[i + 2]
            if mode == "rx90":
                pts.extend((x, -z, y))
            elif mode == "rz180":
                pts.extend((-x, -y, z))
            else:
                pts.extend((x, y, z))
        out.append(tuple(pts))
    return out


def pack_submesh(
    tris: list[tuple[float, ...]],
    color_rgb: list[float],
    *,
    smooth: bool = False,
    alpha: float = 1.0,
    explode: list[float] | None = None,
) -> dict:
    """Pack triangles into the shared quantized int16 + zlib + base64 scene format."""
    xs = [t[i] for t in tris for i in (0, 3, 6)]
    ys = [t[i] for t in tris for i in (1, 4, 7)]
    zs = [t[i] for t in tris for i in (2, 5, 8)]
    bmin = (min(xs), min(ys), min(zs))
    bmax = (max(xs), max(ys), max(zs))
    span = max(bmax[0] - bmin[0], bmax[1] - bmin[1], bmax[2] - bmin[2], 1e-4)
    scale = 32760.0 / span

    raw = bytearray(len(tris) * 18)
    off = 0
    for t in tris:
        vals = (
            int(round((t[0] - bmin[0]) * scale)),
            int(round((t[1] - bmin[1]) * scale)),
            int(round((t[2] - bmin[2]) * scale)),
            int(round((t[3] - bmin[0]) * scale)),
            int(round((t[4] - bmin[1]) * scale)),
            int(round((t[5] - bmin[2]) * scale)),
            int(round((t[6] - bmin[0]) * scale)),
            int(round((t[7] - bmin[1]) * scale)),
            int(round((t[8] - bmin[2]) * scale)),
        )
        struct.pack_into("<9h", raw, off, *vals)
        off += 18
    compressed = zlib.compress(bytes(raw), level=9)
    return {
        "n": len(tris),
        "min": [round(bmin[0], 3), round(bmin[1], 3), round(bmin[2], 3)],
        "invScale": round(1.0 / scale, 8),
        "color": color_rgb,
        "alpha": alpha,
        "smooth": smooth,
        "explode": explode if explode is not None else [0, 0, 0],
        "b64": base64.b64encode(compressed).decode("ascii"),
    }


def embed_image(root: Path, rel_path: str) -> str:
    """Inline a local image file as a base64 data URI for 100% offline standalone HTML."""
    p = root / rel_path
    if not p.exists():
        return html.escape(rel_path)
    ext = p.suffix.lower()
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }.get(ext, "application/octet-stream")
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def load_three_bundle(fallback_path: Path | None = None) -> str:
    """Load the canonical bundled Three.js r170 runtime from tools/guides/assets/."""
    if THREE_BUNDLE_PATH.is_file():
        return THREE_BUNDLE_PATH.read_text(encoding="utf-8")
    if fallback_path is not None and fallback_path.is_file():
        return fallback_path.read_text(encoding="utf-8")
    raise FileNotFoundError(
        f"Missing bundled Three.js runtime at {THREE_BUNDLE_PATH}"
    )
