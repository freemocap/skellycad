#!/usr/bin/env python3
"""Build freemocap-monocular-rodent-eye-tracker.html (standalone with offline interactive 3D WebGL viewers),
freemocap-monocular-rodent-eye-tracker.pdf, and ../freemocap-monocular-rodent-eye-tracker.zip
from freemocap-monocular-rodent-eye-tracker.md.

Single source of truth: edit freemocap-monocular-rodent-eye-tracker.md and run:
    python build-freemocap-monocular-rodent-eye-tracker.py
Optional flags:
    --no-pdf   Skip headless browser PDF rendering
    --no-zip   Skip rebuilding the parent ZIP archive
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SLUG = "freemocap-monocular-rodent-eye-tracker"
README_PATH = ROOT / f"{SLUG}.md"
HTML_PATH = ROOT / f"{SLUG}.html"
PDF_PATH = ROOT / f"{SLUG}.pdf"
ZIP_PATH = ROOT.parent / f"{SLUG}.zip"
HERO_SCENE_PATH = ROOT / "viewer" / "hero-scene.json"


# ---------------------------------------------------------------------------
# Lightweight Markdown parser tailored to README.md (stdlib only)
# ---------------------------------------------------------------------------

def inline_md(text: str) -> str:
    """Convert inline **bold**, *italic*, `code`, [label](url), and bare URLs to safe HTML."""
    s = html.escape(text.strip())
    code_slots: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_slots.append(f'<span class="mono">{m.group(1)}</span>')
        return f"\x00CODE{len(code_slots) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash_code, s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        s,
    )
    s = re.sub(
        r'(?<!href=")(https?://[^\s<]+)',
        r'<a href="\1" class="mono" target="_blank" rel="noopener">\1</a>',
        s,
    )
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for idx, snippet in enumerate(code_slots):
        s = s.replace(f"\x00CODE{idx}\x00", snippet)
    return s


def parse_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if len(rows) > 1 else []


def parse_bullets(lines: list[str]) -> list[str]:
    return [line.strip()[2:].strip() for line in lines if line.strip().startswith("- ")]


def parse_kv_bullets(lines: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in parse_bullets(lines):
        m = re.match(r"^\*\*([^*]+):\*\*\s*(.+)$", item)
        if m:
            out[m.group(1).strip()] = m.group(2).strip().strip("`")
    return out


def parse_readme(md_text: str) -> dict:
    lines = md_text.splitlines()
    title = "Monocular Mouse Eye Tracker"
    meta: dict[str, str] = {}
    lead_lines: list[str] = []
    sections: dict[str, list[str]] = {}
    current_h2: str | None = None

    for line in lines:
        if line.startswith("# ") and current_h2 is None:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            current_h2 = line[3:].strip()
            sections[current_h2] = []
            continue
        if current_h2 is None:
            s = line.strip()
            m_meta = re.match(r"^>\s*\*\*([^*]+):\*\*\s*(.+)$", s)
            if m_meta:
                k, v = m_meta.group(1).strip(), m_meta.group(2).strip()
                if k in ("Eyebrow", "Doc Type", "Units", "Page 2 Title", "Page 3 Title"):
                    meta[k] = v
                continue
            if s.startswith(">") or not s:
                continue
            lead_lines.append(s)
        else:
            sections[current_h2].append(line)

    figs: dict[str, dict[str, str]] = {}
    fig_lines = sections.get("Technical Figures", [])
    cur_fig: str | None = None
    fig_buf: dict[str, list[str]] = {}
    for line in fig_lines:
        if line.startswith("### "):
            heading = line[4:].strip()
            m = re.match(r"^(Fig\.\s*\d+)\s*[—–-]\s*(.+)$", heading)
            cur_fig = m.group(1).replace(" ", "") if m else heading
            fig_buf[cur_fig] = []
            figs[cur_fig] = {"heading": m.group(2).strip() if m else heading}
        elif cur_fig is not None:
            fig_buf[cur_fig].append(line)
    for k, buf in fig_buf.items():
        figs[k].update(parse_kv_bullets(buf))

    bom_lines = sections.get("Included STL Files", [])
    bom_note = ""
    for line in bom_lines:
        s = line.strip()
        if s.startswith("*Note:*"):
            bom_note = s[len("*Note:*"):].strip()

    opt_rows = parse_table(sections.get("Optics, Hardware & Fabrication", []))
    if not opt_rows:
        opt_rows = parse_table(sections.get("Optics, Fasteners & Fabrication", []))
    if not opt_rows:
        opt_rows = parse_table(sections.get("Optics, Interface & Fabrication", []))

    print_bullets = parse_bullets(sections.get("3D Printing Notes", []))
    if not print_bullets:
        print_bullets = parse_bullets(sections.get("3D Printing Notes (Evaluation vs. Production)", []))

    return {
        "title": title,
        "eyebrow": meta.get("Eyebrow", "FreeMoCap Hardware Documentation"),
        "doc_type": meta.get("Doc Type", "Hardware Overview & Print Pack"),
        "units": meta.get("Units", "Millimeters (mm)"),
        "page2_title": meta.get("Page 2 Title", "Components & Baseplate Interface"),
        "page3_title": meta.get("Page 3 Title", "Session Mounting, Baseplating & Printing"),
        "lead": " ".join(lead_lines),
        "mech_specs": parse_table(sections.get("Mechanical & Mass Specifications", [])),
        "opt_specs": opt_rows,
        "figs": figs,
        "baseplate_variants": parse_table(sections.get("Baseplate Variants", [])),
        "attach_steps": parse_table(sections.get("Attach & Detach Steps", [])),
        "orient_steps": parse_table(sections.get("Orient & Focus Steps", [])),
        "hw_specs": parse_table(sections.get("Retention Hardware Specifications", [])),
        "bom": parse_table(bom_lines),
        "bom_note": bom_note,
        "surgical_bullets": parse_bullets(sections.get("Skull Attachment & Baseplating", [])),
        "printing_bullets": print_bullets,
    }


# ---------------------------------------------------------------------------
# STL reader + loose-component splitter (for bottom 6-STL inspector)
# ---------------------------------------------------------------------------

def read_binary_stl(path: Path) -> tuple[list[tuple[float, ...]], dict]:
    with open(path, "rb") as fh:
        fh.read(80)
        count = struct.unpack("<I", fh.read(4))[0]
        tris: list[tuple[float, ...]] = []
        xs: list[float] = []
        ys: list[float] = []
        zs: list[float] = []
        vol = 0.0
        for _ in range(count):
            d = struct.unpack("<12fH", fh.read(50))
            t = (d[3], d[4], d[5], d[6], d[7], d[8], d[9], d[10], d[11])
            tris.append(t)
            xs.extend((t[0], t[3], t[6]))
            ys.extend((t[1], t[4], t[7]))
            zs.extend((t[2], t[5], t[8]))
            vol += (
                t[0] * (t[4] * t[8] - t[5] * t[7])
                - t[1] * (t[3] * t[8] - t[5] * t[6])
                + t[2] * (t[3] * t[7] - t[4] * t[6])
            ) / 6.0
    metrics = {
        "triangles": count,
        "dx": round(max(xs) - min(xs), 1),
        "dy": round(max(ys) - min(ys), 1),
        "dz": round(max(zs) - min(zs), 1),
        "volume_mm3": round(abs(vol), 0),
    }
    return tris, metrics


def split_loose_components(tris: list[tuple[float, ...]]) -> list[list[tuple[float, ...]]]:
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
    if mode is None:
        return tris
    out: list[tuple[float, ...]] = []
    for t in tris:
        pts = []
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


def pack_submesh(tris: list[tuple[float, ...]], color_rgb: list[float], smooth: bool = False) -> dict:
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
            int(round((t[0] - bmin[0]) * scale)), int(round((t[1] - bmin[1]) * scale)), int(round((t[2] - bmin[2]) * scale)),
            int(round((t[3] - bmin[0]) * scale)), int(round((t[4] - bmin[1]) * scale)), int(round((t[5] - bmin[2]) * scale)),
            int(round((t[6] - bmin[0]) * scale)), int(round((t[7] - bmin[1]) * scale)), int(round((t[8] - bmin[2]) * scale)),
        )
        struct.pack_into("<9h", raw, off, *vals)
        off += 18
    compressed = zlib.compress(bytes(raw), level=9)
    return {
        "n": len(tris),
        "min": [round(bmin[0], 3), round(bmin[1], 3), round(bmin[2], 3)],
        "invScale": round(1.0 / scale, 8),
        "color": color_rgb,
        "smooth": smooth,
        "explode": [0, 0, 0],
        "b64": base64.b64encode(compressed).decode("ascii"),
    }


def build_viewer_models() -> list[dict]:
    specs = [
        {
            "id": "skull-ref",
            "label": "Skull + Baseplate",
            "file": "stls/skull-and-baseplate-reference.stl",
            "desc": "Baseplate placement on mouse skull reference.",
            "rot": None,
            "use_hero_scene": "skull_ref",
            "color": [0.85, 0.80, 0.72],
            "defaultAzim": 44,
            "defaultElev": 18,
        },
        {
            "id": "bp-contoured",
            "label": "Contoured Baseplate",
            "file": "stls/baseplate-contoured.stl",
            "desc": "Concave underside matched to skull curvature.",
            "rot": None,
            "split_skull_bp": False,
            "color": [0.82, 0.49, 0.14],
            "defaultAzim": 32,
            "defaultElev": -18,
        },
        {
            "id": "bp-uncut",
            "label": "Uncut Baseplate",
            "file": "stls/baseplate-uncut.stl",
            "desc": "Flat-bottom baseplate for custom trimming.",
            "rot": None,
            "split_skull_bp": False,
            "color": [0.46, 0.51, 0.57],
            "defaultAzim": 32,
            "defaultElev": 18,
        },
        {
            "id": "carrier",
            "label": "Camera Carrier & Holder",
            "file": "stls/camera-carrier-and-holder.stl",
            "desc": "Print-in-place carrier and ball-joint camera cradle.",
            "rot": None,
            "split_skull_bp": False,
            "color": [0.22, 0.26, 0.31],
            "defaultAzim": 40,
            "defaultElev": 22,
        },
        {
            "id": "pcb-cap",
            "label": "PCB Cap",
            "file": "stls/pcb-cap.stl",
            "desc": "Enclosure cap over main PCB and connector.",
            "rot": "rx90",
            "split_skull_bp": False,
            "color": [0.44, 0.49, 0.55],
            "defaultAzim": 35,
            "defaultElev": 20,
        },
        {
            "id": "sensor-clip",
            "label": "Sensor Clip",
            "file": "stls/sensor-clip.stl",
            "desc": "Snap-fit clip securing sensor PCB in holder.",
            "rot": None,
            "split_skull_bp": False,
            "color": [0.22, 0.44, 0.62],
            "defaultAzim": 38,
            "defaultElev": 26,
        },
        {
            "id": "m4-adjuster",
            "label": "M4 Lens Adjuster",
            "file": "stls/m4-lens-adjuster.stl",
            "desc": "Printable focus wrench for notched M4 lens bezel.",
            "rot": None,
            "split_skull_bp": False,
            "color": [0.14, 0.46, 0.66],
            "defaultAzim": 36,
            "defaultElev": 34,
        },
    ]

    models: list[dict] = []
    for sp in specs:
        stl_path = ROOT / sp["file"]
        if not stl_path.exists():
            continue
        raw_tris, metrics = read_binary_stl(stl_path)
        tris = rotate_tris(raw_tris, sp["rot"])

        submeshes: list[dict] = []
        if sp.get("use_hero_scene"):
            submeshes = []
        elif sp.get("split_skull_bp"):
            islands = split_loose_components(tris)
            if len(islands) > 1:
                bp_island = max(islands, key=lambda comp: max(t[i] for t in comp for i in (2, 5, 8)))
                skull_tris = [t for comp in islands if comp is not bp_island for t in comp]
                submeshes.append(pack_submesh(skull_tris, [0.86, 0.81, 0.72], smooth=True))
                submeshes.append(pack_submesh(bp_island, [0.82, 0.49, 0.14], smooth=False))
            else:
                submeshes.append(pack_submesh(tris, sp["color"], smooth=False))
        else:
            submeshes.append(pack_submesh(tris, sp["color"], smooth=False))

        models.append({
            "id": sp["id"],
            "label": sp["label"],
            "file": sp["file"],
            "desc": sp["desc"],
            "size": f"{metrics['dx']} × {metrics['dy']} × {metrics['dz']} mm",
            "volume": f"{int(metrics['volume_mm3'])} mm³",
            "triangles": metrics["triangles"],
            "defaultAzim": sp["defaultAzim"],
            "defaultElev": sp["defaultElev"],
            "heroScene": sp.get("use_hero_scene"),
            "submeshes": submeshes,
        })
    return models


BADGE_CLASS = {"1": "b1", "2": "b2", "3": "b3", "4": "b4", "5": "b5", "5b": "b5", "6": "b6", "7": "b7", "T": "bt"}


def embed_image(rel_path: str) -> str:
    """Inline a local image file as a base64 data URI so Product-Guide.html is 100% standalone."""
    p = ROOT / rel_path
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


def render_html(data: dict, models: list[dict], hero_scene_json: str) -> str:
    def spec_rows(rows: list[list[str]]) -> str:
        return "\n".join(
            f'          <tr><td class="k">{inline_md(r[0])}</td><td class="v">{inline_md(r[1])}</td></tr>'
            for r in rows if len(r) >= 2
        )

    bom_rows_html: list[str] = []
    for r in data["bom"]:
        if len(r) < 5:
            continue
        num, comp, fref, sz, vol = r[:5]
        bcls = BADGE_CLASS.get(num, "b1")
        bom_rows_html.append(
            f"""          <tr>
            <td><span class="num-badge {bcls}">{html.escape(num)}</span></td>
            <td><strong>{inline_md(comp)}</strong><br><span class="mono">{html.escape(fref.strip('`'))}</span></td>
            <td class="mono">{html.escape(sz)}</td>
            <td class="mono">{html.escape(vol)}</td>
          </tr>"""
        )

    bp_cols_html = "\n".join(
        f"""        <div>
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-file">{html.escape(r[2].strip('`'))}</div>
          <div class="col-sub">{inline_md(r[3])}</div>
        </div>"""
        for r in data["baseplate_variants"] if len(r) >= 4
    )

    step_targets = {"1": 12, "2": 45, "3": 100}
    step_cards_screen_html = "\n".join(
        f"""        <button type="button" class="step-card{" active" if r[0] == "2" else ""}" data-step="{html.escape(r[0])}" data-pct="{step_targets.get(r[0], 50)}">
          <div class="sc-title">{inline_md(r[1])}</div>
          <div class="sc-desc">{inline_md(r[2])}</div>
        </button>"""
        for r in data["attach_steps"] if len(r) >= 3
    )
    step_cols_print_html = "\n".join(
        f"""        <div class="step-print-col">
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-sub">{inline_md(r[2])}</div>
        </div>"""
        for r in data["attach_steps"] if len(r) >= 3
    )

    orient_cols_html = "\n".join(
        f"""        <div class="step-print-col">
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-sub">{inline_md(r[2])}</div>
        </div>"""
        for r in data["orient_steps"] if len(r) >= 3
    )

    hw_specs_block = ""
    if data["hw_specs"]:
        hw_specs_block = f"""  <h2 style="margin-top:8px;">Retention Hardware Specifications</h2>
  <table class="full-spec-table" style="margin-bottom:8px;"><tbody>
{spec_rows(data['hw_specs'])}
  </tbody></table>\n"""

    surg_html = "\n".join(f"        <li>{inline_md(item)}</li>" for item in data["surgical_bullets"])
    print_html = "\n".join(f"        <li>{inline_md(item)}</li>" for item in data["printing_bullets"])

    f1 = data["figs"].get("Fig.1", {})
    f2 = data["figs"].get("Fig.2", {})
    f3 = data["figs"].get("Fig.3", {})
    f4 = data["figs"].get("Fig.4", {})
    f5 = data["figs"].get("Fig.5", {})
    f6 = data["figs"].get("Fig.6", {})

    models_json = json.dumps(models, separators=(",", ":"))
    tabs_html = "\n".join(
        f'          <button class="vtab{" active" if i == 0 else ""}" data-id="{m["id"]}">{html.escape(m["label"])}</button>'
        for i, m in enumerate(models)
    )

    full_title = data["title"] if data["title"].lower().startswith("freemocap") else f"{data['eyebrow'].split()[0]} {data['title']}"
    footer_brand = full_title.upper()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)} — {html.escape(data['doc_type'])}</title>
<style>
  @page {{
    size: letter portrait;
    margin: 8.5mm 12mm 8.5mm 12mm;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #f4f6f9;
    color: #161c24;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 9pt;
    line-height: 1.38;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .sheet {{
    max-width: 214mm;
    margin: 18px auto 28px auto;
    padding: 18px 22px 22px 22px;
    background: #ffffff;
    box-shadow: 0 2px 14px rgba(22, 28, 36, 0.08);
    border-radius: 3px;
  }}
  .print-only {{ display: none !important; }}
  @media print {{
    html, body {{ background: #ffffff; }}
    .sheet {{ max-width: none; margin: 0; padding: 0; box-shadow: none; border-radius: 0; }}
    .page-break {{ page-break-before: always; break-before: page; }}
    .no-print {{ display: none !important; }}
    .print-only {{ display: block !important; }}
  }}

  .masthead {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1.5px solid #161c24;
    padding-bottom: 6px;
    margin-bottom: 8px;
  }}
  .eyebrow {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 7.5pt;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: #c4701a;
    margin-bottom: 2px;
  }}
  h1 {{ font-size: 16pt; font-weight: 700; letter-spacing: -0.015em; margin: 0; color: #161c24; }}
  .doc-meta {{
    text-align: right;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 7.5pt;
    color: #5f6a78;
    line-height: 1.4;
  }}
  .lead {{ margin: 0 0 8px 0; color: #2c3540; font-size: 8.8pt; }}
  h2 {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #161c24;
    border-bottom: 1px solid #d8dee6;
    padding-bottom: 2.5px;
    margin: 9px 0 6px 0;
  }}
  .grid-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }}
  .grid-exploded {{ display: grid; grid-template-columns: 0.88fr 1.12fr; gap: 14px; align-items: start; margin-bottom: 6px; }}

  .figure-box {{ border: 1px solid #e2e7ee; background: #ffffff; padding: 6px 8px 7px 8px; }}
  .panel-headers-2 {{
    display: grid;
    grid-template-columns: 1.32fr 1fr;
    gap: 8px;
    margin-bottom: 2px;
    font-size: 8.2pt;
    font-weight: 700;
    color: #161c24;
  }}
  .panel-headers-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-top: 4px; text-align: center; }}
  .panel-headers-3 .col-title {{ font-size: 8.2pt; font-weight: 700; color: #161c24; }}
  .panel-headers-3 .col-file {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 7.4pt; color: #4a5564; }}
  .panel-headers-3 .col-sub {{ font-size: 7.5pt; color: #5f6a78; }}

  .legend-strip {{
    display: flex;
    flex-wrap: nowrap;
    justify-content: space-between;
    gap: 4px 8px;
    border-top: 1px solid #e6eaf0;
    padding-top: 5px;
    margin-top: 5px;
    font-size: 7pt;
    color: #3c4654;
  }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 5px; }}
  .dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}

  /* Top interactive 2-panel hero grid (screen-only) */
  .hero-3d-grid {{
    display: grid;
    grid-template-columns: 1.24fr 1fr;
    gap: 8px;
  }}
  .hero-panel {{
    position: relative;
    border: 1px solid #e4e9f0;
    border-radius: 3px;
    background: radial-gradient(circle at 50% 44%, #ffffff 0%, #f1f4f8 100%);
    overflow: hidden;
  }}
  .hero-panel-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 8px;
    background: rgba(255, 255, 255, 0.92);
    border-bottom: 1px solid #e6eaf0;
    font-size: 7.9pt;
    font-weight: 700;
    color: #161c24;
    white-space: nowrap;
  }}
  .hero-panel-bar .hp-hint {{
    font-weight: 400;
    font-size: 7pt;
    color: #5f6a78;
  }}
  .hero-panel-bar a {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 7pt;
    font-weight: 600;
    color: #1c4e80;
    border-bottom: none;
  }}
  .hero-canvas {{
    display: block;
    width: 100%;
    height: 300px;
    cursor: grab;
    touch-action: none;
  }}
  .hero-canvas:active {{ cursor: grabbing; }}

  /* Sample Data video players (between Components/Baseplate & Mounting/Alignment) */
  .sample-grid {{
    display: grid;
    grid-template-columns: 1fr 1.778fr;
    gap: 8px;
    align-items: stretch;
  }}
  .sample-card {{
    border: 1px solid #e4e9f0;
    border-radius: 3px;
    background: #ffffff;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .sample-video-wrap {{
    background: #0d1117;
    position: relative;
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .sample-video-wrap video {{
    display: block;
    width: 100%;
    height: 254px;
    object-fit: contain;
    background: #0d1117;
  }}
  .sample-print-grid {{
    display: flex;
    justify-content: center;
    gap: 18px;
    align-items: flex-start;
  }}
  .sample-print-card img {{
    display: block;
    height: 114px;
    width: auto;
    border: 1px solid #d8dee6;
    background: #0d1117;
  }}
  .sample-print-cap {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 6px;
    margin-top: 3px;
    font-size: 7.4pt;
    color: #2c3540;
  }}
  .sample-print-cap strong {{ color: #161c24; }}
  .sample-print-cap a {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 6.9pt;
    color: #1c4e80;
  }}
  .hero-toolbar {{
    position: absolute;
    bottom: 7px;
    left: 6px;
    right: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 4px;
    pointer-events: none;
  }}
  .hero-toolbar > * {{ pointer-events: auto; }}
  .hero-toolbar .vbtn {{ padding: 2.5px 5px; font-size: 6.9pt; }}
  .explode-wrap {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid #cfd6df;
    border-radius: 3px;
    padding: 2.5px 6px;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 6.9pt;
    font-weight: 700;
    color: #161c24;
  }}
  .explode-wrap input[type="range"] {{
    width: 48px;
    accent-color: #c4701a;
    cursor: pointer;
    margin: 0;
  }}
  .mini-btns {{ display: inline-flex; gap: 3px; }}

  figure {{ margin: 0; padding: 0; }}
  figure img {{ display: block; width: 100%; height: auto; background: #ffffff; }}
  .fig1-img {{ max-height: 204px; object-fit: contain; }}
  .fig3-img {{ max-height: 332px; object-fit: contain; border: 1px solid #e2e7ee; }}
  .fig4-img {{ max-height: 142px; object-fit: contain; }}
  .fig5-img, .fig6-img {{ max-height: 184px; object-fit: contain; }}
  figcaption {{ font-size: 7.8pt; color: #4f5b69; margin-top: 4px; line-height: 1.35; }}

  /* Interactive 3D Attach/Detach & Split Orient/Focus Viewers (Screen-only) */
  .attach-stage {{
    position: relative;
    border: 1px solid #e4e9f0;
    border-radius: 3px;
    background: radial-gradient(circle at 50% 44%, #ffffff 0%, #f1f4f8 100%);
    overflow: hidden;
  }}
  #attach-canvas {{
    display: block;
    width: 100%;
    height: 335px;
    cursor: grab;
    touch-action: none;
  }}
  .orient-split-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .orient-canvas {{
    display: block;
    width: 100%;
    height: 275px;
    cursor: grab;
    touch-action: none;
  }}
  #attach-canvas:active, .orient-canvas:active {{ cursor: grabbing; }}
  .sim-cam-pip {{
    position: absolute;
    top: 34px;
    right: 8px;
    width: 96px;
    height: 96px;
    border: 1.5px solid #303844;
    border-radius: 2px;
    background: #080a0d;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(22, 28, 36, 0.20);
    pointer-events: none;
  }}
  .sim-cam-pip img {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform-origin: center center;
    will-change: transform, filter;
  }}
  .orient-desc-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-top: 6px;
  }}
  .attach-controls {{
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid #cfd6df;
    border-radius: 3px;
    padding: 4px 9px;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 7.5pt;
    font-weight: 700;
    color: #161c24;
  }}
  .attach-controls input[type="range"] {{
    width: 150px;
    accent-color: #c4701a;
    cursor: pointer;
    margin: 0;
  }}
  .step-cards-3 {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 8px;
    margin-top: 8px;
  }}
  .step-card {{
    appearance: none;
    text-align: left;
    border: 1px solid #d8dee6;
    border-radius: 3px;
    background: #fafbfc;
    padding: 7px 9px;
    cursor: pointer;
    font-family: inherit;
    transition: border-color 0.12s ease, background 0.12s ease;
  }}
  .step-card:hover {{ border-color: #8c98a8; background: #f2f5f8; }}
  .step-card.active {{
    border-color: #c4701a;
    background: #fff9f2;
    box-shadow: inset 0 0 0 1px #c4701a;
  }}
  .step-card .sc-title {{ font-size: 8.1pt; font-weight: 700; color: #161c24; margin-bottom: 2px; }}
  .step-card.active .sc-title {{ color: #a3590f; }}
  .step-card .sc-desc {{ font-size: 7.5pt; color: #4a5564; line-height: 1.32; }}
  .step-print-col {{ text-align: left; padding: 3px 4px 0 4px; }}
  .step-print-col .col-title {{ font-size: 8.2pt; font-weight: 700; color: #161c24; margin-bottom: 2px; }}
  .step-print-col .col-sub {{ font-size: 7.5pt; color: #4a5564; line-height: 1.34; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 8pt; }}
  th {{
    text-align: left;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 7.2pt;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #5f6a78;
    border-bottom: 1.2px solid #161c24;
    padding: 3px 4px 3px 0;
  }}
  td {{ border-bottom: 1px solid #e6eaf0; padding: 3.2px 4px 3.2px 0; vertical-align: top; }}
  td.k {{ font-weight: 600; color: #161c24; width: 47%; }}
  td.v {{ color: #2c3540; }}
  .full-spec-table td.k {{ width: 22%; }}
  .compact-table td {{ padding: 3.4px 4px 3.4px 0; font-size: 7.9pt; }}
  .mono {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 7.6pt; }}
  .num-badge {{
    display: inline-block; width: 16px; height: 16px; line-height: 16px; text-align: center;
    border-radius: 50%; font-size: 7.5pt; font-weight: 700; color: #ffffff;
  }}
  .b1 {{ background: #5c6674; }} .b2 {{ background: #125c2e; }} .b3 {{ background: #262d36; }}
  .b4 {{ background: #336694; }} .b5 {{ background: #c4701a; }} .b6 {{ background: #a67a18; }} .b7 {{ background: #948874; }} .bt {{ background: #2475a8; }}

  .compact-list {{ margin: 3px 0 0 0; padding-left: 14px; font-size: 8pt; line-height: 1.35; color: #2c3540; }}
  .compact-list li {{ margin-bottom: 3.5px; }}
  a {{ color: #1c4e80; text-decoration: none; border-bottom: 1px solid #b8cde0; }}
  .page-footer {{
    margin-top: 8px; padding-top: 4px; border-top: 1px solid #d8dee6;
    display: flex; justify-content: space-between;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 7pt; color: #7a8594;
  }}

  /* Bottom 6-STL Inspector */
  .viewer-section {{ margin-top: 22px; padding-top: 14px; border-top: 2px solid #161c24; }}
  .viewer-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }}
  .viewer-head .vh-title {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 9pt; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; color: #161c24;
  }}
  .viewer-head .vh-hint {{ font-size: 7.8pt; color: #5f6a78; }}
  .viewer-tabs {{ display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }}
  .vtab {{
    appearance: none; border: 1px solid #cfd6df; background: #f7f9fb; color: #2c3540;
    font-family: "Segoe UI", Arial, sans-serif; font-size: 8pt; font-weight: 600;
    padding: 5px 10px; border-radius: 3px; cursor: pointer;
  }}
  .vtab:hover {{ border-color: #8c98a8; background: #eef2f6; }}
  .vtab.active {{ background: #161c24; border-color: #161c24; color: #ffffff; }}
  .viewer-stage {{
    position: relative; border: 1px solid #d8dee6; border-radius: 3px;
    background: radial-gradient(circle at 50% 42%, #ffffff 0%, #f1f4f8 100%); overflow: hidden;
  }}
  #stl-canvas {{ display: block; width: 100%; height: 400px; cursor: grab; touch-action: none; }}
  #stl-canvas:active {{ cursor: grabbing; }}
  .viewer-controls {{ position: absolute; top: 10px; right: 10px; display: flex; gap: 4px; flex-wrap: wrap; }}
  .vbtn {{
    appearance: none; border: 1px solid #cfd6df; background: rgba(255, 255, 255, 0.92); color: #161c24;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 7.4pt; font-weight: 700;
    padding: 3px 7px; border-radius: 3px; cursor: pointer;
  }}
  .vbtn:hover {{ background: #ffffff; border-color: #161c24; }}
  .vbtn.on {{ background: #c4701a; border-color: #c4701a; color: #ffffff; }}
  .viewer-meta {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    padding: 8px 10px; border-top: 1px solid #e2e7ee; background: #fafbfc; font-size: 8pt;
  }}
  .vm-desc {{ color: #2c3540; }}
  .vm-stats {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 7.6pt; color: #4a5564; }}
  .viewer-topbar-note {{
    display: flex; justify-content: space-between; align-items: center;
    background: #f6f8fa; border: 1px solid #e2e7ee; border-radius: 3px;
    padding: 5px 10px; margin-bottom: 10px; font-size: 8pt; color: #3c4654;
  }}
  .viewer-topbar-note a {{ font-weight: 700; color: #c4701a; border-bottom-color: #e6c39c; }}
</style>
</head>
<body>

<div class="sheet">
  <div class="viewer-topbar-note no-print">
    <span>Left-drag: orbit · Right-drag or Shift-drag: pan · Scroll: zoom</span>
    <span><a href="#sample-data">Sample Data &darr;</a> &nbsp;·&nbsp; <a href="#attach-3d">Attach / Detach &darr;</a> &nbsp;·&nbsp; <a href="#orient-3d">Orient &amp; Focus &darr;</a> &nbsp;·&nbsp; <a href="#interactive-3d">STL Inspector &darr;</a> &nbsp;·&nbsp; <a href="javascript:window.print()">Print PDF</a></span>
  </div>

  <!-- PAGE 1 -->
  <div class="masthead">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>{html.escape(data['title'])}</h1>
    </div>
    <div class="doc-meta">
      {html.escape(data['doc_type'].upper())}<br>
      UNITS: {html.escape(data['units'].upper())} · PAGE 1 / 3
    </div>
  </div>

  <p class="lead">{inline_md(data['lead'])}</p>

  <!-- FIG 1: LIVE INTERACTIVE 3D HERO ON SCREEN; STATIC HIGH-RES FIGURE IN PRINT/PDF -->
  <figure style="margin-bottom:8px;">
    <div class="figure-box">
      <!-- Screen interactive 3D hero -->
      <div class="hero-3d-grid no-print">
        <div class="hero-panel">
          <div class="hero-panel-bar">
            <span>{inline_md(f1.get('Panel A', 'A. Adult Mouse (86 mm body)'))}</span>
          </div>
          <canvas id="hero-body-canvas" class="hero-canvas"></canvas>
          <div class="hero-toolbar">
            <button type="button" class="vbtn on" id="hero-tether-btn">Tether</button>
            <div class="mini-btns">
              <button class="vbtn" data-hero="body" data-v="iso">3/4</button>
              <button class="vbtn" data-hero="body" data-v="front">Front</button>
              <button class="vbtn" data-hero="body" data-v="side">Side</button>
              <button class="vbtn" data-hero="body" data-v="top">Top</button>
              <button class="vbtn" data-hero="body" data-v="reset">Reset</button>
            </div>
          </div>
        </div>
        <div class="hero-panel">
          <div class="hero-panel-bar">
            <span>{inline_md(f1.get('Panel B', 'B. Skull Reference & Optical Axis'))}</span>
          </div>
          <canvas id="hero-skull-canvas" class="hero-canvas"></canvas>
          <div class="hero-toolbar">
            <label class="explode-wrap">Explode <input id="hero-explode" type="range" min="0" max="100" value="0"></label>
            <div class="mini-btns">
              <button class="vbtn" data-hero="skull" data-v="iso">3/4</button>
              <button class="vbtn" data-hero="skull" data-v="rear">Rear</button>
              <button class="vbtn" data-hero="skull" data-v="side">Side</button>
              <button class="vbtn" data-hero="skull" data-v="reset">Reset</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Print/PDF static hero -->
      <div class="print-only">
        <div class="panel-headers-2">
          <div>{inline_md(f1.get('Panel A', 'A. Adult Mouse (86 mm body)'))}</div>
          <div>{inline_md(f1.get('Panel B', 'B. Skull Reference & Optical Axis'))}</div>
        </div>
        <img class="fig1-img" src="{embed_image(f1.get('Image', 'images/fig1-assembled.png'))}" alt="Adult mouse model and skull reference">
      </div>

      <div class="legend-strip">
        <span class="legend-item"><span class="dot" style="background:#6b7585;"></span>PCB Cap</span>
        <span class="legend-item"><span class="dot" style="background:#2e3640;"></span>Carrier</span>
        <span class="legend-item"><span class="dot" style="background:#336694;"></span>Sensor Clip</span>
        <span class="legend-item"><span class="dot" style="background:#c7731c;"></span>Baseplate</span>
        <span class="legend-item"><span class="dot" style="background:#cfa334;"></span>M2 Brass Insert &amp; Screw</span>
        <span class="legend-item"><span class="dot" style="background:#125c2e;"></span>Camera PCB &amp; Lens</span>
        <span class="legend-item"><span class="dot" style="background:#b85810;"></span>Flex Ribbon</span>
        <span class="legend-item"><span class="dot" style="background:#d93817;"></span>Optical Axis</span>
      </div>
    </div>
    <figcaption><strong>Fig. 1</strong> — {inline_md(f1.get('Caption', ''))}</figcaption>
  </figure>

  <div class="grid-two" style="margin-bottom:6px;">
    <div>
      <h2 style="margin-top:0;">Mechanical &amp; Mass Specifications</h2>
      <table><tbody>
{spec_rows(data['mech_specs'])}
      </tbody></table>
    </div>
    <div>
      <h2 style="margin-top:0;">Optics, Hardware &amp; Fabrication</h2>
      <table><tbody>
{spec_rows(data['opt_specs'])}
      </tbody></table>
    </div>
  </div>

  <h2>{html.escape(f2.get('heading', 'Dimensions & Multiview Envelope'))}</h2>
  <figure>
    <img style="border:1px solid #e2e7ee;" src="{embed_image(f2.get('Image', 'images/fig2-orthographic.png'))}" alt="Front, side profile, and top views with overall millimeter dimensions">
    <figcaption><strong>Fig. 2</strong> — {inline_md(f2.get('Caption', ''))}</figcaption>
  </figure>

  <div class="page-footer">
    <span>{html.escape(footer_brand)}</span>
    <span>ALL DIMENSIONS IN {html.escape(data['units'].upper())}</span>
  </div>

  <!-- PAGE 2 -->
  <div class="page-break"></div>

  <div class="masthead">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>{html.escape(data['page2_title'])}</h1>
    </div>
    <div class="doc-meta">
      {html.escape(data['doc_type'].upper())}<br>
      UNITS: {html.escape(data['units'].upper())} · PAGE 2 / 3
    </div>
  </div>

  <h2>Exploded Assembly &amp; Included STL Parts</h2>
  <div class="grid-exploded">
    <figure>
      <img class="fig3-img" src="{embed_image(f3.get('Image', 'images/fig3-exploded.png'))}" alt="Exploded assembly along dorsal mounting axis numbered 1 to 7">
      <figcaption><strong>Fig. 3</strong> — {inline_md(f3.get('Caption', ''))}</figcaption>
    </figure>
    <div>
      <table class="compact-table">
        <thead>
          <tr><th>#</th><th>Component &amp; STL File</th><th>Size (mm)</th><th>Vol (mm³)</th></tr>
        </thead>
        <tbody>
{chr(10).join(bom_rows_html)}
        </tbody>
      </table>
      <p style="font-size:7.6pt;color:#5f6a78;margin:6px 0 0 0;">{inline_md(data['bom_note'])}</p>
    </div>
  </div>

  <h2 style="margin-top:10px;">{html.escape(f4.get('heading', 'Baseplate Surgical Interface & Installed M2 Hardware'))}</h2>
  <figure style="margin-bottom:6px;">
    <div class="figure-box">
      <img class="fig4-img" src="{embed_image(f4.get('Image', 'images/fig4-baseplate.png'))}" alt="Uncut tapered baseplate, skull-contoured baseplate with M2 brass heat-set insert and set screw installed, and inverted contoured underside">
      <div class="panel-headers-3">
{bp_cols_html}
      </div>
    </div>
    <figcaption><strong>Fig. 4</strong> — {inline_md(f4.get('Caption', ''))}</figcaption>
  </figure>

  <h2 id="sample-data" style="margin-top:8px;">Sample Data</h2>
  <div class="figure-box" style="margin-bottom:4px;">
    <!-- Screen embedded HTML5 video players -->
    <div class="sample-grid no-print">
      <div class="sample-card">
        <div class="hero-panel-bar">
          <span>Eye Camera View</span>
          <a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" target="_blank" rel="noopener">MP4 &#8599;</a>
        </div>
        <div class="sample-video-wrap">
          <video controls playsinline loop muted preload="metadata" poster="{embed_image('images/sample-eye-poster.jpg')}">
            <source src="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" type="video/mp4">
          </video>
        </div>
      </div>
      <div class="sample-card">
        <div class="hero-panel-bar">
          <span>External View (Freely Moving Mouse)</span>
          <a href="https://shop.freemocap.org/sfn/animal-mouse-external.mp4" target="_blank" rel="noopener">MP4 &#8599;</a>
        </div>
        <div class="sample-video-wrap">
          <video controls playsinline loop muted preload="metadata" poster="{embed_image('images/sample-external-poster.jpg')}">
            <source src="https://shop.freemocap.org/sfn/animal-mouse-external.mp4" type="video/mp4">
          </video>
        </div>
      </div>
    </div>

    <!-- Print/PDF static video stills with direct links -->
    <div class="print-only">
      <div class="sample-print-grid">
        <div class="sample-print-card">
          <a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" style="border:none;display:block;">
            <img src="{embed_image('images/sample-eye-poster.jpg')}" alt="Sample IR eye camera recording">
          </a>
          <div class="sample-print-cap">
            <strong>Eye Camera</strong>
            <a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4">MP4 &#8599;</a>
          </div>
        </div>
        <div class="sample-print-card">
          <a href="https://shop.freemocap.org/sfn/animal-mouse-external.mp4" style="border:none;display:block;">
            <img src="{embed_image('images/sample-external-poster.jpg')}" alt="Sample external freely moving mouse recording">
          </a>
          <div class="sample-print-cap">
            <strong>External View (Freely Moving)</strong>
            <a href="https://shop.freemocap.org/sfn/animal-mouse-external.mp4">MP4 &#8599;</a>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="page-footer">
    <span>{html.escape(footer_brand)}</span>
    <span>ALL DIMENSIONS IN {html.escape(data['units'].upper())} · PAGE 2 / 3</span>
  </div>

  <!-- PAGE 3 -->
  <div class="page-break"></div>

  <div class="masthead">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>{html.escape(data['page3_title'])}</h1>
    </div>
    <div class="doc-meta">
      {html.escape(data['doc_type'].upper())}<br>
      UNITS: {html.escape(data['units'].upper())} · PAGE 3 / 3
    </div>
  </div>

  <h2 id="attach-3d">{html.escape(f5.get('heading', 'Session Attach & Detach Procedure'))}</h2>
  <figure style="margin-bottom:8px;">
    <div class="figure-box">
      <!-- Screen interactive 3D attach/detach sequence -->
      <div class="no-print">
        <div class="attach-stage">
          <div class="hero-panel-bar">
            <span>Session Attach &amp; Detach</span>
            <span class="hp-hint">Drag to orbit · Click steps below</span>
          </div>
          <canvas id="attach-canvas"></canvas>
          <div class="hero-toolbar">
            <div class="attach-controls">
              <button type="button" class="vbtn on" id="attach-play">Play</button>
              <span>Detached</span>
              <input id="attach-slider" type="range" min="0" max="100" value="45">
              <span>Locked</span>
            </div>
            <div class="mini-btns">
              <button type="button" class="vbtn" data-attach-v="rear34">Rear 3/4</button>
              <button type="button" class="vbtn" data-attach-v="screw">Screw Zoom</button>
              <button type="button" class="vbtn" data-attach-v="side">Side</button>
              <button type="button" class="vbtn" data-attach-v="reset">Reset</button>
            </div>
          </div>
        </div>
        <div class="step-cards-3" id="attach-step-cards">
{step_cards_screen_html}
        </div>
      </div>

      <!-- Print/PDF static 3-panel attach/detach sequence -->
      <div class="print-only">
        <img class="fig5-img" src="{embed_image(f5.get('Image', 'images/fig5-attach-detach.png'))}" alt="Three-step attach and detach sequence showing M2 set screw release, rotate-in engagement on the front dovetail rim, and set screw locking">
        <div class="panel-headers-3" style="text-align:left;margin-top:4px;">
{step_cols_print_html}
        </div>
      </div>
    </div>
    <figcaption><strong>Fig. 5</strong> — {inline_md(f5.get('Caption', ''))}</figcaption>
  </figure>

  <h2 id="orient-3d" style="margin-top:8px;">{html.escape(f6.get('heading', 'Camera Orientation & Lens Focus'))}</h2>
  <figure style="margin-bottom:8px;">
    <div class="figure-box">
      <!-- Screen interactive side-by-side Orientation & Focus viewers -->
      <div class="no-print">
        <div class="orient-split-grid">
          <div class="attach-stage">
            <div class="hero-panel-bar">
              <span>A. Camera Orientation (Ball Joint)</span>
            </div>
            <canvas id="orient-aim-canvas" class="orient-canvas"></canvas>
            <div class="sim-cam-pip">
              <img id="sim-aim-img" src="{embed_image('viewer/sim-cam-pov.png')}" alt="Simulated camera view during orientation">
            </div>
            <div class="hero-toolbar">
              <div class="attach-controls" style="padding:2.5px 6px;gap:5px;">
                <button type="button" class="vbtn" id="aim-play">Play</button>
                <input id="aim-slider" type="range" min="0" max="100" value="15" style="width:92px;">
              </div>
              <div class="mini-btns">
                <button type="button" class="vbtn" data-aim-v="reset">Reset</button>
              </div>
            </div>
          </div>
          <div class="attach-stage">
            <div class="hero-panel-bar">
              <span>B. Lens Focus (M4 Adjuster)</span>
            </div>
            <canvas id="orient-focus-canvas" class="orient-canvas"></canvas>
            <div class="sim-cam-pip">
              <img id="sim-focus-img" src="{embed_image('viewer/sim-cam-pov.png')}" alt="Simulated camera view during focusing">
            </div>
            <div class="hero-toolbar">
              <div class="attach-controls" style="padding:2.5px 6px;gap:5px;">
                <button type="button" class="vbtn" id="focus-play">Play</button>
                <input id="focus-slider" type="range" min="0" max="100" value="15" style="width:92px;">
              </div>
              <div class="mini-btns">
                <button type="button" class="vbtn" data-focus-v="reset">Reset</button>
              </div>
            </div>
          </div>
        </div>
        <div class="orient-desc-2">
{orient_cols_html}
        </div>
      </div>

      <!-- Print/PDF static 2-panel orient & focus figure -->
      <div class="print-only">
        <img class="fig6-img" src="{embed_image(f6.get('Image', 'images/fig6-orient-focus.png'))}" alt="Side-by-side camera orientation and M4 lens focus diagrams">
        <div class="orient-desc-2">
{orient_cols_html}
        </div>
      </div>
    </div>
    <figcaption><strong>Fig. 6</strong> — {inline_md(f6.get('Caption', ''))}</figcaption>
  </figure>

{hw_specs_block}
  <div class="grid-two" style="margin-top:10px;">
    <div>
      <h2 style="margin-top:2px;">Baseplating &amp; Assembly</h2>
      <ul class="compact-list">
{surg_html}
      </ul>
    </div>
    <div>
      <h2 style="margin-top:2px;">3D Printing</h2>
      <ul class="compact-list">
{print_html}
      </ul>
    </div>
  </div>

  <div class="page-footer">
    <span>{html.escape(footer_brand)}</span>
    <span>{SLUG.upper()} (.HTML · .PDF · .MD) · IMAGES/ · STLS/</span>
  </div>

  <!-- FULL INDIVIDUAL STL INSPECTOR AT END (Screen-only) -->
  <section id="interactive-3d" class="viewer-section no-print">
    <div class="viewer-head">
      <span class="vh-title">STL Inspector</span>
      <span class="vh-hint">Drag: orbit · Right/Shift-drag: pan · Scroll: zoom · Double-click: reset</span>
    </div>
    <div class="viewer-tabs" id="viewer-tabs">
{tabs_html}
    </div>
    <div class="viewer-stage">
      <canvas id="stl-canvas"></canvas>
      <div class="viewer-controls">
        <button class="vbtn" data-view="iso">Iso</button>
        <button class="vbtn" data-view="front">Front</button>
        <button class="vbtn" data-view="side">Side</button>
        <button class="vbtn" data-view="top">Top</button>
        <button class="vbtn" data-view="bottom">Bottom</button>
        <button class="vbtn" id="btn-wire">Wire</button>
        <button class="vbtn" id="btn-reset">Reset</button>
      </div>
      <div class="viewer-meta">
        <span class="vm-desc" id="vm-desc"></span>
        <span class="vm-stats" id="vm-stats"></span>
      </div>
    </div>
  </section>
</div>

<script id="hero-data" type="application/json">{hero_scene_json}</script>
<script id="stl-data" type="application/json">{models_json}</script>
<script>
(function() {{
  const VS = `
    attribute vec3 aPos;
    attribute vec3 aNorm;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform mat4 uModel;
    uniform vec3 uOffset;
    varying vec3 vNorm;
    varying vec3 vViewPos;
    void main() {{
      vec4 wp = uModel * vec4(aPos, 1.0);
      vec4 vp = uView * vec4(wp.xyz + uOffset, 1.0);
      vViewPos = vp.xyz;
      vNorm = normalize(mat3(uView) * (mat3(uModel) * aNorm));
      gl_Position = uProj * vp;
    }}
  `;
  const FS = `
    precision mediump float;
    uniform vec3 uColor;
    uniform float uWire;
    varying vec3 vNorm;
    varying vec3 vViewPos;
    void main() {{
      if (uWire > 0.5) {{ gl_FragColor = vec4(0.14, 0.19, 0.25, 0.45); return; }}
      vec3 N = normalize(vNorm);
      if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(-vViewPos);
      vec3 L1 = normalize(vec3(0.55, 0.72, 0.85));
      vec3 L2 = normalize(vec3(-0.75, 0.25, 0.45));
      vec3 L3 = normalize(vec3(0.10, -0.60, -0.55));
      float d1 = max(dot(N, L1), 0.0);
      float d2 = max(dot(N, L2), 0.0);
      float d3 = max(dot(N, L3), 0.0);
      vec3 H1 = normalize(L1 + V);
      float spec = pow(max(dot(N, H1), 0.0), 36.0) * 0.22;
      float hemi = 0.26 + 0.14 * N.y;
      vec3 col = uColor * (hemi + 0.68 * d1 + 0.28 * d2 + 0.16 * d3) + vec3(spec);
      gl_FragColor = vec4(col, 1.0);
    }}
  `;

  async function decompressDeflate(b64) {{
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const ds = new DecompressionStream("deflate");
    const w = ds.writable.getWriter();
    w.write(bytes); w.close();
    const buf = await new Response(ds.readable).arrayBuffer();
    return new Int16Array(buf);
  }}

  const MAT4_ID = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);

  function mat4Translate(tx, ty, tz) {{
    return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, tx,ty,tz,1]);
  }}

  function mat4PivotRotZTrans(px, py, pz, radZ, tx, ty, tz) {{
    const c = Math.cos(radZ), s = Math.sin(radZ);
    const ox = px + tx - c * px + s * py;
    const oy = py + ty - s * px - c * py;
    return new Float32Array([
       c,  s, 0, 0,
      -s,  c, 0, 0,
       0,  0, 1, 0,
      ox, oy, tz, 1
    ]);
  }}

  function mat4PivotAxisRot(px, py, pz, ux, uy, uz, rad, tx=0, ty=0, tz=0) {{
    const len = Math.hypot(ux, uy, uz) || 1;
    ux /= len; uy /= len; uz /= len;
    const c = Math.cos(rad), s = Math.sin(rad), t = 1 - c;
    const r00 = t*ux*ux + c,    r01 = t*ux*uy - s*uz, r02 = t*ux*uz + s*uy;
    const r10 = t*ux*uy + s*uz, r11 = t*uy*uy + c,    r12 = t*uy*uz - s*ux;
    const r20 = t*ux*uz - s*uy, r21 = t*uy*uz + s*ux, r22 = t*uz*uz + c;
    const ox = px + tx - (r00*px + r01*py + r02*pz);
    const oy = py + ty - (r10*px + r11*py + r12*pz);
    const oz = pz + tz - (r20*px + r21*py + r22*pz);
    return new Float32Array([
      r00, r10, r20, 0,
      r01, r11, r21, 0,
      r02, r12, r22, 0,
      ox,  oy,  oz,  1
    ]);
  }}

  function mat4Ortho(l, r, b, t, n, f) {{
    return new Float32Array([
      2/(r-l),0,0,0, 0,2/(t-b),0,0, 0,0,-2/(f-n),0,
      -(r+l)/(r-l), -(t+b)/(t-b), -(f+n)/(f-n), 1
    ]);
  }}

  function mat4LookAt(eye, target, up) {{
    let zx=eye[0]-target[0], zy=eye[1]-target[1], zz=eye[2]-target[2];
    const zl=Math.hypot(zx,zy,zz)||1; zx/=zl; zy/=zl; zz/=zl;
    let xx=up[1]*zz-up[2]*zy, xy=up[2]*zx-up[0]*zz, xz=up[0]*zy-up[1]*zx;
    const xl=Math.hypot(xx,xy,xz)||1; xx/=xl; xy/=xl; xz/=xl;
    const yx=zy*xz-zz*xy, yy=zz*xx-zx*xz, yz=zx*xy-zy*xx;
    return new Float32Array([
      xx,yx,zx,0, xy,yy,zy,0, xz,yz,zz,0,
      -(xx*eye[0]+xy*eye[1]+xz*eye[2]),
      -(yx*eye[0]+yy*eye[1]+yz*eye[2]),
      -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
    ]);
  }}

  function createViewer(canvas, opts) {{
    const gl = canvas && canvas.getContext("webgl", {{ antialias: true, alpha: true }});
    if (!gl) return null;
    const compile = (t, s) => {{ const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh); return sh; }};
    const prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VS));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog);
    gl.useProgram(prog);

    const loc = {{
      aPos: gl.getAttribLocation(prog, "aPos"),
      aNorm: gl.getAttribLocation(prog, "aNorm"),
      uProj: gl.getUniformLocation(prog, "uProj"),
      uView: gl.getUniformLocation(prog, "uView"),
      uModel: gl.getUniformLocation(prog, "uModel"),
      uOffset: gl.getUniformLocation(prog, "uOffset"),
      uColor: gl.getUniformLocation(prog, "uColor"),
      uWire: gl.getUniformLocation(prog, "uWire"),
    }};

    const state = {{
      azim: opts.azim ?? 40,
      elev: opts.elev ?? 18,
      defAzim: opts.azim ?? 40,
      defElev: opts.elev ?? 18,
      zoom: opts.zoom ?? 1.0,
      defZoom: opts.zoom ?? 1.0,
      explode: 0.0,
      wire: false,
      radius: 25.0,
      centerCAD: [0, 0, 0],
      pan: opts.pan ? [...opts.pan] : [0, 0, 0],
      defPan: opts.pan ? [...opts.pan] : [0, 0, 0],
      targetOffsetY: opts.targetOffsetY ?? 0.0,
      getModelMatrix: opts.getModelMatrix || null,
      shouldHidePart: opts.shouldHidePart || null,
      parts: [],
    }};

    async function setMeshes(submeshes, buildWire) {{
      const decoded = [];
      let minX=Infinity, minY=Infinity, minZ=Infinity, maxX=-Infinity, maxY=-Infinity, maxZ=-Infinity;
      for (const sm of submeshes) {{
        const q = await decompressDeflate(sm.b64);
        const n = sm.n, pos = new Float32Array(n * 9);
        const [ox, oy, oz] = sm.min, s = sm.invScale;
        const skipBounds = sm.id && sm.id.startsWith("tether_");
        for (let i = 0; i < n * 9; i += 3) {{
          const x = ox + q[i]*s, y = oy + q[i+1]*s, z = oz + q[i+2]*s;
          pos[i]=x; pos[i+1]=y; pos[i+2]=z;
          if (!skipBounds) {{
            if (x<minX) minX=x; if (x>maxX) maxX=x;
            if (y<minY) minY=y; if (y>maxY) maxY=y;
            if (z<minZ) minZ=z; if (z>maxZ) maxZ=z;
          }}
        }}
        decoded.push({{ pos, n, sm }});
      }}
      const cx=(minX+maxX)*0.5, cy=(minY+maxY)*0.5, cz=(minZ+maxZ)*0.5;
      state.centerCAD = [cx, cy, cz];
      state.radius = Math.hypot(maxX-minX, maxY-minY, maxZ-minZ)*0.5 || 1.0;

      // Release old buffers if re-loading
      for (const p of state.parts) {{
        gl.deleteBuffer(p.posBuf); gl.deleteBuffer(p.normBuf);
        if (p.wireBuf) gl.deleteBuffer(p.wireBuf);
      }}
      state.parts = [];

      for (const item of decoded) {{
        const {{ pos, n, sm }} = item;
        const norm = new Float32Array(n * 9);
        const wire = buildWire ? new Float32Array(n * 18) : null;
        const smoothMap = sm.smooth ? new Map() : null;

        for (let t = 0; t < n; t++) {{
          const o = t * 9;
          for (let v = 0; v < 3; v++) {{
            const k = o + v*3;
            const x = pos[k]-cx, y = pos[k+1]-cy, z = pos[k+2]-cz;
            // Z-up CAD -> Y-up WebGL: (x, y, z) -> (x, z, -y)
            pos[k] = x; pos[k+1] = z; pos[k+2] = -y;
          }}
          const ax=pos[o], ay=pos[o+1], az=pos[o+2];
          const bx=pos[o+3], by=pos[o+4], bz=pos[o+5];
          const cx2=pos[o+6], cy2=pos[o+7], cz2=pos[o+8];
          const e1x=bx-ax, e1y=by-ay, e1z=bz-az;
          const e2x=cx2-ax, e2y=cy2-ay, e2z=cz2-az;
          let nx=e1y*e2z-e1z*e2y, ny=e1z*e2x-e1x*e2z, nz=e1x*e2y-e1y*e2x;
          const nl = Math.hypot(nx, ny, nz) || 1;
          nx/=nl; ny/=nl; nz/=nl;
          for (let v = 0; v < 3; v++) {{
            const k = o + v*3;
            norm[k]=nx; norm[k+1]=ny; norm[k+2]=nz;
            if (smoothMap) {{
              const key = Math.round(pos[k]*20)+","+Math.round(pos[k+1]*20)+","+Math.round(pos[k+2]*20);
              let acc = smoothMap.get(key);
              if (!acc) {{ acc = [0, 0, 0]; smoothMap.set(key, acc); }}
              acc[0]+=nx; acc[1]+=ny; acc[2]+=nz;
            }}
          }}
          if (wire) {{
            const wo = t*18;
            wire[wo]=ax; wire[wo+1]=ay; wire[wo+2]=az; wire[wo+3]=bx; wire[wo+4]=by; wire[wo+5]=bz;
            wire[wo+6]=bx; wire[wo+7]=by; wire[wo+8]=bz; wire[wo+9]=cx2; wire[wo+10]=cy2; wire[wo+11]=cz2;
            wire[wo+12]=cx2; wire[wo+13]=cy2; wire[wo+14]=cz2; wire[wo+15]=ax; wire[wo+16]=ay; wire[wo+17]=az;
          }}
        }}
        if (smoothMap) {{
          for (let i = 0; i < n*9; i += 3) {{
            const key = Math.round(pos[i]*20)+","+Math.round(pos[i+1]*20)+","+Math.round(pos[i+2]*20);
            const acc = smoothMap.get(key);
            if (acc) {{
              const nl = Math.hypot(acc[0], acc[1], acc[2]) || 1;
              norm[i]=acc[0]/nl; norm[i+1]=acc[1]/nl; norm[i+2]=acc[2]/nl;
            }}
          }}
        }}

        const posBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, posBuf); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW);
        const normBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, normBuf); gl.bufferData(gl.ARRAY_BUFFER, norm, gl.STATIC_DRAW);
        let wireBuf = null;
        if (wire) {{ wireBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, wireBuf); gl.bufferData(gl.ARRAY_BUFFER, wire, gl.STATIC_DRAW); }}

        const ex = sm.explode || [0, 0, 0];
        // Map CAD explode [dx, dy, dz] to WebGL [dx, dz, -dy]
        state.parts.push({{
          id: sm.id || "",
          posBuf, normBuf, wireBuf,
          count: n*3, wireCount: n*6,
          color: sm.color,
          explodeGL: [ex[0], ex[2], -ex[1]],
        }});
      }}
      render();
    }}

    function render() {{
      if (!state.parts.length) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = Math.floor(canvas.clientWidth * dpr), h = Math.floor(canvas.clientHeight * dpr);
      if (w < 2 || h < 2) return;
      if (canvas.width !== w || canvas.height !== h) {{ canvas.width = w; canvas.height = h; }}

      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);

      const aspect = canvas.width / Math.max(canvas.height, 1);
      const exScale = 1.0 + state.explode * 0.65;
      const halfH = (state.radius * 1.05 * exScale) / state.zoom;
      const halfW = halfH * aspect;
      const dist = state.radius * 5.0;
      const proj = mat4Ortho(-halfW, halfW, -halfH, halfH, 0.1, dist * 4.0);

      const a = state.azim * Math.PI / 180;
      const e = Math.max(-89, Math.min(89, state.elev)) * Math.PI / 180;
      const tx = state.pan[0];
      const ty = state.targetOffsetY + state.explode * 24.0 + state.pan[1];
      const tz = state.pan[2];
      const eye = [
        tx + dist * Math.cos(e) * Math.sin(a),
        ty + dist * Math.sin(e),
        tz + dist * Math.cos(e) * Math.cos(a),
      ];
      const view = mat4LookAt(eye, [tx, ty, tz], [0, 1, 0]);

      gl.uniformMatrix4fv(loc.uProj, false, proj);
      gl.uniformMatrix4fv(loc.uView, false, view);
      gl.enableVertexAttribArray(loc.aPos);
      gl.enableVertexAttribArray(loc.aNorm);
      gl.uniform1f(loc.uWire, 0.0);

      for (const p of state.parts) {{
        if (p.id === "optical_axis" && state.explode > 0.04) continue;
        if (state.shouldHidePart && state.shouldHidePart(p, state)) continue;
        const mmat = state.getModelMatrix ? state.getModelMatrix(p, state) : MAT4_ID;
        gl.uniformMatrix4fv(loc.uModel, false, mmat);
        gl.uniform3f(loc.uOffset, p.explodeGL[0]*state.explode, p.explodeGL[1]*state.explode, p.explodeGL[2]*state.explode);
        gl.uniform3fv(loc.uColor, p.color);
        gl.bindBuffer(gl.ARRAY_BUFFER, p.posBuf); gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, p.normBuf); gl.vertexAttribPointer(loc.aNorm, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.TRIANGLES, 0, p.count);
      }}

      if (state.wire) {{
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.uniform1f(loc.uWire, 1.0); gl.disableVertexAttribArray(loc.aNorm);
        for (const p of state.parts) {{
          if (!p.wireBuf) continue;
          const mmat = state.getModelMatrix ? state.getModelMatrix(p, state) : MAT4_ID;
          gl.uniformMatrix4fv(loc.uModel, false, mmat);
          gl.uniform3f(loc.uOffset, p.explodeGL[0]*state.explode, p.explodeGL[1]*state.explode, p.explodeGL[2]*state.explode);
          gl.bindBuffer(gl.ARRAY_BUFFER, p.wireBuf); gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
          gl.drawArrays(gl.LINES, 0, p.wireCount);
        }}
        gl.disable(gl.BLEND);
      }}
    }}

    let dragMode = null, lx = 0, ly = 0;
    canvas.addEventListener("contextmenu", e => e.preventDefault());
    canvas.addEventListener("pointerdown", e => {{
      dragMode = (e.button === 1 || e.button === 2 || e.shiftKey) ? "pan" : "orbit";
      lx = e.clientX; ly = e.clientY;
      canvas.style.cursor = dragMode === "pan" ? "move" : "grabbing";
      canvas.setPointerCapture(e.pointerId);
    }});
    canvas.addEventListener("pointermove", e => {{
      if (!dragMode) return;
      const dx = e.clientX - lx, dy = e.clientY - ly;
      lx = e.clientX; ly = e.clientY;
      if (dragMode === "pan") {{
        const exScale = 1.0 + state.explode * 0.65;
        const halfH = (state.radius * 1.05 * exScale) / state.zoom;
        const mmPerPx = (2.0 * halfH) / Math.max(canvas.clientHeight, 1);
        const a = state.azim * Math.PI / 180;
        const el = Math.max(-89, Math.min(89, state.elev)) * Math.PI / 180;
        const ex = Math.cos(el) * Math.sin(a), ey = Math.sin(el), ez = Math.cos(el) * Math.cos(a);
        const rl = Math.hypot(ez, -ex) || 1;
        const rx = ez / rl, rz = -ex / rl;
        const ux = ey * rz, uy = ez * rx - ex * rz, uz = -ey * rx;
        state.pan[0] += (-rx * dx + ux * dy) * mmPerPx;
        state.pan[1] += (uy * dy) * mmPerPx;
        state.pan[2] += (-rz * dx + uz * dy) * mmPerPx;
      }} else {{
        state.azim -= dx * 0.55;
        state.elev = Math.max(-89, Math.min(89, state.elev + dy * 0.55));
      }}
      render();
    }});
    function endDrag() {{ dragMode = null; canvas.style.cursor = ""; }}
    canvas.addEventListener("pointerup", endDrag);
    canvas.addEventListener("pointercancel", endDrag);
    canvas.addEventListener("wheel", e => {{
      e.preventDefault();
      state.zoom = Math.max(0.45, Math.min(8.0, state.zoom * (e.deltaY > 0 ? 0.90 : 1.11)));
      render();
    }}, {{ passive: false }});
    canvas.addEventListener("dblclick", () => {{
      state.azim = state.defAzim; state.elev = state.defElev; state.zoom = state.defZoom; state.pan = [...state.defPan]; render();
    }});
    window.addEventListener("resize", render);

    return {{ state, setMeshes, render }};
  }}

  // 1. Initialize TOP Hero Interactive 3D Viewports (Panel A: Full Mouse Body, Panel B: Intact Skull + Explode)
  const HERO = JSON.parse(document.getElementById("hero-data").textContent || '{{"parts":[]}}');
  let showTether = true;
  const heroBody  = createViewer(document.getElementById("hero-body-canvas"),  {{
    azim: 54, elev: 16, zoom: 1.08, targetOffsetY: 5.5,
    shouldHidePart: (part) => !showTether && part.id.startsWith("tether_"),
  }});
  const heroSkull = createViewer(document.getElementById("hero-skull-canvas"), {{ azim: 44, elev: 16, zoom: 1.08 }});

  if (heroBody && HERO.parts.length) {{
    heroBody.setMeshes(HERO.parts.filter(p => p.scenes.includes("body")), false);
  }}
  if (heroSkull && HERO.parts.length) {{
    heroSkull.setMeshes(HERO.parts.filter(p => p.scenes.includes("skull")), false);
  }}

  const tetherBtn = document.getElementById("hero-tether-btn");
  if (tetherBtn && heroBody) {{
    tetherBtn.addEventListener("click", () => {{
      showTether = !showTether;
      tetherBtn.classList.toggle("on", showTether);
      heroBody.render();
    }});
  }}

  const expSlider = document.getElementById("hero-explode");
  if (expSlider && heroSkull) {{
    expSlider.addEventListener("input", () => {{
      heroSkull.state.explode = parseFloat(expSlider.value) / 100.0;
      heroSkull.render();
    }});
  }}
  document.querySelectorAll(".vbtn[data-hero]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const vw = btn.dataset.hero === "body" ? heroBody : heroSkull;
      if (!vw) return;
      const v = btn.dataset.v;
      if (v === "iso")   {{ vw.state.azim = vw.state.defAzim; vw.state.elev = vw.state.defElev; }}
      if (v === "rear")  {{ vw.state.azim = -140; vw.state.elev = 16; }}
      if (v === "front") {{ vw.state.azim = 90; vw.state.elev = 0; }}
      if (v === "side")  {{ vw.state.azim = 180; vw.state.elev = 0; }}
      if (v === "top")   {{ vw.state.azim = 0; vw.state.elev = 89; }}
      if (v === "reset") {{
        vw.state.azim = vw.state.defAzim; vw.state.elev = vw.state.defElev; vw.state.zoom = vw.state.defZoom; vw.state.pan = [0, 0, 0];
        if (btn.dataset.hero === "skull" && expSlider) {{ expSlider.value = "0"; vw.state.explode = 0; }}
      }}
      vw.render();
    }});
  }});

  // 1b. Initialize PAGE 3 Interactive 3D Attach / Detach Kinematics Viewport
  const KIN = HERO.kinematics || null;
  const attachSlider = document.getElementById("attach-slider");
  const attachPlayBtn = document.getElementById("attach-play");
  const attachStepCards = document.querySelectorAll("#attach-step-cards .step-card");
  let attachPct = 45.0; // 0 = Detached, 100 = Locked (start at Step 2 front-lip pivot!)
  let attachPlaying = false;
  let attachDir = 1;
  let attachHold = 0;
  let attachLastTs = 0;

  function computeAttachKinematics(pct) {{
    if (!KIN) return {{ screwMm: 0, deg: 0, tx: 0, ty: 0 }};
    const s = Math.max(0, Math.min(1, 1.0 - pct / 100.0)); // s=0 locked, s=1 detached
    const s1 = KIN.s1_end, s2 = KIN.s2_end;
    let screwMm = 0, deg = 0, tx = 0, ty = 0;
    if (s <= s1) {{
      const u = s / Math.max(s1, 1e-4);
      screwMm = KIN.screw_retract_mm * u;
    }} else if (s <= s2) {{
      screwMm = KIN.screw_retract_mm;
      const u = (s - s1) / Math.max(s2 - s1, 1e-4);
      deg = KIN.deg2 * u;
    }} else {{
      screwMm = KIN.screw_retract_mm;
      const u = (s - s2) / Math.max(1.0 - s2, 1e-4);
      deg = KIN.deg2 + (KIN.deg3 - KIN.deg2) * u;
      tx = KIN.dx3 * u;
      ty = KIN.dz3 * u;
    }}
    return {{ screwMm, deg, tx, ty }};
  }}

  const movableSet = new Set(KIN ? KIN.movable_ids : []);
  const attachViewer = createViewer(document.getElementById("attach-canvas"), {{
    azim: -142, elev: 16, zoom: 1.24, targetOffsetY: 2.5,
    getModelMatrix: (part, st) => {{
      if (!KIN) return MAT4_ID;
      const k = computeAttachKinematics(attachPct);
      if (part.id === "set_screw") {{
        const ba = KIN.bore_axis_cad;
        // CAD [bx, by, bz] -> GL [bx, bz, -by]; retract moves along -bore_axis
        return mat4Translate(-ba[0] * k.screwMm, -ba[2] * k.screwMm, ba[1] * k.screwMm);
      }}
      if (movableSet.has(part.id)) {{
        const [cx, cy, cz] = st.centerCAD;
        const p = KIN.pivot_cad;
        const px = p[0] - cx, py = p[2] - cz, pz = -(p[1] - cy);
        // Rotating rear UP in GL Y-up is negative Z rotation (-deg)!
        return mat4PivotRotZTrans(px, py, pz, -k.deg * Math.PI / 180.0, k.tx, k.ty, 0.0);
      }}
      return MAT4_ID;
    }}
  }});

  function syncAttachUI() {{
    if (attachSlider) attachSlider.value = String(Math.round(attachPct));
    const activeStep = attachPct < 36 ? "1" : (attachPct < 78 ? "2" : "3");
    attachStepCards.forEach(c => c.classList.toggle("active", c.dataset.step === activeStep));
    if (attachViewer) attachViewer.render();
  }}

  if (attachViewer && HERO.parts.length) {{
    attachViewer.setMeshes(HERO.parts.filter(p => p.scenes.includes("attach")), false).then(syncAttachUI);
  }}

  if (attachSlider) {{
    attachSlider.addEventListener("input", () => {{
      attachPlaying = false;
      if (attachPlayBtn) {{ attachPlayBtn.textContent = "Play"; attachPlayBtn.classList.remove("on"); }}
      attachPct = parseFloat(attachSlider.value);
      syncAttachUI();
    }});
  }}
  attachStepCards.forEach(card => {{
    card.addEventListener("click", () => {{
      attachPlaying = false;
      if (attachPlayBtn) {{ attachPlayBtn.textContent = "Play"; attachPlayBtn.classList.remove("on"); }}
      attachPct = parseFloat(card.dataset.pct || "45");
      syncAttachUI();
    }});
  }});
  document.querySelectorAll(".vbtn[data-attach-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!attachViewer) return;
      const v = btn.dataset.attachV;
      if (v === "rear34") {{ attachViewer.state.azim = -142; attachViewer.state.elev = 16; attachViewer.state.zoom = 1.24; attachViewer.state.targetOffsetY = 2.5; attachViewer.state.pan = [0, 0, 0]; }}
      if (v === "screw")  {{ attachViewer.state.azim = -124; attachViewer.state.elev = 12; attachViewer.state.zoom = 2.45; attachViewer.state.targetOffsetY = -1.2; attachViewer.state.pan = [0, 0, 0]; }}
      if (v === "side")   {{ attachViewer.state.azim = 180;  attachViewer.state.elev = 4;  attachViewer.state.zoom = 1.22; attachViewer.state.targetOffsetY = 2.5; attachViewer.state.pan = [0, 0, 0]; }}
      if (v === "reset")  {{
        attachViewer.state.azim = -142; attachViewer.state.elev = 16; attachViewer.state.zoom = 1.24; attachViewer.state.targetOffsetY = 2.5; attachViewer.state.pan = [0, 0, 0];
        attachPct = 45.0; syncAttachUI(); return;
      }}
      attachViewer.render();
    }});
  }});

  function tickAttach(ts) {{
    if (!attachPlaying) return;
    if (!attachLastTs) attachLastTs = ts;
    const dt = Math.min(0.05, (ts - attachLastTs) / 1000.0);
    attachLastTs = ts;
    if (attachHold > 0) {{
      attachHold -= dt;
    }} else {{
      attachPct += attachDir * dt * 26.0;
      if (attachPct >= 100.0) {{ attachPct = 100.0; attachDir = -1; attachHold = 1.1; }}
      if (attachPct <= 4.0)   {{ attachPct = 4.0;   attachDir =  1; attachHold = 0.8; }}
      syncAttachUI();
    }}
    requestAnimationFrame(tickAttach);
  }}
  if (attachPlayBtn) {{
    attachPlayBtn.classList.remove("on");
    attachPlayBtn.addEventListener("click", () => {{
      attachPlaying = !attachPlaying;
      attachPlayBtn.textContent = attachPlaying ? "Pause" : "Play";
      attachPlayBtn.classList.toggle("on", attachPlaying);
      if (attachPlaying) {{ attachLastTs = 0; requestAnimationFrame(tickAttach); }}
    }});
  }}

  // 1c. Initialize PAGE 3 Split Side-by-Side Orientation (Left) & Focus (Right) Viewers
  const OKIN = HERO.orient_kinematics || null;
  const aimSet = new Set(OKIN ? OKIN.aim_movable_ids : []);
  const orientParts = HERO.parts.filter(p => p.scenes.includes("orient"));

  // Left panel: A. Camera Orientation (Ball Joint) — always sharp focus, pans off-center -> centered + locks screw
  const aimSlider = document.getElementById("aim-slider");
  const aimPlayBtn = document.getElementById("aim-play");
  const simAimImg = document.getElementById("sim-aim-img");
  let aimPct = 15.0, aimPlaying = false, aimLastTs = 0;

  function computeAimState(pct) {{
    if (!OKIN) return {{ bjScrewMm: 0, aimRad: 0, dx: 0, dy: 0 }};
    const p = Math.max(0, Math.min(100, pct));
    if (p <= 70) {{
      const u = 1.0 - p / 70.0; // 1 -> 0
      return {{ bjScrewMm: OKIN.bj_screw_retract_mm, aimRad: u * (15.0 * Math.PI / 180.0), dx: u * 22.0, dy: u * 16.0 }};
    }}
    const u = 1.0 - (p - 70.0) / 30.0;
    return {{ bjScrewMm: OKIN.bj_screw_retract_mm * u, aimRad: 0, dx: 0, dy: 0 }};
  }}

  const aimViewer = createViewer(document.getElementById("orient-aim-canvas"), {{
    azim: 48, elev: 15, zoom: 1.06, targetOffsetY: 2.0, pan: [5.5, 0, -6.0],
    shouldHidePart: (part) => part.id === "m4_adjuster",
    getModelMatrix: (part, st) => {{
      if (!OKIN) return MAT4_ID;
      const k = computeAimState(aimPct);
      const [cx, cy, cz] = st.centerCAD;
      if (part.id === "bj_set_screw") {{
        const ba = OKIN.bj_bore_axis_cad;
        return mat4Translate(-ba[0] * k.bjScrewMm, -ba[2] * k.bjScrewMm, ba[1] * k.bjScrewMm);
      }}
      if (aimSet.has(part.id) && Math.abs(k.aimRad) > 1e-5) {{
        const b = OKIN.ball_center_cad;
        return mat4PivotAxisRot(b[0] - cx, b[2] - cz, -(b[1] - cy), 0.82, -0.57, 0.0, k.aimRad);
      }}
      return MAT4_ID;
    }}
  }});

  function syncAimUI() {{
    if (aimSlider) aimSlider.value = String(Math.round(aimPct));
    const k = computeAimState(aimPct);
    if (simAimImg) {{
      simAimImg.style.transform = `scale(1.49) translate(${{k.dx.toFixed(1)}}px, ${{k.dy.toFixed(1)}}px)`;
      simAimImg.style.filter = "none";
    }}
    if (aimViewer) aimViewer.render();
  }}
  if (aimViewer && orientParts.length) aimViewer.setMeshes(orientParts, false).then(syncAimUI);
  if (aimSlider) {{
    aimSlider.addEventListener("input", () => {{
      aimPlaying = false;
      if (aimPlayBtn) {{ aimPlayBtn.textContent = "Play"; aimPlayBtn.classList.remove("on"); }}
      aimPct = parseFloat(aimSlider.value); syncAimUI();
    }});
  }}
  document.querySelectorAll(".vbtn[data-aim-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!aimViewer) return;
      aimPlaying = false;
      if (aimPlayBtn) {{ aimPlayBtn.textContent = "Play"; aimPlayBtn.classList.remove("on"); }}
      aimViewer.state.azim = 48; aimViewer.state.elev = 15; aimViewer.state.zoom = 1.06; aimViewer.state.pan = [...aimViewer.state.defPan];
      aimPct = 15.0; syncAimUI();
    }});
  }});
  function tickAim(ts) {{
    if (!aimPlaying) return;
    if (!aimLastTs) aimLastTs = ts;
    const dt = Math.min(0.05, (ts - aimLastTs) / 1000.0);
    aimLastTs = ts;
    aimPct += dt * 34.0;
    if (aimPct >= 100.0) {{
      aimPct = 100.0;
      aimPlaying = false;
      if (aimPlayBtn) {{ aimPlayBtn.textContent = "Play"; aimPlayBtn.classList.remove("on"); }}
      syncAimUI();
      return;
    }}
    syncAimUI();
    requestAnimationFrame(tickAim);
  }}
  if (aimPlayBtn) {{
    aimPlayBtn.addEventListener("click", () => {{
      aimPlaying = !aimPlaying;
      if (aimPlaying && aimPct >= 99.0) {{ aimPct = 0.0; syncAimUI(); }}
      aimPlayBtn.textContent = aimPlaying ? "Pause" : "Play";
      aimPlayBtn.classList.toggle("on", aimPlaying);
      if (aimPlaying) {{ aimLastTs = 0; requestAnimationFrame(tickAim); }}
    }});
  }}

  // Right panel: B. Lens Focus (M4 Adjuster) — always centered, starts defocused (0%) and ends sharp (100%)
  const focusSlider = document.getElementById("focus-slider");
  const focusPlayBtn = document.getElementById("focus-play");
  const simFocusImg = document.getElementById("sim-focus-img");
  let focusPct = 15.0, focusPlaying = false, focusLastTs = 0;

  function computeFocusState(pct) {{
    const p = Math.max(0, Math.min(100, pct));
    const u = 1.0 - p / 100.0; // 1 = defocused (0%), 0 = razor sharp final state (100%)
    return {{
      wrenchRot: -u * (48.0 * Math.PI / 180.0),
      blur: u * 5.2,
    }};
  }}

  const focusViewer = createViewer(document.getElementById("orient-focus-canvas"), {{
    azim: 54, elev: 14, zoom: 1.06, targetOffsetY: 2.0, pan: [5.0, 0, -6.5],
    getModelMatrix: (part, st) => {{
      if (!OKIN || part.id !== "m4_adjuster") return MAT4_ID;
      const k = computeFocusState(focusPct);
      const [cx, cy, cz] = st.centerCAD;
      const lp = OKIN.lens_front_cad, la = OKIN.lens_axis_cad;
      return mat4PivotAxisRot(lp[0] - cx, lp[2] - cz, -(lp[1] - cy), la[0], la[2], -la[1], k.wrenchRot);
    }}
  }});

  function syncFocusUI() {{
    if (focusSlider) focusSlider.value = String(Math.round(focusPct));
    const k = computeFocusState(focusPct);
    if (simFocusImg) {{
      simFocusImg.style.transform = "scale(1.49)";
      simFocusImg.style.filter = k.blur > 0.05 ? `blur(${{k.blur.toFixed(2)}}px)` : "none";
    }}
    if (focusViewer) focusViewer.render();
  }}
  if (focusViewer && orientParts.length) focusViewer.setMeshes(orientParts, false).then(syncFocusUI);
  if (focusSlider) {{
    focusSlider.addEventListener("input", () => {{
      focusPlaying = false;
      if (focusPlayBtn) {{ focusPlayBtn.textContent = "Play"; focusPlayBtn.classList.remove("on"); }}
      focusPct = parseFloat(focusSlider.value); syncFocusUI();
    }});
  }}
  document.querySelectorAll(".vbtn[data-focus-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!focusViewer) return;
      focusPlaying = false;
      if (focusPlayBtn) {{ focusPlayBtn.textContent = "Play"; focusPlayBtn.classList.remove("on"); }}
      focusViewer.state.azim = 54; focusViewer.state.elev = 14; focusViewer.state.zoom = 1.06; focusViewer.state.pan = [...focusViewer.state.defPan];
      focusPct = 15.0; syncFocusUI();
    }});
  }});
  function tickFocus(ts) {{
    if (!focusPlaying) return;
    if (!focusLastTs) focusLastTs = ts;
    const dt = Math.min(0.05, (ts - focusLastTs) / 1000.0);
    focusLastTs = ts;
    focusPct += dt * 36.0;
    if (focusPct >= 100.0) {{
      focusPct = 100.0;
      focusPlaying = false;
      if (focusPlayBtn) {{ focusPlayBtn.textContent = "Play"; focusPlayBtn.classList.remove("on"); }}
      syncFocusUI();
      return;
    }}
    syncFocusUI();
    requestAnimationFrame(tickFocus);
  }}
  if (focusPlayBtn) {{
    focusPlayBtn.addEventListener("click", () => {{
      focusPlaying = !focusPlaying;
      if (focusPlaying && focusPct >= 99.0) {{ focusPct = 0.0; syncFocusUI(); }}
      focusPlayBtn.textContent = focusPlaying ? "Pause" : "Play";
      focusPlayBtn.classList.toggle("on", focusPlaying);
      if (focusPlaying) {{ focusLastTs = 0; requestAnimationFrame(tickFocus); }}
    }});
  }}

  // 2. Initialize BOTTOM Individual 6-STL Inspector
  const MODELS = JSON.parse(document.getElementById("stl-data").textContent || "[]");
  const stlViewer = createViewer(document.getElementById("stl-canvas"), {{ azim: 40, elev: 20, zoom: 1.0 }});
  let currentModel = null;

  async function selectModel(id) {{
    if (!stlViewer) return;
    const m = MODELS.find(x => x.id === id) || MODELS[0];
    currentModel = m;
    document.querySelectorAll(".vtab").forEach(b => b.classList.toggle("active", b.dataset.id === m.id));
    document.getElementById("vm-desc").textContent = m.desc;
    document.getElementById("vm-stats").textContent = `${{m.file}}  ·  ${{m.size}}  ·  ${{m.volume}}`;
    stlViewer.state.defAzim = m.defaultAzim;
    stlViewer.state.defElev = m.defaultElev;
    stlViewer.state.azim = m.defaultAzim;
    stlViewer.state.elev = m.defaultElev;
    stlViewer.state.zoom = 1.0;
    stlViewer.state.pan = [0, 0, 0];
    const meshes = m.heroScene
      ? HERO.parts.filter(p => p.scenes.includes(m.heroScene))
      : m.submeshes;
    await stlViewer.setMeshes(meshes, true);
  }}

  document.getElementById("viewer-tabs").addEventListener("click", e => {{
    const btn = e.target.closest(".vtab");
    if (btn) selectModel(btn.dataset.id);
  }});
  document.querySelectorAll(".vbtn[data-view]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!stlViewer) return;
      const v = btn.dataset.view;
      if (v === "iso")    {{ stlViewer.state.azim = 40; stlViewer.state.elev = 22; }}
      if (v === "front")  {{ stlViewer.state.azim = 0;  stlViewer.state.elev = 0;  }}
      if (v === "side")   {{ stlViewer.state.azim = 90; stlViewer.state.elev = 0;  }}
      if (v === "top")    {{ stlViewer.state.azim = 0;  stlViewer.state.elev = 89; }}
      if (v === "bottom") {{ stlViewer.state.azim = 0;  stlViewer.state.elev = -89; }}
      stlViewer.render();
    }});
  }});
  document.getElementById("btn-wire").addEventListener("click", e => {{
    if (!stlViewer) return;
    stlViewer.state.wire = !stlViewer.state.wire;
    e.target.classList.toggle("on", stlViewer.state.wire);
    stlViewer.render();
  }});
  document.getElementById("btn-reset").addEventListener("click", () => {{
    if (!stlViewer || !currentModel) return;
    stlViewer.state.azim = currentModel.defaultAzim;
    stlViewer.state.elev = currentModel.defaultElev;
    stlViewer.state.zoom = 1.0;
    stlViewer.state.pan = [0, 0, 0];
    stlViewer.render();
  }});

  if (MODELS.length > 0) selectModel(MODELS[0].id);
}})();
</script>
</body>
</html>
"""


def find_browser() -> Path | None:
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


def build_pdf() -> bool:
    browser = find_browser()
    if browser is None:
        print(f"WARN: No headless Edge/Chrome found; skipping {PDF_PATH.name}.")
        return False
    tmp_dir = Path(tempfile.mkdtemp(prefix="fmc_pdf_"))
    try:
        cmd = [
            str(browser),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--user-data-dir={tmp_dir}",
            f"--print-to-pdf={PDF_PATH}",
            HTML_PATH.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not PDF_PATH.exists():
            print("ERROR rendering PDF:", res.stderr or res.stdout)
            return False
        print(f"Wrote {PDF_PATH.name} ({PDF_PATH.stat().st_size:,} bytes)")
        return True
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def build_zip() -> None:
    exclude_dirs = {"viewer", "__pycache__"}
    exclude_files = {Path(__file__).name}
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in sorted(dirs) if d not in exclude_dirs]
            for fn in sorted(files):
                if fn in exclude_files or fn.endswith(".pyc"):
                    continue
                full = Path(root_dir) / fn
                arc = Path(SLUG) / full.relative_to(ROOT)
                zf.write(full, str(arc))
    print(f"Wrote {ZIP_PATH.name} ({ZIP_PATH.stat().st_size:,} bytes)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF generation")
    ap.add_argument("--no-zip", action="store_true", help="Skip ZIP packaging")
    args = ap.parse_args()

    md_text = README_PATH.read_text(encoding="utf-8")
    data = parse_readme(md_text)
    models = build_viewer_models()
    hero_json = HERO_SCENE_PATH.read_text(encoding="utf-8") if HERO_SCENE_PATH.exists() else '{"parts":[]}'
    html_out = render_html(data, models, hero_json)
    HTML_PATH.write_text(html_out, encoding="utf-8")
    print(f"Wrote {HTML_PATH.name} ({HTML_PATH.stat().st_size:,} bytes, 2 hero 3D scenes + attach/detach 3D viewer + {len(models)} inspector STLs)")

    if not args.no_pdf:
        if not build_pdf():
            return 1
    if not args.no_zip:
        build_zip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
