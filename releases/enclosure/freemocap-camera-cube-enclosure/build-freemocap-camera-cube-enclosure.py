#!/usr/bin/env python3
"""Build freemocap-camera-cube-enclosure.html (100% standalone offline HTML powered by bundled
Three.js r170 + OrbitControls + RoomEnvironment PBR studio lighting, independent 2/3/4/5-cam
overlap zones & camera frustums, live AR0234 camera POV mode, R061 clamp animation, and 9-part
STL inspector), freemocap-camera-cube-enclosure.pdf (balanced 3-page Letter print pack), and
../freemocap-camera-cube-enclosure-share.zip from freemocap-camera-cube-enclosure.md.

Single source of truth: edit freemocap-camera-cube-enclosure.md and run:
    python build-freemocap-camera-cube-enclosure.py
Optional flags:
    --no-pdf   Skip headless browser PDF rendering
    --no-zip   Skip rebuilding the parent share ZIP archive
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[2]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from guides.markdown_parser import (
    extract_bom_note,
    inline_md,
    parse_bullets,
    parse_figures,
    parse_sections_and_meta,
    parse_table,
)
from guides.mesh_packer import (
    embed_image as _embed_image_from,
    load_three_bundle,
    pack_submesh,
    read_binary_stl,
)
from guides.packaging import build_pdf as _build_pdf, build_zip as _build_zip

SLUG = "freemocap-camera-cube-enclosure"
README_PATH = ROOT / f"{SLUG}.md"
HTML_PATH = ROOT / f"{SLUG}.html"
PDF_PATH = ROOT / f"{SLUG}.pdf"
ZIP_PATH = ROOT.parent / f"{SLUG}.zip"
SCENE_PATH = ROOT / "viewer" / "cube-scene.json"
LOCAL_THREE_BUNDLE_PATH = ROOT / "viewer" / "three.bundle.min.js"


def parse_readme(md_text: str) -> dict:
    title, meta, lead, sections = parse_sections_and_meta(
        md_text, default_title="FreeMoCap Camera Cube Enclosure"
    )
    figs = parse_figures(sections.get("Technical Figures", []))
    bom_lines = sections.get("Included STL Files", [])
    bom_note = extract_bom_note(bom_lines)

    return {
        "title": title,
        "eyebrow": meta.get("Eyebrow", "FreeMoCap Hardware Documentation"),
        "doc_type": meta.get("Doc Type", "Product Guide"),
        "units": meta.get("Units", ""),
        "page2_title": meta.get("Page 2 Title", "Components, Mounting & Print Pack"),
        "page3_title": meta.get("Page 3 Title", "Camera Mounting, Optics & Printing"),
        "lead": lead,
        "mech_specs": parse_table(sections.get("Frame & Mechanical Specifications", [])),
        "opt_specs": parse_table(sections.get("Cameras, Optics & Hardware", [])),
        "coverage_rows": parse_table(sections.get("Coverage Comparison (AR0234, 5% Edge Margin)", [])),
        "figs": figs,
        "joint_summary": parse_table(sections.get("Frame Joint Summary", [])),
        "saddle_steps": parse_table(sections.get("Saddle Mounting Steps", [])),
        "optics_notes": parse_table(sections.get("Optics & Lens Tuning", [])),
        "bom": parse_table(bom_lines),
        "bom_note": bom_note,
        "assembly_bullets": parse_bullets(sections.get("Frame Assembly & Cable Routing", [])),
        "printing_bullets": parse_bullets(sections.get("3D Printing & Verification Notes", [])),
    }


def build_viewer_models() -> list[dict]:
    PETG_COL = [0.176, 0.620, 0.349]   # Green PETG (#2D9E59)
    TPU_COL = [0.957, 0.753, 0.196]    # Yellow 95A TPU (#F4C032)
    specs = [
        {
            "id": "r074-inner",
            "bom": "2",
            "qty": "8×",
            "label": "R074 Inner 3-Way Corner (PETG + 95A TPU)",
            "file": "stls/r074-inner-corner-petg.stl",
            "tpu_file": "stls/r074-inner-corner-tpu.stl",
            "desc": "C3v symmetric inner 3-way corner with 1.50 mm 95A TPU rail damping, full-sided TPU T-slot keys & T-nut cradles, and 40° snap beads (8×).",
            "color": PETG_COL,
            "tpu_color": TPU_COL,
            "defaultAzim": 42,
            "defaultElev": 32,
        },
        {
            "id": "r074-outer",
            "bom": "2b",
            "qty": "8×",
            "label": "R074 Outer 3-Way Corner (PETG + 95A TPU)",
            "file": "stls/r074-outer-corner-petg.stl",
            "tpu_file": "stls/r074-outer-corner-tpu.stl",
            "desc": "C3v symmetric wide-base outer corner (661 mm² pure PETG base), 4-lug 80/20 end plugs, 40° TPU snap grooves, and 6 TPU T-nut cradles (8×).",
            "color": PETG_COL,
            "tpu_color": TPU_COL,
            "defaultAzim": 42,
            "defaultElev": 32,
        },
        {
            "id": "r075-midrail",
            "bom": "3",
            "qty": "4×",
            "label": "R075 Sliding Mid-Rail Corner (PETG + 95A TPU)",
            "file": "stls/r075-midrail-corner-petg.stl",
            "tpu_file": "stls/r075-midrail-corner-tpu.stl",
            "desc": "One-piece PETG + 95A TPU sliding mid-rail corner with 45° post cutout, full-thickness solid TPU wing & post keys, and 6 TPU T-nut cradles (4×).",
            "color": PETG_COL,
            "tpu_color": TPU_COL,
            "defaultAzim": 44,
            "defaultElev": 28,
        },
        {
            "id": "r075-crossbar",
            "bom": "4",
            "qty": "2×",
            "label": "R075 Crossbar Double-T Wrap (PETG + 95A TPU)",
            "file": "stls/r075-crossbar-wrap-petg.stl",
            "tpu_file": "stls/r075-crossbar-wrap-tpu.stl",
            "desc": "One-piece PETG + 95A TPU double-T crossbar wrap (20.20 mm TPU-lined throat, 5 full-thickness TPU keys, 6 inside TPU T-nut cradles) (2×).",
            "color": PETG_COL,
            "tpu_color": TPU_COL,
            "defaultAzim": -44,
            "defaultElev": 26,
        },
        {
            "id": "r061-std",
            "bom": "5",
            "qty": "5×",
            "label": "R061 Saddle Arm (Standard · 51 mm)",
            "file": "stls/r061-rail-saddle-standard-arm.stl",
            "desc": "51 mm drop, 100 mm reach saddle arm used on all 5 cameras (4× midrails + 1× upright top crossbar).",
            "color": [0.84, 0.46, 0.11],
            "defaultAzim": -132,
            "defaultElev": 22,
        },
        {
            "id": "r061-jaw",
            "bom": "6",
            "qty": "5×",
            "label": "R061 Hinged Saddle Jaw",
            "file": "stls/r061-rail-saddle-jaw.stl",
            "desc": "Hinged bottom clamping jaw with captive M2.5 hex nut pockets (5×).",
            "color": [0.14, 0.50, 0.62],
            "defaultAzim": 38,
            "defaultElev": 24,
        },
        {
            "id": "r053-shoe",
            "bom": "7",
            "qty": "3×",
            "label": "R053 Snap-On Cold Shoe",
            "file": "stls/r053-snap-shoe.stl",
            "desc": "Snap-on cold-shoe receiver for LED packs; snaps onto open-loop clip 7b (3×).",
            "color": [0.84, 0.46, 0.11],
            "defaultAzim": 42,
            "defaultElev": 24,
        },
        {
            "id": "r053-open-clip",
            "bom": "7b",
            "qty": "3×",
            "label": "R053 Open-Loop Rail Clip (for Cold Shoe)",
            "file": "stls/r053-open-rail-clip.stl",
            "desc": "Original wide-open hook 2020 rail clip that accepts the R053 snap-on cold shoe (3×).",
            "color": [0.14, 0.50, 0.62],
            "defaultAzim": 40,
            "defaultElev": 24,
        },
        {
            "id": "r054-clip",
            "bom": "8",
            "qty": "8×",
            "label": "R054 Tight Cable Clip (4.84 mm Throat)",
            "file": "stls/r054-cable-clip.stl",
            "desc": "Modified tight-throat 2020 slot clip for retaining 6 mm USB camera cables along frame rails (8×).",
            "color": [0.24, 0.29, 0.36],
            "defaultAzim": 40,
            "defaultElev": 24,
        },
    ]

    models: list[dict] = []
    for sp in specs:
        p = ROOT / sp["file"]
        if not p.exists():
            print(f"WARN: Missing STL for inspector: {p}")
            continue
        tris, metrics = read_binary_stl(p)
        submeshes = [pack_submesh(tris, sp["color"], smooth=False)]
        total_vol = metrics["volume_cm3"]
        file_label = sp["file"]
        if sp.get("tpu_file"):
            tp = ROOT / sp["tpu_file"]
            if tp.exists():
                t_tris, t_metrics = read_binary_stl(tp)
                submeshes.append(pack_submesh(t_tris, sp.get("tpu_color", TPU_COL), smooth=False))
                total_vol = round(total_vol + t_metrics["volume_cm3"], 1)
                file_label = f"{sp['file']} + {Path(sp['tpu_file']).name}"
        models.append(
            {
                "id": sp["id"],
                "bom": sp["bom"],
                "qty": sp["qty"],
                "label": sp["label"],
                "file": file_label,
                "desc": sp["desc"],
                "size": f"{metrics['dx']} × {metrics['dy']} × {metrics['dz']} mm",
                "volume": f"{total_vol} cm³",
                "defaultAzim": sp["defaultAzim"],
                "defaultElev": sp["defaultElev"],
                "submeshes": submeshes,
            }
        )
    return models


BADGE_CLASS = {
    "1": "b1", "2": "b2", "2b": "b7", "3": "b4", "4": "b2", "5": "b6",
    "6": "b2", "7": "b7", "7b": "b2", "8": "b7", "9": "b9",
}


def embed_image(rel_path: str) -> str:
    """Inline a local image file as a base64 data URI so the HTML is 100% standalone."""
    return _embed_image_from(ROOT, rel_path)


def render_html(data: dict, models: list[dict], scene_json: str, three_js: str) -> str:
    def spec_rows(rows: list[list[str]]) -> str:
        return "\n".join(
            f'          <tr><td class="k">{inline_md(r[0])}</td><td class="v">{inline_md(r[1])}</td></tr>'
            for r in rows if len(r) >= 2
        )

    bom_rows_html: list[str] = []
    for r in data["bom"]:
        if len(r) < 6:
            continue
        num, comp, qty, fref, sz, vol = r[:6]
        bcls = BADGE_CLASS.get(num, "b1")
        bom_rows_html.append(
            f"""          <tr class="bom-row" data-bom="{html.escape(num)}" title="Click to highlight #{html.escape(num)} in 3D Exploded Assembly">
            <td><span class="num-badge {bcls}">{html.escape(num)}</span></td>
            <td><strong>{inline_md(comp)}</strong><br><span class="mono">{html.escape(fref.replace('`', ''))}</span></td>
            <td class="mono" style="text-align:center;">{html.escape(qty)}</td>
            <td class="mono">{html.escape(sz)}</td>
            <td class="mono">{html.escape(vol)}</td>
          </tr>"""
        )

    joint_cols_html = "\n".join(
        f"""        <div>
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-file">{html.escape(r[2].replace('`', ''))}</div>
          <div class="col-sub">{inline_md(r[3])}</div>
        </div>"""
        for r in data["joint_summary"] if len(r) >= 4
    )

    step_targets = {"1": 22, "2": 60, "3": 100}
    step_cards_screen_html = "\n".join(
        f"""        <button type="button" class="step-card{" active" if r[0] == "1" else ""}" data-step="{html.escape(r[0])}" data-pct="{step_targets.get(r[0], 50)}">
          <div class="sc-title">{inline_md(r[1])}</div>
          <div class="sc-desc">{inline_md(r[2])}</div>
        </button>"""
        for r in data["saddle_steps"] if len(r) >= 3
    )
    step_cols_print_html = "\n".join(
        f"""        <div class="step-print-col">
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-sub">{inline_md(r[2])}</div>
        </div>"""
        for r in data["saddle_steps"] if len(r) >= 3
    )

    optics_cols_html = "\n".join(
        f"""        <div class="step-print-col">
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-sub">{inline_md(r[2])}</div>
        </div>"""
        for r in data["optics_notes"] if len(r) >= 3
    )

    asm_html = "\n".join(f"        <li>{inline_md(item)}</li>" for item in data["assembly_bullets"])
    print_html = "\n".join(f"        <li>{inline_md(item)}</li>" for item in data["printing_bullets"])

    f1 = data["figs"].get("Fig.1", {})
    f2 = data["figs"].get("Fig.2", {})
    f3 = data["figs"].get("Fig.3", {})
    f4 = data["figs"].get("Fig.4", {})

    models_json = json.dumps(models, separators=(",", ":"))
    stl_options_html = "\n".join(
        f'          <option value="{html.escape(m["id"])}">#{html.escape(m["bom"])} · {html.escape(m["label"])} ({html.escape(m["qty"])}) — {html.escape(m["file"])}</option>'
        for m in models
    )

    full_title = data["title"]
    footer_brand = full_title.upper()
    units_val = data.get("units", "").strip()
    meta_units_p1 = f'<br>UNITS: {html.escape(units_val.upper())}<span class="print-only"> · PAGE 1 / 3</span>' if units_val else '<span class="print-only"><br>PAGE 1 / 3</span>'
    meta_units_p2 = f'<br>UNITS: {html.escape(units_val.upper())} · PAGE 2 / 3' if units_val else '<br>PAGE 2 / 3'
    meta_units_p3 = f'<br>UNITS: {html.escape(units_val.upper())} · PAGE 3 / 3' if units_val else '<br>PAGE 3 / 3'
    footer_p1_right = f'ALL DIMENSIONS IN {html.escape(units_val.upper())} · PAGE 1 / 3' if units_val else 'PAGE 1 / 3'
    footer_p2_right = f'ALL DIMENSIONS IN {html.escape(units_val.upper())} · PAGE 2 / 3' if units_val else 'PAGE 2 / 3'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)} — {html.escape(data['doc_type'])}</title>
<style>
  @page {{
    size: letter portrait;
    margin: 9.5mm 11.5mm 9.5mm 11.5mm;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #e3e9f0;
    color: #161c24;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 14px;
    line-height: 1.48;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Full-width responsive desktop workspace on screen */
  .sheet {{
    width: min(96vw, 1560px);
    max-width: 1560px;
    margin: 16px auto 36px auto;
    padding: 22px 30px 34px 30px;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    box-shadow: 0 3px 20px rgba(15, 23, 42, 0.08);
    border-radius: 6px;
  }}
  .print-only {{ display: none !important; }}
  .print-inline {{ display: none !important; }}
  .print-page {{ display: contents; }}
  .bom-note {{ font-size: 11.5px; color: #5f6a78; margin: 8px 0 0 0; line-height: 1.45; }}

  .viewer-topbar-note {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    background: #f6f8fa;
    border: 1px solid #e2e7ee;
    border-radius: 4px;
    padding: 7px 14px;
    margin-bottom: 14px;
    font-size: 12px;
    color: #3c4654;
  }}
  .viewer-topbar-note a {{ font-weight: 700; color: #c4701a; border-bottom-color: #e6c39c; }}

  .masthead {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2px solid #161c24;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }}
  .eyebrow {{
    display: none;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #c4701a;
    margin-bottom: 3px;
  }}
  h1 {{ font-size: 24px; font-weight: 700; letter-spacing: -0.025em; margin: 0; color: #111827; }}
  .doc-meta {{
    text-align: right;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px;
    color: #64748b;
    line-height: 1.45;
  }}
  .lead {{ margin: 0 0 14px 0; color: #475569; font-size: 13.5px; line-height: 1.5; max-width: 74ch; }}
  h2 {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #334155;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 5px;
    margin: 24px 0 12px 0;
  }}

  .page-break {{
    margin-top: 34px;
    padding-top: 22px;
    border-top: 2px solid #dce2ea;
  }}

  .grid-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 26px; align-items: start; }}
  .grid-exploded {{ display: grid; grid-template-columns: 1.18fr 0.82fr; gap: 20px; align-items: start; margin-bottom: 14px; }}
  .grid-mount-cam {{ display: grid; grid-template-columns: 1.18fr 0.82fr; gap: 16px; align-items: stretch; }}
  .cam-ref-card {{ border: 1px solid #cbd5e1; border-radius: 6px; background: #f8f9fa; overflow: hidden; display: flex; flex-direction: column; }}
  .cam-ref-card img {{ width: 100%; height: 100%; object-fit: contain; background: #f8f9fa; display: block; }}
  .figure-box {{ border: 1px solid #dce2ea; border-radius: 6px; background: #ffffff; padding: 10px 12px; }}

  /* UNIFIED CAD WORKBENCH SHELL (locked desktop height = ZERO bounce on toggle/resize, crisp tonal borders) */
  .workbench {{
    border: 1.5px solid #94a3b8;
    border-radius: 9px;
    background: #ffffff;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06), 0 10px 24px rgba(15, 23, 42, 0.05);
    overflow: hidden;
  }}
  .wb-main {{
    display: flex;
    align-items: stretch;
    height: 672px;
    overflow: hidden;
  }}
  .wb-stage {{
    flex: 1 1 0;
    min-width: 340px;
    min-height: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
    background: radial-gradient(circle at 50% 45%, #fcfdff 0%, #e7edf5 100%);
    overflow: hidden;
  }}
  .wb-topbar {{
    height: 44px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 14px;
    background: #eef2f7;
    border-bottom: 1px solid #cbd5e1;
    gap: 10px;
    flex-shrink: 0;
  }}
  .wb-title {{
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
    letter-spacing: -0.01em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .wb-title .t-dim {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 12px;
    color: #475569;
    font-weight: 600;
  }}
  .cam-drawer-btn {{
    appearance: none;
    border: 1px solid #0d625b;
    background: #0f766e;
    color: #ffffff;
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 6px 13px;
    border-radius: 6px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    flex-shrink: 0;
    box-shadow: 0 1px 2px rgba(15, 118, 110, 0.25);
    transition: background 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease;
  }}
  .cam-drawer-btn:hover {{ background: #0d625b; border-color: #0b524c; box-shadow: 0 2px 5px rgba(15, 118, 110, 0.28); }}
  .cam-drawer-btn.open {{ background: #0f172a; border-color: #0f172a; color: #ffffff; box-shadow: none; }}
  .cam-drawer-btn.open:hover {{ background: #1e293b; border-color: #1e293b; }}

  .canvas-wrap {{
    position: relative;
    flex: 1 1 0;
    min-height: 0;
    width: 100%;
    height: auto;
  }}
  #hero-canvas {{
    display: block;
    width: 100%;
    height: 100%;
    cursor: grab;
    touch-action: none;
  }}
  #hero-canvas:active {{ cursor: grabbing; }}

  /* Draggable Splitter between 3D Stage and Camera Views Drawer */
  .wb-splitter {{
    display: none;
    width: 9px;
    flex: 0 0 9px;
    background: #dde5ef;
    border-left: 1px solid #bcc7d6;
    border-right: 1px solid #bcc7d6;
    cursor: col-resize;
    position: relative;
    touch-action: none;
    user-select: none;
    transition: background 0.14s ease;
  }}
  .wb-splitter::after {{
    content: "";
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 3px;
    height: 32px;
    border-radius: 99px;
    background: #64748b;
    transition: background 0.14s ease, height 0.14s ease;
  }}
  .wb-splitter:hover, .wb-splitter.dragging {{ background: #cbd5e1; }}
  .wb-splitter:hover::after, .wb-splitter.dragging::after {{ background: #0f766e; height: 46px; }}

  /* Collapsible Resizable Camera Views Drawer (closed by default, sized so all 5 views fill full height cleanly) */
  .wb-camdrawer {{
    display: none;
    width: min(468px, 34vw);
    flex: 0 0 min(468px, 34vw);
    min-width: 280px;
    max-width: 660px;
    height: 100%;
    min-height: 0;
    background: #eef2f7;
    flex-direction: column;
    overflow: hidden;
  }}
  .workbench.cams-open .wb-splitter {{ display: block; }}
  .workbench.cams-open .wb-camdrawer {{ display: flex; }}
  .wb-close-btn {{
    appearance: none;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: #475569;
    width: 26px;
    height: 26px;
    border-radius: 5px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    line-height: 1;
    transition: background 0.12s ease, color 0.12s ease, border-color 0.12s ease;
  }}
  .wb-close-btn:hover {{ background: #e2e8f0; color: #0f172a; border-color: #94a3b8; }}
  .camgrid-body {{
    flex: 1 1 0;
    min-height: 0;
    padding: 9px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    overflow-y: auto;
  }}
  .camgrid-2x2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .cam-feed-card {{
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 10;
    border: 2.5px solid var(--cam-col, #64748b);
    border-radius: 7px;
    overflow: hidden;
    background: #e8edf4;
    cursor: pointer;
    padding: 0;
    display: block;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
    transition: box-shadow 0.14s ease, transform 0.12s ease;
  }}
  .cam-feed-card:hover {{ box-shadow: 0 0 0 2px color-mix(in srgb, var(--cam-col, #0f766e) 30%, transparent), 0 2px 6px rgba(15, 23, 42, 0.12); }}
  .cam-feed-card.active {{ box-shadow: 0 0 0 3px color-mix(in srgb, var(--cam-col, #0f766e) 42%, transparent); }}
  .cam-feed-card canvas {{ display: block; width: 100%; height: 100%; }}
  .cam-feed-margin {{
    position: absolute;
    inset: 5%;
    border: 1px dashed color-mix(in srgb, var(--cam-col, #0f172a) 40%, transparent);
    pointer-events: none;
  }}
  .cam-feed-tag {{
    position: absolute;
    top: 0;
    left: 0;
    background: var(--cam-col, #0f172a);
    color: #ffffff;
    font-size: 11px;
    font-weight: 700;
    padding: 2.5px 8px 3px 8px;
    border-bottom-right-radius: 6px;
    letter-spacing: 0.01em;
    pointer-events: none;
  }}
  .cam-feed-sub {{
    position: absolute;
    bottom: 5px;
    right: 6px;
    background: rgba(255, 255, 255, 0.92);
    color: var(--cam-col, #1e293b);
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 10px;
    font-weight: 700;
    padding: 1.5px 6px;
    border-radius: 4px;
    border: 1px solid color-mix(in srgb, var(--cam-col, #94a3b8) 50%, transparent);
    pointer-events: none;
  }}
  .camgrid-foot {{
    flex-shrink: 0;
    padding: 8px 12px;
    background: #e5ebf3;
    border-top: 1px solid #cbd5e1;
    font-size: 11px;
    color: #475569;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  /* Slim Bottom View-Preset Bar inside 3D Viewport (maximizes 3D canvas height) */
  .hero-dock {{
    height: 42px;
    flex-shrink: 0;
    background: #eef2f7;
    border-top: 1px solid #cbd5e1;
    padding: 0 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .dock-hint {{
    font-size: 11.5px;
    color: #475569;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  /* Recessed segmented control track with crisp border */
  .seg-track {{
    display: inline-flex;
    align-items: center;
    background: #e2e8f0;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 2px;
    gap: 2px;
  }}
  .seg-track.seg-full {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    width: 100%;
  }}
  .seg-btn {{
    appearance: none;
    border: none;
    background: transparent;
    color: #334155;
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 600;
    padding: 4.5px 9px;
    border-radius: 4px;
    cursor: pointer;
    text-align: center;
    transition: background 0.12s ease, color 0.12s ease, box-shadow 0.12s ease;
  }}
  .seg-track.seg-full .seg-btn {{ padding: 5px 2px; }}
  .seg-btn:hover {{ background: rgba(255, 255, 255, 0.55); color: #0f172a; }}
  .seg-btn.on {{
    background: #ffffff;
    color: #0f172a;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.14);
  }}
  .seg-btn.on-teal {{
    background: #0f766e;
    color: #ffffff;
    box-shadow: 0 1px 2px rgba(15, 118, 110, 0.28);
  }}

  /* Tactile scene & frustum toggle buttons inside sidebar */
  .tbtn-row-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
  .tbtn-row-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }}
  .tbtn {{
    appearance: none;
    border: 1px solid #bcc7d6;
    background: #ffffff;
    color: #1e293b;
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    padding: 5.5px 8px;
    border-radius: 6px;
    cursor: pointer;
    text-align: center;
    transition: all 0.12s ease;
  }}
  .tbtn:hover {{ background: #f8fafc; border-color: #64748b; color: #0f172a; }}
  .tbtn.on {{ background: #0f172a; border-color: #0f172a; color: #ffffff; }}

  .frustum-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
  }}
  .dock-cam-pill {{
    appearance: none;
    border: 1.5px solid var(--cam-col, #64748b);
    background: color-mix(in srgb, var(--cam-col, #64748b) 8%, #ffffff);
    color: var(--cam-col, #1e293b);
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 700;
    padding: 4.5px 6px;
    border-radius: 6px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s ease;
  }}
  .dock-cam-pill.span-2 {{ grid-column: 1 / -1; }}
  .dock-cam-pill:hover {{ background: color-mix(in srgb, var(--cam-col, #64748b) 17%, #ffffff); }}
  .dock-cam-pill.on {{ background: var(--cam-col, #0f172a); color: #ffffff; border-color: var(--cam-col, #0f172a); }}

  /* Auto / Manual toggle pill for Camera Tilt */
  .auto-pill {{
    appearance: none;
    border: 1px solid #bcc7d6;
    background: #ffffff;
    color: #475569;
    font-family: inherit;
    font-size: 10.5px;
    font-weight: 700;
    padding: 1.5px 7px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.12s ease;
  }}
  .auto-pill:hover {{ border-color: #64748b; color: #0f172a; }}
  .auto-pill.on {{ background: #0f766e; border-color: #0f766e; color: #ffffff; }}

  /* Subtle AR0234 16:10 Viewfinder HUD when viewing through a camera POV (color-coded to active camera) */
  .pov-overlay {{
    position: absolute;
    inset: 14px;
    pointer-events: none;
    display: none;
    align-items: center;
    justify-content: center;
  }}
  .pov-overlay.active {{ display: flex; }}
  .pov-frame {{
    width: min(88%, calc(88% * 1.6));
    aspect-ratio: 16 / 10;
    max-height: 86%;
    border: 2.5px solid var(--pov-col, #0f766e);
    box-shadow: 0 0 0 1px rgba(255,255,255,0.65), inset 0 0 0 1px rgba(255,255,255,0.45);
    position: relative;
  }}
  .pov-margin {{
    position: absolute;
    inset: 5%;
    border: 1px dashed color-mix(in srgb, var(--pov-col, #0f766e) 70%, transparent);
  }}
  .pov-badge {{
    position: absolute;
    top: 8px;
    left: 10px;
    background: var(--pov-col, #0f172a);
    color: #ffffff;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 4px;
  }}
  .pov-exit-btn {{
    position: absolute;
    top: 8px;
    right: 10px;
    pointer-events: auto;
    appearance: none;
    border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(15, 23, 42, 0.88);
    color: #ffffff;
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.12s ease;
  }}
  .pov-exit-btn:hover {{ background: #0f766e; border-color: #0f766e; }}

  .hero-toolbar {{
    position: absolute;
    bottom: 12px;
    left: 12px;
    right: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    pointer-events: none;
    flex-wrap: wrap;
  }}
  .hero-toolbar > * {{ pointer-events: auto; }}
  .mini-btns {{ display: inline-flex; gap: 4px; flex-wrap: wrap; align-items: center; }}

  /* Consolidated Right Inspector Sidebar (crisp surface separation + borders, locked height) */
  .wb-inspector {{
    width: 288px;
    flex: 0 0 288px;
    height: 100%;
    min-height: 0;
    overflow-y: auto;
    background: #eef2f7;
    border-left: 1px solid #bcc7d6;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .insp-group {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .insp-divider {{
    height: 1px;
    background: #cbd5e1;
    margin: 0 -14px;
    flex-shrink: 0;
  }}
  .insp-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }}
  .insp-head-left {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .insp-label {{
    font-size: 11.5px;
    font-weight: 700;
    color: #334155;
    letter-spacing: 0.01em;
  }}
  .insp-val {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 11.5px;
    font-weight: 700;
    color: #0f172a;
  }}

  /* Compact lock/unlock icon button */
  .lock-icon-btn {{
    appearance: none;
    border: 1px solid #bcc7d6;
    background: #ffffff;
    color: #475569;
    width: 22px;
    height: 22px;
    border-radius: 5px;
    padding: 0;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s ease;
  }}
  .lock-icon-btn:hover {{ background: #e2e8f0; color: #0f172a; border-color: #94a3b8; }}
  .lock-icon-btn.locked {{ background: #ffffff; color: #0f172a; border-color: #94a3b8; }}
  .lock-icon-btn:not(.locked) {{ background: #fff7ed; color: #c2410c; border-color: #fb923c; }}

  /* Compact inline W/H split rows when unlocked */
  .wh-split {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .wh-split.hidden, .wh-single.hidden {{ display: none; }}
  .wh-row {{
    display: grid;
    grid-template-columns: 16px 1fr 48px;
    align-items: center;
    gap: 8px;
  }}
  .wh-axis {{
    font-size: 11px;
    font-weight: 700;
    color: #475569;
  }}
  .wh-val {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 11px;
    font-weight: 600;
    color: #0f172a;
    text-align: right;
  }}

  /* Sleek Custom CAD Range Slider (filled progress track + crisp thumb) */
  input[type="range"].cad-range {{
    -webkit-appearance: none;
    appearance: none;
    width: 100%;
    height: 4px;
    border-radius: 999px;
    background: linear-gradient(to right, #0f172a var(--pct, 0%), #cbd5e1 var(--pct, 0%));
    outline: none;
    cursor: pointer;
    margin: 4px 0;
  }}
  input[type="range"].cad-range::-webkit-slider-thumb {{
    -webkit-appearance: none;
    appearance: none;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #ffffff;
    border: 2px solid #0f172a;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.25);
    transition: transform 0.1s ease, border-color 0.12s ease;
  }}
  input[type="range"].cad-range:hover::-webkit-slider-thumb {{ transform: scale(1.12); border-color: #0f766e; }}
  input[type="range"].cad-range:focus-visible::-webkit-slider-thumb {{ box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.28); }}
  input[type="range"].cad-range::-moz-range-thumb {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #ffffff;
    border: 2px solid #0f172a;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.25);
  }}

  .mini-link-group {{ display: inline-flex; gap: 6px; }}
  .mini-link {{
    appearance: none;
    background: none;
    border: none;
    padding: 1px 3px;
    font-family: inherit;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    cursor: pointer;
  }}
  .mini-link:hover {{ color: #0f172a; text-decoration: underline; }}

  /* Crisp Elevated Coverage Summary Well */
  .cov-summary {{
    margin-top: auto;
    padding: 9px 11px;
    background: #ffffff;
    border: 1px solid #bcc7d6;
    border-radius: 7px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .cov-hero-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .cov-hero-val {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 18px;
    font-weight: 700;
    color: #0f766e;
    line-height: 1.1;
  }}
  .cov-hero-sub {{
    font-size: 11px;
    color: #475569;
    font-weight: 600;
  }}
  .cov-bar {{
    height: 4px;
    background: #e2e8f0;
    border-radius: 99px;
    overflow: hidden;
  }}
  .cov-bar > span {{
    display: block;
    height: 100%;
    background: #0f766e;
    border-radius: 99px;
    transition: width 0.16s ease;
  }}
  .cov-meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding-top: 4px;
    border-top: 1px solid #e2e8f0;
  }}
  .cov-stat-k {{ font-size: 10.5px; color: #64748b; font-weight: 600; }}
  .cov-stat-v {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 12px;
    font-weight: 700;
    color: #0f172a;
    margin-top: 1px;
  }}

  /* Scale-Linked Fig. 2 Multiview Envelope (Screen) */
  .mv-live-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }}
  .mv-panel {{
    border: 1px solid #d5dce6;
    border-radius: 8px;
    background: #f8f9fa;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .mv-panel-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 7px 11px;
    background: #ffffff;
    border-bottom: 1px solid #e6ebf2;
    font-size: 12.5px;
    font-weight: 600;
    color: #0f172a;
  }}
  .mv-panel-head span.mv-sub {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 10.5px;
    font-weight: 600;
    color: #64748b;
  }}
  .mv-panel canvas {{
    display: block;
    width: 100%;
    aspect-ratio: 560 / 450;
  }}

  .legend-strip {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 6px 16px;
    border-top: 1px solid #cbd5e1;
    background: #f8fafc;
    padding: 8px 14px;
    font-size: 11.5px;
    color: #334155;
  }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}

  figure {{ margin: 0; padding: 0; }}
  figure img {{ display: block; width: 100%; height: auto; background: #ffffff; }}
  .fig3-img {{ max-height: 640px; object-fit: contain; }}
  figcaption {{ font-size: 12px; color: #4f5b69; margin-top: 6px; line-height: 1.4; }}

  .panel-headers-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; margin-top: 8px; text-align: center; }}
  .panel-headers-3 .col-title {{ font-size: 13px; font-weight: 700; color: #161c24; }}
  .panel-headers-3 .col-file {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; color: #4a5564; }}
  .panel-headers-3 .col-sub {{ font-size: 12px; color: #5f6a78; }}

  .clamp-stage, .explode-stage {{
    position: relative;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    background: radial-gradient(circle at 50% 44%, #f8fafc 0%, #e4eaf2 100%);
    overflow: hidden;
  }}
  #clamp-canvas {{
    display: block;
    width: 100%;
    height: clamp(380px, 46vh, 480px);
    cursor: grab;
    touch-action: none;
  }}
  #clamp-canvas:active, #explode-canvas:active, #cam-closeup-canvas:active {{ cursor: grabbing; }}
  #explode-canvas {{
    display: block;
    width: 100%;
    height: clamp(420px, 52vh, 540px);
    cursor: grab;
    touch-action: none;
  }}
  .cam3d-stage {{
    position: relative;
    display: flex;
    flex-direction: column;
    height: 100%;
    min-height: 0;
    background: radial-gradient(circle at 50% 44%, #f8fafc 0%, #e4eaf2 100%);
  }}
  .cam3d-canvas-wrap {{
    position: relative;
    flex: 1 1 0;
    min-height: 310px;
  }}
  #cam-closeup-canvas {{
    display: block;
    width: 100%;
    height: 100%;
    min-height: 310px;
    cursor: grab;
    touch-action: none;
  }}
  .cam3d-toolbar {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 5px;
    padding: 8px 10px;
    background: #eef2f7;
    border-top: 1px solid #cbd5e1;
  }}
  .cam3d-part-info {{
    padding: 6px 12px;
    background: #ffffff;
    border-top: 1px solid #e2e8f0;
    font-size: 12px;
    color: #334155;
    min-height: 30px;
  }}
  .cam3d-note {{
    padding: 7px 12px;
    background: #fffbeb;
    border-top: 1px solid #fde68a;
    font-size: 11.5px;
    color: #78350f;
    line-height: 1.38;
  }}
  tr.bom-row {{ cursor: pointer; transition: background 0.12s ease; }}
  tr.bom-row:hover td {{ background: #f1f5f9; }}
  tr.bom-row.selected td {{ background: #fff7ed; }}
  tr.bom-row.selected td:first-child {{ box-shadow: inset 3px 0 0 #c4701a; }}
  .attach-controls {{
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid #cfd6df;
    border-radius: 4px;
    padding: 5px 11px;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #161c24;
  }}
  .attach-controls input[type="range"] {{ width: 210px; accent-color: #c4701a; cursor: pointer; margin: 0; }}
  .step-cards-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; margin-top: 10px; }}
  .step-card {{
    appearance: none;
    text-align: left;
    border: 1px solid #d8dee6;
    border-radius: 4px;
    background: #fafbfc;
    padding: 10px 13px;
    cursor: pointer;
    font-family: inherit;
    transition: border-color 0.12s ease, background 0.12s ease;
  }}
  .step-card:hover {{ border-color: #8c98a8; background: #f2f5f8; }}
  .step-card.active {{ border-color: #c4701a; background: #fff9f2; box-shadow: inset 0 0 0 1px #c4701a; }}
  .step-card .sc-title {{ font-size: 13px; font-weight: 700; color: #161c24; margin-bottom: 3px; }}
  .step-card.active .sc-title {{ color: #a3590f; }}
  .step-card .sc-desc {{ font-size: 12px; color: #4a5564; line-height: 1.38; }}
  .step-print-col {{ text-align: left; padding: 5px 6px 0 6px; }}
  .step-print-col .col-title {{ font-size: 13px; font-weight: 700; color: #161c24; margin-bottom: 2px; }}
  .step-print-col .col-sub {{ font-size: 12px; color: #4a5564; line-height: 1.4; }}
  .orient-desc-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-top: 8px; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th {{
    text-align: left;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #5f6a78;
    border-bottom: 1.5px solid #161c24;
    padding: 5px 8px 5px 0;
  }}
  td {{ border-bottom: 1px solid #e6eaf0; padding: 6px 8px 6px 0; vertical-align: top; }}
  td.k {{ font-weight: 600; color: #161c24; width: 38%; }}
  td.v {{ color: #2c3540; }}
  tr.hl-row td {{ background: #f2faf7; }}
  .compact-table td {{ padding: 5px 6px 5px 0; font-size: 12.5px; line-height: 1.35; }}
  .mono {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; }}
  .num-badge {{
    display: inline-block; width: 20px; height: 20px; line-height: 20px; text-align: center;
    border-radius: 50%; font-size: 10.5px; font-weight: 700; color: #ffffff;
  }}
  .b1 {{ background: #5c6674; }} .b2 {{ background: #2c6e84; }} .b3 {{ background: #c47a24; }}
  .b4 {{ background: #c47a24; }} .b5 {{ background: #2c6e84; }} .b6 {{ background: #c4701a; }}
  .b7 {{ background: #4a5664; }} .b9 {{ background: #1e252e; }}

  .compact-list {{ margin: 6px 0 0 0; padding-left: 18px; font-size: 13px; line-height: 1.48; color: #2c3540; }}
  .compact-list li {{ margin-bottom: 6px; }}
  a {{ color: #1c4e80; text-decoration: none; border-bottom: 1px solid #b8cde0; }}
  .page-footer {{
    margin-top: 14px; padding-top: 6px; border-top: 1px solid #d8dee6;
    display: flex; justify-content: space-between;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px; color: #7a8594;
  }}

  .viewer-section {{ margin-top: 30px; padding-top: 20px; border-top: 2px solid #161c24; }}
  .viewer-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; flex-wrap: wrap; gap: 8px; }}
  .viewer-head .vh-title {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 13px; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; color: #161c24;
  }}
  .viewer-head .vh-hint {{ font-size: 12px; color: #5f6a78; }}
  .viewer-picker-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    flex-wrap: wrap;
  }}
  .stl-select {{
    flex: 1 1 320px;
    max-width: 640px;
    height: 36px;
    padding: 0 12px;
    border: 1.5px solid #94a3b8;
    border-radius: 6px;
    background: #ffffff;
    color: #0f172a;
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }}
  .stl-select:focus {{ outline: none; border-color: #0f766e; box-shadow: 0 0 0 2px rgba(15, 118, 110, 0.2); }}
  .stl-step-btn {{
    appearance: none;
    height: 36px;
    padding: 0 12px;
    border: 1px solid #bcc7d6;
    border-radius: 6px;
    background: #f8fafc;
    color: #1e293b;
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
  }}
  .stl-step-btn:hover {{ background: #e2e8f0; border-color: #64748b; color: #0f172a; }}
  .stl-count-badge {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11.5px;
    font-weight: 600;
    color: #475569;
    margin-left: auto;
  }}
  .viewer-stage {{
    position: relative; border: 1px solid #d8dee6; border-radius: 4px;
    background: radial-gradient(circle at 50% 42%, #f8fafc 0%, #e4eaf2 100%); overflow: hidden;
  }}
  #stl-canvas {{ display: block; width: 100%; height: clamp(420px, 52vh, 540px); cursor: grab; touch-action: none; }}
  #stl-canvas:active {{ cursor: grabbing; }}
  .viewer-controls {{ position: absolute; top: 12px; right: 12px; display: flex; gap: 5px; flex-wrap: wrap; }}
  .vbtn {{
    appearance: none; border: 1px solid #cfd6df; background: rgba(255, 255, 255, 0.94); color: #161c24;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11px; font-weight: 700;
    padding: 5px 9px; border-radius: 4px; cursor: pointer;
  }}
  .vbtn:hover {{ background: #ffffff; border-color: #161c24; }}
  .vbtn.on {{ background: #c4701a; border-color: #c4701a; color: #ffffff; }}
  .viewer-meta {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    padding: 10px 14px; border-top: 1px solid #e2e7ee; background: #fafbfc; font-size: 12.5px;
  }}
  .vm-desc {{ color: #2c3540; }}
  .vm-stats {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; color: #4a5564; }}

  /* TIER 2: Medium / Narrow Desktop & Tablet (761px - 1239px)
     3D Stage stays wide beside Inspector; Camera Views docks cleanly across full width below! */
  @media screen and (max-width: 1239px) {{
    .wb-main {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 284px;
      height: auto;
      overflow: visible;
    }}
    .wb-stage {{
      grid-column: 1;
      grid-row: 1;
      min-width: 0;
      height: 672px;
    }}
    .wb-inspector {{
      grid-column: 2;
      grid-row: 1;
      width: 284px;
      height: 672px;
    }}
    .wb-splitter {{ display: none !important; }}
    .wb-camdrawer {{
      grid-column: 1 / -1;
      grid-row: 2;
      width: 100% !important;
      flex: none !important;
      min-width: 0;
      max-width: none;
      height: auto !important;
      overflow: visible !important;
      border-top: 1.5px solid #bcc7d6;
    }}
    .wb-camdrawer .camgrid-body {{
      flex: none !important;
      height: auto !important;
      min-height: auto !important;
      display: grid;
      grid-template-columns: 1fr 1fr;
      align-items: start;
      gap: 10px;
      overflow: visible !important;
    }}
    .grid-exploded {{ grid-template-columns: 1fr; gap: 16px; }}
    .grid-mount-cam {{ grid-template-columns: 1fr; gap: 14px; }}
  }}

  /* TIER 3: Narrow Tablet & Mobile (<= 820px)
     Explicit flex: none + fixed canvas height + zero horizontal overflow! */
  @media screen and (max-width: 820px) {{
    html, body {{ overflow-x: clip; }}
    .sheet {{ width: 100%; max-width: 100%; margin: 0; padding: 12px 12px 24px 12px; border-radius: 0; border: none; box-shadow: none; overflow-x: clip; }}
    .workbench {{ max-width: 100%; }}
    .wb-main {{
      display: flex;
      flex-direction: column;
      height: auto;
      overflow: visible;
    }}
    .wb-stage {{
      flex: none !important;
      width: 100% !important;
      min-width: 0;
      height: auto !important;
    }}
    .canvas-wrap {{
      flex: none !important;
      width: 100%;
      height: clamp(320px, 48vh, 440px) !important;
    }}
    .wb-camdrawer {{
      flex: none !important;
      width: 100% !important;
      height: auto !important;
      overflow: visible !important;
      border-top: 1.5px solid #bcc7d6;
    }}
    .wb-camdrawer .camgrid-body {{
      flex: none !important;
      height: auto !important;
      display: flex;
      flex-direction: column;
      gap: 8px;
      overflow: visible !important;
    }}
    .wb-inspector {{
      flex: none !important;
      width: 100% !important;
      height: auto !important;
      overflow: visible;
      border-left: none;
      border-top: 1.5px solid #bcc7d6;
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px 16px;
    }}
    .insp-divider {{ display: none; }}
    .cov-summary {{ grid-column: 1 / -1; margin-top: 0; }}
    .dock-hint {{ display: none; }}
    .hero-dock {{ justify-content: center; }}
    .mv-live-grid {{ grid-template-columns: 1fr; }}
    .grid-two {{ grid-template-columns: 1fr; gap: 16px; }}
    .step-cards-3, .panel-headers-3 {{ grid-template-columns: 1fr; }}
    .viewer-topbar-note {{ display: none; }}
    table {{ display: block; width: 100%; overflow-x: auto; }}
    .stl-select {{ flex: 1 1 100%; min-width: 0; max-width: 100%; font-size: 12px; }}
    .legend-item {{ white-space: normal; }}
  }}
  @media screen and (max-width: 560px) {{
    h1 {{ font-size: 19px; }}
    .masthead {{ flex-direction: column; align-items: flex-start; gap: 4px; }}
    .doc-meta {{ text-align: left; }}
    .wb-topbar {{ padding: 0 10px; gap: 6px; }}
    .wb-title {{ font-size: 12px; }}
    .cam-drawer-btn {{ font-size: 11.5px; padding: 5px 9px; }}
    .wb-inspector {{ grid-template-columns: 1fr; }}
    .canvas-wrap {{ height: 320px !important; }}
    .attach-controls {{ flex-wrap: wrap; gap: 6px; font-size: 10.5px; }}
    .attach-controls input[type="range"] {{ width: 96px; }}
    .hero-toolbar {{ bottom: 8px; left: 8px; right: 8px; }}
  }}

  @media print {{
    html, body {{ background: #ffffff; font-size: 9pt; line-height: 1.4; color: #161c24; }}
    .sheet {{ width: auto; max-width: none; margin: 0; padding: 0; border: none !important; box-shadow: none !important; border-radius: 0; background: #ffffff; }}
    .print-page {{ display: flex; flex-direction: column; min-height: 248mm; }}
    .page-break {{ page-break-before: always; break-before: page; margin-top: 0 !important; padding-top: 0 !important; border-top: none !important; }}
    .no-print {{ display: none !important; }}
    .print-only {{ display: block !important; }}
    .print-inline {{ display: inline !important; }}
    .print-flex {{ display: flex !important; }}
    .print-grid {{ display: grid !important; }}

    .masthead {{ border-bottom: 2px solid #161c24; padding-bottom: 5px; margin-bottom: 7px; }}
    .eyebrow {{ display: block; font-size: 7.2pt; letter-spacing: 0.12em; margin-bottom: 2px; color: #c4701a; }}
    h1 {{ font-size: 16pt; letter-spacing: -0.02em; }}
    .doc-meta {{ font-size: 7.5pt; line-height: 1.4; color: #475569; }}
    .lead {{ font-size: 8.8pt; line-height: 1.42; margin: 0 0 7px 0; max-width: none; color: #334155; }}

    .pdf-html-callout {{
      background: #f0fdfa;
      border: 1px solid #99f6e4;
      border-left: 3.5px solid #0f766e;
      border-radius: 4px;
      padding: 5.5px 10px;
      margin: 0 0 7px 0;
      font-size: 8pt;
      line-height: 1.36;
      color: #134e4a;
    }}
    .pdf-html-callout strong {{ color: #0f172a; }}
    .pdf-html-callout code {{
      font-family: Consolas, "SFMono-Regular", Menlo, monospace;
      font-size: 7.6pt;
      background: rgba(15, 118, 110, 0.10);
      padding: 0.5px 3.5px;
      border-radius: 3px;
      color: #0f172a;
    }}

    h2 {{
      font-size: 8.3pt;
      letter-spacing: 0.08em;
      color: #1e293b;
      border-bottom: 1.2px solid #cbd5e1;
      padding-bottom: 2.5px;
      margin: 8px 0 5px 0;
    }}
    .grid-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }}
    .grid-exploded {{ display: block !important; margin-bottom: 6px; }}
    .grid-mount-cam {{ display: block !important; }}
    .figure-box {{ border: none !important; padding: 0 !important; border-radius: 0; background: transparent !important; }}
    .cam-ref-card {{ border: none !important; border-radius: 0; background: transparent !important; overflow: visible !important; }}

    .legend-strip {{
      display: flex !important;
      flex-wrap: nowrap;
      justify-content: space-between;
      gap: 4px 8px;
      background: #f8fafc;
      border: 1px solid #dce2ea;
      border-top: none;
      padding: 4px 9px !important;
      margin-top: 0 !important;
      font-size: 6.9pt;
      color: #334155;
    }}
    .dot {{ width: 7px; height: 7px; }}

    .fig1-img {{ width: 100%; height: auto; max-height: 258px; object-fit: contain; }}
    .fig2-img {{ width: 100%; height: auto; max-height: 218px; object-fit: contain; }}
    .fig3-img {{ width: 100%; max-height: 350px; object-fit: contain; }}
    .fig5-img {{ width: 100%; height: auto; max-height: 194px; object-fit: contain; }}
    .fig5b-img {{ width: 100%; height: auto; max-height: 218px; object-fit: contain; }}
    figcaption {{ font-size: 7.6pt; margin-top: 3px; line-height: 1.28; color: #475569; }}

    .panel-headers-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-top: 5px !important; }}
    .step-print-col {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 4.5px 8px; }}
    .step-print-col .col-title {{ font-size: 7.9pt; font-weight: 700; color: #0f172a; margin-bottom: 1.5px; }}
    .step-print-col .col-sub {{ font-size: 7.4pt; line-height: 1.3; color: #334155; }}

    .print-cam-row {{
      display: grid !important;
      grid-template-columns: 1.08fr 1fr;
      gap: 12px;
      align-items: stretch;
      margin-top: 7px;
    }}
    .print-cam-notes {{
      display: flex !important;
      flex-direction: column;
      justify-content: space-between;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 4px;
      padding: 8px 11px;
      font-size: 7.8pt;
      line-height: 1.36;
      color: #334155;
    }}
    .print-cam-notes .pcn-title {{
      font-size: 8.2pt;
      font-weight: 700;
      color: #0f172a;
      margin-bottom: 4px;
      padding-bottom: 3px;
      border-bottom: 1px solid #dce2ea;
    }}
    .print-cam-notes ul {{
      margin: 0 0 6px 0;
      padding-left: 14px;
    }}
    .print-cam-notes li {{ margin-bottom: 3px; }}
    .print-cam-disclaimer {{
      background: #fffbeb;
      border: 1px solid #fde68a;
      border-left: 3px solid #d97706;
      border-radius: 3px;
      padding: 5.5px 8px;
      font-size: 7.5pt;
      line-height: 1.34;
      color: #78350f;
    }}

    table {{ display: table !important; font-size: 7.9pt; width: 100%; border-collapse: collapse; }}
    th {{ font-size: 7.2pt; border-bottom: 1.5px solid #161c24; padding: 3.5px 6px 3.5px 0; color: #475569; }}
    td {{ padding: 3px 6px 3px 0; border-bottom: 1px solid #e2e8f0; }}
    td.k {{ width: 34%; }}
    .compact-table {{ margin-top: 8px; }}
    .compact-table td {{ padding: 3.3px 7px 3.3px 4px; font-size: 7.9pt; line-height: 1.28; }}
    .compact-table tbody tr:nth-child(even) td {{ background: #f8fafc; }}
    .bom-note {{ font-size: 7.6pt; line-height: 1.36; color: #475569; margin-top: 6px; padding: 5.5px 9px; background: #f8fafc; border-left: 2.5px solid #94a3b8; }}
    .mono {{ font-size: 7.6pt; }}
    .num-badge {{ width: 17px; height: 17px; line-height: 17px; font-size: 7.2pt; }}
    .compact-list {{ margin: 3px 0 0 0; padding-left: 15px; font-size: 7.9pt; line-height: 1.36; color: #2c3540; }}
    .compact-list li {{ margin-bottom: 3.5px; }}
    .page-footer {{ margin-top: auto; padding-top: 5px; border-top: 1px solid #cbd5e1; font-size: 7.2pt; color: #64748b; }}
  }}
</style>
</head>
<body>

<div class="sheet">
  <div class="viewer-topbar-note no-print">
    <span>Drag: orbit · Right/Shift-drag: pan · Scroll: zoom · Double-click: reset</span>
    <span><a href="#multiview-section">Multiview</a> &nbsp;·&nbsp; <a href="#specs-section">Specifications</a> &nbsp;·&nbsp; <a href="#bom-section">BOM</a> &nbsp;·&nbsp; <a href="#clamp-3d">Mounting &amp; Camera</a> &nbsp;·&nbsp; <a href="#interactive-3d">STL Inspector</a> &nbsp;·&nbsp; <a href="javascript:window.print()">Print PDF</a></span>
  </div>

  <!-- PAGE 1 -->
  <div class="print-page">
  <div class="masthead">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>{html.escape(data['title'])}</h1>
    </div>
    <div class="doc-meta">
      {html.escape(data['doc_type'].upper())}{meta_units_p1}
    </div>
  </div>

  <p class="lead">{inline_md(data['lead'])}</p>

  <div class="pdf-html-callout print-only">
    <strong>Interactive 3D HTML Guide Available:</strong> This PDF is a static reference copy. If <code>{SLUG}.html</code> was shared alongside this PDF, open it in any web browser (works completely offline) for interactive, spinnable 3D viewers of the enclosure, exploded assembly, camera lens rings, and all 9 printable STL files, plus live cube-size, focal-length, and camera-view controls.
  </div>

  <!-- FIG 1: UNIFIED CAD WORKBENCH ON SCREEN; STATIC 2-PANEL FIGURE IN PRINT/PDF -->
  <figure style="margin-bottom:8px;">
    <div class="workbench no-print" id="hero-workbench">
      <div class="wb-main" id="wb-main">
        <!-- Primary 3D Viewport + Slim View-Preset Bar -->
        <div class="wb-stage" id="wb-stage">
          <div class="wb-topbar">
            <span class="wb-title" id="hero-stage-title">0.50 m Cube · 5-Cam Overlap · 2.8 mm</span>
            <button type="button" class="cam-drawer-btn" id="cam-drawer-toggle" aria-expanded="false">
              <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
                <rect x="1.5" y="2" width="13" height="5" rx="1"/>
                <rect x="1.5" y="9" width="5.5" height="5" rx="1"/>
                <rect x="9" y="9" width="5.5" height="5" rx="1"/>
              </svg>
              <span id="cam-drawer-label">Show Camera Views</span>
            </button>
          </div>
          <div class="canvas-wrap">
            <canvas id="hero-canvas"></canvas>
            <div class="pov-overlay" id="pov-overlay">
              <div class="pov-frame">
                <div class="pov-margin"></div>
                <div class="pov-badge" id="pov-badge">Camera 1 POV &middot; 2.8 mm</div>
                <button type="button" class="pov-exit-btn" id="pov-exit-btn">&larr; Back to Orbit</button>
              </div>
            </div>
          </div>
          <div class="hero-dock">
            <span class="dock-hint">Drag: orbit &middot; Right-drag: pan &middot; Scroll: zoom</span>
            <div class="seg-track">
              <button type="button" class="seg-btn" data-hero="iso">3/4</button>
              <button type="button" class="seg-btn" data-hero="front">Front</button>
              <button type="button" class="seg-btn" data-hero="side">Side</button>
              <button type="button" class="seg-btn" data-hero="top">Top</button>
              <button type="button" class="seg-btn" data-hero="reset">Reset</button>
            </div>
          </div>
        </div>

        <!-- Draggable Splitter Handle -->
        <div class="wb-splitter" id="wb-splitter" role="separator" aria-orientation="vertical" aria-label="Resize Camera Views panel"></div>

        <!-- Collapsible Resizable Camera Views Drawer (closed by default) -->
        <div class="wb-camdrawer" id="hero-camgrid">
          <div class="wb-topbar">
            <span class="wb-title">Camera Views <span class="t-dim" id="camgrid-focal-hint">&middot; 2.8 mm</span></span>
            <button type="button" class="wb-close-btn" id="cam-drawer-close" title="Hide Camera Views" aria-label="Hide Camera Views">&times;</button>
          </div>
          <div class="camgrid-body">
            <button type="button" class="cam-feed-card" data-feed="4" style="--cam-col:#0f6b5b;" title="Click to toggle Top Camera POV">
              <canvas id="feed-4" width="480" height="300"></canvas>
              <div class="cam-feed-margin"></div>
              <span class="cam-feed-tag">Top Camera</span>
              <span class="cam-feed-sub" id="feed-sub-4">Z = 604 mm</span>
            </button>
            <div class="camgrid-2x2">
              <button type="button" class="cam-feed-card" data-feed="0" style="--cam-col:#c03221;" title="Click to toggle Camera 1 POV">
                <canvas id="feed-0" width="320" height="200"></canvas>
                <div class="cam-feed-margin"></div>
                <span class="cam-feed-tag">Camera 1</span>
              </button>
              <button type="button" class="cam-feed-card" data-feed="1" style="--cam-col:#1b5aa6;" title="Click to toggle Camera 2 POV">
                <canvas id="feed-1" width="320" height="200"></canvas>
                <div class="cam-feed-margin"></div>
                <span class="cam-feed-tag">Camera 2</span>
              </button>
              <button type="button" class="cam-feed-card" data-feed="2" style="--cam-col:#b85a00;" title="Click to toggle Camera 3 POV">
                <canvas id="feed-2" width="320" height="200"></canvas>
                <div class="cam-feed-margin"></div>
                <span class="cam-feed-tag">Camera 3</span>
              </button>
              <button type="button" class="cam-feed-card" data-feed="3" style="--cam-col:#6a329f;" title="Click to toggle Camera 4 POV">
                <canvas id="feed-3" width="320" height="200"></canvas>
                <div class="cam-feed-margin"></div>
                <span class="cam-feed-tag">Camera 4</span>
              </button>
            </div>
          </div>
          <div class="camgrid-foot">
            <span>Click any view for POV</span>
            <span class="mono">5% margin</span>
          </div>
        </div>

        <!-- Consolidated Right Inspector Sidebar -->
        <aside class="wb-inspector">
          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Focal Length</span>
              <span class="insp-val" id="focal-readout">2.8 mm</span>
            </div>
            <input id="focal-slider" class="cad-range" type="range" min="2.8" max="12.0" step="0.1" value="2.8">
          </div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-head-left">
                <span class="insp-label">Enclosure</span>
                <button type="button" class="lock-icon-btn locked" id="size-lock-btn" title="Unlock width &amp; height" aria-pressed="true">
                  <svg width="13" height="13" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path id="size-lock-icon" d="M4.5 7V5a3.5 3.5 0 1 1 7 0v2h1a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 12.5 15h-9A1.5 1.5 0 0 1 2 13.5v-5A1.5 1.5 0 0 1 3.5 7h1zm1.5 0h4V5a2 2 0 1 0-4 0v2z"/></svg>
                </button>
              </span>
              <span class="insp-val" id="box-size-summary">0.50 m</span>
            </div>
            <div class="wh-single" id="wh-single">
              <input id="box-uniform-slider" class="cad-range" type="range" min="250" max="1000" step="10" value="500">
            </div>
            <div class="wh-split hidden" id="wh-split">
              <div class="wh-row">
                <span class="wh-axis">W</span>
                <input id="box-width-slider" class="cad-range" type="range" min="250" max="1000" step="10" value="500">
                <span class="wh-val" id="box-width-readout">0.50 m</span>
              </div>
              <div class="wh-row">
                <span class="wh-axis">H</span>
                <input id="box-height-slider" class="cad-range" type="range" min="250" max="1000" step="10" value="500">
                <span class="wh-val" id="box-height-readout">0.50 m</span>
              </div>
            </div>
          </div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Midrail</span>
              <span class="insp-val" id="midrail-readout">300 mm</span>
            </div>
            <input id="midrail-slider" class="cad-range" type="range" min="148" max="465" step="2" value="300">
          </div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-head-left">
                <span class="insp-label">Camera Tilt</span>
                <button type="button" class="auto-pill on" id="pitch-auto-btn" aria-pressed="true" title="Auto-aim side cameras toward arena center">Auto</button>
              </span>
              <span class="insp-val" id="pitch-readout">16.0&deg;</span>
            </div>
            <input id="pitch-slider" class="cad-range" type="range" min="0" max="55" step="0.5" value="16">
          </div>

          <div class="insp-divider"></div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Overlap Zone</span>
            </div>
            <div class="seg-track seg-full" id="opt-overlap-group">
              <button type="button" class="seg-btn" data-ov="ov2">&ge;2</button>
              <button type="button" class="seg-btn" data-ov="ov3">&ge;3</button>
              <button type="button" class="seg-btn" data-ov="ov4">&ge;4</button>
              <button type="button" class="seg-btn on-teal" data-ov="ov5">5</button>
              <button type="button" class="seg-btn" data-ov="none">Off</button>
            </div>
          </div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Camera Frustums</span>
              <span class="mini-link-group">
                <button type="button" class="mini-link" id="fr-all-btn">All</button>
                <button type="button" class="mini-link" id="fr-none-btn">Off</button>
              </span>
            </div>
            <div class="frustum-grid" id="cam-filter-row">
              <button type="button" class="dock-cam-pill span-2" data-cam="4" style="--cam-col:#0f6b5b;">Top Camera</button>
              <button type="button" class="dock-cam-pill" data-cam="0" style="--cam-col:#c03221;">Camera 1</button>
              <button type="button" class="dock-cam-pill" data-cam="1" style="--cam-col:#1b5aa6;">Camera 2</button>
              <button type="button" class="dock-cam-pill" data-cam="2" style="--cam-col:#b85a00;">Camera 3</button>
              <button type="button" class="dock-cam-pill" data-cam="3" style="--cam-col:#6a329f;">Camera 4</button>
            </div>
          </div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Scene &amp; Subject</span>
            </div>
            <div class="tbtn-row-2">
              <button type="button" class="tbtn on" id="hero-mouse-btn" data-animal="mouse">Mouse</button>
              <button type="button" class="tbtn" id="hero-rat-btn" data-animal="rat">Rat</button>
            </div>
            <div class="tbtn-row-3">
              <button type="button" class="tbtn on" id="hero-rays-btn">Rays</button>
              <button type="button" class="tbtn" id="hero-lights-btn">Lights</button>
              <button type="button" class="tbtn" id="hero-cables-btn">Cables</button>
            </div>
          </div>

          <div class="insp-divider"></div>

          <div class="insp-group">
            <div class="insp-head">
              <span class="insp-label">Explode</span>
              <span class="insp-val" id="explode-readout">0%</span>
            </div>
            <input id="hero-explode" class="cad-range" type="range" min="0" max="100" value="0">
          </div>

          <div class="cov-summary">
            <div class="cov-hero-row">
              <span class="cov-hero-sub" id="hud-vol-lbl">=5 · Lower 200 mm</span>
              <span class="cov-hero-val" id="hud-vol">71.2%</span>
            </div>
            <div class="cov-bar"><span id="hud-vol-bar" style="width:71.2%;"></span></div>
            <div class="cov-meta-grid">
              <div>
                <div class="cov-stat-k" id="hud-flr-lbl">Floor (=5)</div>
                <div class="cov-stat-v" id="hud-flr">68.0%</div>
              </div>
              <div>
                <div class="cov-stat-k">Usable FOV</div>
                <div class="cov-stat-v" id="hud-fov">85.6° × 60.1°</div>
              </div>
            </div>
          </div>
        </aside>
      </div>

      <div class="legend-strip">
        <span class="legend-item"><span class="dot" style="background:#b8c0c8;"></span>2020 Extrusions</span>
        <span class="legend-item"><span class="dot" style="background:#2d9e59;"></span>R074 Corners · R075 Mid-Rails &amp; Wraps (PETG)</span>
        <span class="legend-item"><span class="dot" style="background:#f4c032;"></span>95A TPU Cushions &amp; T-Nut Cradles</span>
        <span class="legend-item"><span class="dot" style="background:#d6761c;"></span>R061 Arms · R053 Shoes</span>
        <span class="legend-item"><span class="dot" style="background:#24809e;"></span>R061 Jaws · R053 Clips</span>
        <span class="legend-item"><span class="dot" style="background:#232830;"></span>AR0234 Cameras · LEDs · R054 Clips</span>
        <span class="legend-item"><span class="dot" style="background:#0f766e;"></span>Overlap Volume</span>
      </div>
    </div>

    <!-- Print/PDF static hero -->
    <div class="figure-box print-only">
      <img class="fig1-img" src="{embed_image(f1.get('Image', 'images/fig1-assembled.png'))}" alt="Complete 5-camera cube enclosure and 2.8 mm overlap volume">
      <div class="legend-strip" style="padding:5px 0 0 0;margin-top:5px;">
        <span class="legend-item"><span class="dot" style="background:#b8c0c8;"></span>2020 Extrusions</span>
        <span class="legend-item"><span class="dot" style="background:#2d9e59;"></span>R074 Corners · R075 Mid-Rails &amp; Wraps (PETG)</span>
        <span class="legend-item"><span class="dot" style="background:#f4c032;"></span>95A TPU Cushions &amp; T-Nut Cradles</span>
        <span class="legend-item"><span class="dot" style="background:#d6761c;"></span>R061 Arms · R053 Shoes</span>
        <span class="legend-item"><span class="dot" style="background:#24809e;"></span>R061 Jaws · R053 Clips</span>
        <span class="legend-item"><span class="dot" style="background:#232830;"></span>AR0234 Cameras · LEDs · R054 Clips</span>
        <span class="legend-item"><span class="dot" style="background:#0f766e;"></span>Overlap Volume</span>
      </div>
    </div>
    <figcaption><strong>Fig. 1</strong> — {inline_md(f1.get('Caption', ''))}</figcaption>
  </figure>

  <h2 id="multiview-section">{html.escape(f2.get('heading', 'Dimensions & Multiview Envelope'))}</h2>
  <figure style="margin-bottom:8px;">
    <!-- Screen: Live Scale-Linked Orthographic Multiview Envelope (lights & cables hidden) -->
    <div class="mv-live-grid no-print" id="mv-live-grid">
      <div class="mv-panel">
        <div class="mv-panel-head">
          <span>A. Front</span>
        </div>
        <canvas id="mv-front" width="560" height="450"></canvas>
      </div>
      <div class="mv-panel">
        <div class="mv-panel-head">
          <span>B. Side</span>
        </div>
        <canvas id="mv-side" width="560" height="450"></canvas>
      </div>
      <div class="mv-panel">
        <div class="mv-panel-head">
          <span>C. Top</span>
        </div>
        <canvas id="mv-top" width="560" height="450"></canvas>
      </div>
    </div>
    <!-- Print/PDF: High-res static 500 mm orthographic plate -->
    <img class="fig2-img print-only" src="{embed_image(f2.get('Image', 'images/fig2-orthographic.png'))}" alt="Front, side, and top orthographic dimensions">
    <figcaption><strong>Fig. 2</strong> — <span id="fig2-live-caption">{inline_md(f2.get('Caption', ''))}</span></figcaption>
  </figure>

  <div id="specs-section" class="grid-two" style="margin-bottom:6px;">
    <div>
      <h2 style="margin-top:8px;">Frame &amp; Mechanical Specifications</h2>
      <table><tbody>
{spec_rows(data['mech_specs'])}
      </tbody></table>
    </div>
    <div>
      <h2 style="margin-top:8px;">Cameras, Optics &amp; Hardware</h2>
      <table><tbody>
{spec_rows(data['opt_specs'])}
      </tbody></table>
    </div>
  </div>

  <div class="page-footer print-only print-flex">
    <span>{html.escape(footer_brand)}</span>
    <span>{footer_p1_right}</span>
  </div>
  </div>

  <!-- PAGE 2 -->
  <div class="page-break"></div>
  <div class="print-page">

  <div class="masthead">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>{html.escape(data['page2_title'])}</h1>
    </div>
    <div class="doc-meta print-only">
      {html.escape(data['doc_type'].upper())}{meta_units_p2}
    </div>
  </div>

  <h2 id="bom-section">Exploded Assembly &amp; Bill of Materials</h2>
  <div class="grid-exploded">
    <figure>
      <!-- Screen: Interactive Spinnable 3D Exploded Assembly -->
      <div class="explode-stage no-print">
        <div class="hero-panel-bar">
          <span>Exploded Assembly</span>
          <span class="mono" id="exp3d-readout" style="color:#475569;font-weight:700;">65%</span>
        </div>
        <canvas id="explode-canvas"></canvas>
        <div class="hero-toolbar">
          <div class="attach-controls">
            <span>Explode</span>
            <input id="exp3d-slider" type="range" min="0" max="100" value="65" style="width:140px;">
            <button type="button" class="vbtn on" id="exp3d-lights">Lights</button>
          </div>
          <div class="mini-btns">
            <button type="button" class="vbtn" data-exp3d-v="iso">3/4</button>
            <button type="button" class="vbtn" data-exp3d-v="top">Top</button>
            <button type="button" class="vbtn" data-exp3d-v="front">Front</button>
            <button type="button" class="vbtn" data-exp3d-v="reset">Reset</button>
          </div>
        </div>
      </div>
      <!-- Print/PDF: High-res static numbered exploded diagram -->
      <img class="fig3-img print-only" src="{embed_image(f3.get('Image', 'images/fig3-exploded.png'))}" alt="Exploded enclosure assembly numbered 1 to 9">
      <figcaption><strong>Fig. 3</strong> — {inline_md(f3.get('Caption', ''))} <span class="no-print">Drag to orbit, scrub the explode slider, or click any BOM row to highlight that component.</span></figcaption>
    </figure>
    <div>
      <table class="compact-table">
        <thead>
          <tr><th>#</th><th>Component &amp; STL File</th><th style="text-align:center;">Qty</th><th>Size (mm)</th><th>Vol (cm³)</th></tr>
        </thead>
        <tbody>
{chr(10).join(bom_rows_html)}
        </tbody>
      </table>
      <p class="bom-note">{inline_md(data['bom_note'])}</p>
    </div>
  </div>

  <div class="page-footer print-only print-flex">
    <span>{html.escape(footer_brand)}</span>
    <span>{footer_p2_right}</span>
  </div>
  </div>

  <!-- PAGE 3 (Print-only page break; seamless flow on screen) -->
  <div class="page-break print-only"></div>
  <div class="print-page">

  <div class="masthead print-only print-flex">
    <div>
      <div class="eyebrow">{html.escape(data['eyebrow'])}</div>
      <h1>Mounting, Optics &amp; Build Guide</h1>
    </div>
    <div class="doc-meta">
      {html.escape(data['doc_type'].upper())}{meta_units_p3}
    </div>
  </div>

  <h2 id="clamp-3d">{html.escape(f4.get('heading', 'R061 Hinged Rail-Saddle Mounting & Camera'))}</h2>
  <figure style="margin-bottom:8px;">
    <div class="figure-box">
      <div class="grid-mount-cam">
        <div>
          <!-- Screen interactive Three.js R061 clamping animation -->
          <div class="no-print">
            <div class="clamp-stage">
              <div class="hero-panel-bar">
                <span>R061 Hinged Rail-Saddle Clamp &amp; Cold-Shoe Lock</span>
              </div>
              <canvas id="clamp-canvas"></canvas>
              <div class="hero-toolbar">
                <div class="attach-controls">
                  <button type="button" class="vbtn" id="clamp-play">Play</button>
                  <span>Open</span>
                  <input id="clamp-slider" type="range" min="0" max="100" value="22">
                  <span>Locked</span>
                </div>
                <div class="mini-btns">
                  <button type="button" class="vbtn" data-clamp-v="iso">3/4</button>
                  <button type="button" class="vbtn" data-clamp-v="jaw">Jaw</button>
                  <button type="button" class="vbtn" data-clamp-v="shoe">Shoe</button>
                  <button type="button" class="vbtn" data-clamp-v="reset">Reset</button>
                </div>
              </div>
            </div>
            <div class="step-cards-3" id="clamp-step-cards">
{step_cards_screen_html}
            </div>
          </div>
          <!-- Print/PDF static 3-step sequence -->
          <div class="print-only">
            <img class="fig5-img" src="{embed_image(f4.get('Image', 'images/fig5-saddle-mount.png'))}" alt="Three-step R061 clamping and camera seating sequence">
            <div class="panel-headers-3" style="text-align:left;margin-top:4px;">
{step_cols_print_html}
            </div>
          </div>
        </div>
        <!-- Side-by-side Interactive 3D Representative Camera & 3-Ring Varifocal Lens -->
        <div class="cam-ref-card">
          <div class="cam3d-stage no-print">
            <div class="hero-panel-bar">
              <span>Representative Camera &amp; 3-Ring Lens</span>
            </div>
            <div class="cam3d-canvas-wrap">
              <canvas id="cam-closeup-canvas"></canvas>
            </div>
            <div class="cam3d-toolbar">
              <button type="button" class="vbtn" data-cam-part="aperture">Aperture</button>
              <button type="button" class="vbtn" data-cam-part="zoom">Zoom</button>
              <button type="button" class="vbtn" data-cam-part="focus">Focus</button>
              <button type="button" class="vbtn" data-cam-part="ballhead">Ball Head</button>
              <button type="button" class="vbtn" data-cam-part="reset">Reset</button>
            </div>
            <div class="cam3d-part-info" id="cam3d-part-info">Drag to orbit &middot; Select a ring or ball head to inspect in 3D.</div>
            <div class="cam3d-note"><strong>Representative model:</strong> The specific camera and lens hardware is decided based on order requirements.</div>
          </div>
          <div class="print-cam-row print-only">
            <img class="fig5b-img" src="{embed_image(f4.get('Camera Image', 'images/fig5b-camera.png'))}" alt="Representative camera and 3-ring varifocal lens controls">
            <div class="print-cam-notes">
              <div>
                <div class="pcn-title">3-Ring Varifocal Lens &amp; Mount Notes</div>
                <ul>
                  <li><strong>1. Aperture Ring (O / C):</strong> Rear ring with thumbscrew; opens/closes iris to balance exposure and depth of field.</li>
                  <li><strong>2. Zoom Ring (W / T):</strong> Middle ring with thumbscrew; set wide (<code>2.8 mm</code>) for maximum 5-camera overlap.</li>
                  <li><strong>3. Focus Ring (N / &infin;):</strong> Front ring with thumbscrew; focus on the arena floor reticle before locking.</li>
                  <li><strong>Cold-Shoe Ball Head:</strong> Slides into the <code>R061</code> receiver pocket and locks with an M2.5&times;25 crossbolt.</li>
                </ul>
              </div>
              <div class="print-cam-disclaimer">
                <strong>Representative Model:</strong> The specific camera body, sensor, and lens hardware is selected based on individual order requirements.
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <figcaption><strong>Fig. 4</strong> — {inline_md(f4.get('Caption', ''))}</figcaption>
  </figure>

  <div class="grid-two" style="margin-top:8px;">
    <div>
      <h2 style="margin-top:0;">Frame Assembly &amp; Cable Routing</h2>
      <ul class="compact-list">
{asm_html}
      </ul>
    </div>
    <div>
      <h2 style="margin-top:0;">3D Printing &amp; Verification</h2>
      <ul class="compact-list">
{print_html}
      </ul>
    </div>
  </div>

  <div class="page-footer">
    <span>{html.escape(footer_brand)}</span>
    <span>{SLUG.upper()} (.HTML · .PDF · .MD) · IMAGES/ · STLS/<span class="print-inline"> · PAGE 3 / 3</span></span>
  </div>
  </div>

  <!-- FULL INDIVIDUAL STL INSPECTOR WITH DROPDOWN (Screen-only, includes ALL printable STLs) -->
  <section id="interactive-3d" class="viewer-section no-print">
    <div class="viewer-head">
      <span class="vh-title">STL Inspector</span>
      <span class="stl-count-badge">{len(models)} printable STLs</span>
    </div>
    <div class="viewer-picker-row">
      <button type="button" class="stl-step-btn" id="stl-prev-btn" aria-label="Previous STL">&lsaquo; Prev</button>
      <select id="stl-select" class="stl-select" aria-label="Select printable STL part">
{stl_options_html}
      </select>
      <button type="button" class="stl-step-btn" id="stl-next-btn" aria-label="Next STL">Next &rsaquo;</button>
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

<script id="scene-data" type="application/json">{scene_json}</script>
<script id="stl-data" type="application/json">{models_json}</script>
<script>{three_js}</script>
<script>
(function() {{
  const THREE = window.THREE;
  const OrbitControls = window.OrbitControls;
  const RoomEnvironment = window.RoomEnvironment;
  if (!THREE || !OrbitControls) return;

  // -------------------------------------------------------------------------
  // Geometry Decoding & CAD Z-up -> Three.js Y-up Helpers
  // -------------------------------------------------------------------------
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

  async function decodePackedCAD(sm) {{
    const q = await decompressDeflate(sm.b64);
    const n = sm.n;
    const pos = new Float32Array(n * 9);
    const [ox, oy, oz] = sm.min, s = sm.invScale;
    for (let i = 0; i < n * 9; i += 3) {{
      pos[i]   = ox + q[i]   * s;
      pos[i+1] = oy + q[i+1] * s;
      pos[i+2] = oz + q[i+2] * s;
    }}
    return {{ pos, n }};
  }}

  // CAD Z-up [x, y, z] relative to centerCAD -> Three.js Y-up [x, z, -y]
  function cadToGLVec(p, centerCAD) {{
    return new THREE.Vector3(p[0] - centerCAD[0], p[2] - centerCAD[2], -(p[1] - centerCAD[1]));
  }}

  function cadArrayToBufferGeo(posCAD, centerCAD, smooth) {{
    const [cx, cy, cz] = centerCAD;
    const glPos = new Float32Array(posCAD.length);
    for (let i = 0; i < posCAD.length; i += 3) {{
      glPos[i]   = posCAD[i]   - cx;
      glPos[i+1] = posCAD[i+2] - cz;
      glPos[i+2] = -(posCAD[i+1] - cy);
    }}
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(glPos, 3));
    if (smooth) {{
      // Compute welded smooth vertex normals for organic/cylindrical meshes
      geo.computeVertexNormals();
      const norm = geo.attributes.normal.array;
      const accMap = new Map();
      for (let i = 0; i < glPos.length; i += 3) {{
        const key = `${{Math.round(glPos[i]*10)}},${{Math.round(glPos[i+1]*10)}},${{Math.round(glPos[i+2]*10)}}`;
        let a = accMap.get(key);
        if (!a) {{ a = [0, 0, 0]; accMap.set(key, a); }}
        a[0] += norm[i]; a[1] += norm[i+1]; a[2] += norm[i+2];
      }}
      for (let i = 0; i < glPos.length; i += 3) {{
        const key = `${{Math.round(glPos[i]*10)}},${{Math.round(glPos[i+1]*10)}},${{Math.round(glPos[i+2]*10)}}`;
        const a = accMap.get(key);
        if (a) {{
          const l = Math.hypot(a[0], a[1], a[2]) || 1;
          norm[i] = a[0]/l; norm[i+1] = a[1]/l; norm[i+2] = a[2]/l;
        }}
      }}
      geo.attributes.normal.needsUpdate = true;
    }} else {{
      geo.computeVertexNormals();
    }}
    return geo;
  }}

  function extractCreaseCADSegs(posCAD, n, cosThresh = 0.992) {{
    const edgeMap = new Map();
    const vkey = (x, y, z) => `${{Math.round(x*4)}},${{Math.round(y*4)}},${{Math.round(z*4)}}`;
    for (let t = 0; t < n; t++) {{
      const o = t * 9;
      const ax=posCAD[o], ay=posCAD[o+1], az=posCAD[o+2];
      const bx=posCAD[o+3], by=posCAD[o+4], bz=posCAD[o+5];
      const cx=posCAD[o+6], cy=posCAD[o+7], cz=posCAD[o+8];
      const e1x=bx-ax, e1y=by-ay, e1z=bz-az;
      const e2x=cx-ax, e2y=cy-ay, e2z=cz-az;
      let nx=e1y*e2z-e1z*e2y, ny=e1z*e2x-e1x*e2z, nz=e1x*e2y-e1y*e2x;
      const nl = Math.hypot(nx, ny, nz);
      if (nl < 1e-6) continue;
      nx /= nl; ny /= nl; nz /= nl;
      const pts = [[ax,ay,az], [bx,by,bz], [cx,cy,cz]];
      const ks = [vkey(ax,ay,az), vkey(bx,by,bz), vkey(cx,cy,cz)];
      for (let ei = 0; ei < 3; ei++) {{
        const i0 = ei, i1 = (ei + 1) % 3;
        if (ks[i0] === ks[i1]) continue;
        const ek = ks[i0] < ks[i1] ? (ks[i0] + "|" + ks[i1]) : (ks[i1] + "|" + ks[i0]);
        let rec = edgeMap.get(ek);
        if (!rec) {{ rec = {{ p0: pts[i0], p1: pts[i1], norms: [] }}; edgeMap.set(ek, rec); }}
        rec.norms.push([nx, ny, nz]);
      }}
    }}
    const segs = [];
    for (const rec of edgeMap.values()) {{
      let isCrease = rec.norms.length === 1;
      if (!isCrease) {{
        for (let i = 0; i < rec.norms.length && !isCrease; i++) {{
          for (let j = i + 1; j < rec.norms.length; j++) {{
            const d = rec.norms[i][0]*rec.norms[j][0] + rec.norms[i][1]*rec.norms[j][1] + rec.norms[i][2]*rec.norms[j][2];
            if (d < cosThresh) {{ isCrease = true; break; }}
          }}
        }}
      }}
      if (isCrease) segs.push([...rec.p0, ...rec.p1]);
    }}
    return segs;
  }}

  function makeTubeCADPos(segsCAD, radius) {{
    const out = [];
    for (const seg of segsCAD) {{
      const [ax, ay, az, bx, by, bz] = seg;
      const dx = bx - ax, dy = by - ay, dz = bz - az;
      const len = Math.hypot(dx, dy, dz);
      if (len < 0.5) continue;
      const ux = dx / len, uy = dy / len, uz = dz / len;
      const ref = Math.abs(uz) > 0.9 ? [1, 0, 0] : [0, 0, 1];
      let px = uy * ref[2] - uz * ref[1];
      let py = uz * ref[0] - ux * ref[2];
      let pz = ux * ref[1] - uy * ref[0];
      const pl = Math.hypot(px, py, pz) || 1;
      px = (px / pl) * radius; py = (py / pl) * radius; pz = (pz / pl) * radius;
      const qx = uy * pz - uz * py;
      const qy = uz * px - ux * pz;
      const qz = ux * py - uy * px;
      const ringA = [
        [ax + px, ay + py, az + pz], [ax + qx, ay + qy, az + qz],
        [ax - px, ay - py, az - pz], [ax - qx, ay - qy, az - qz],
      ];
      const ringB = [
        [bx + px, by + py, bz + pz], [bx + qx, by + qy, bz + qz],
        [bx - px, by - py, bz - pz], [bx - qx, by - qy, bz - qz],
      ];
      for (let i = 0; i < 4; i++) {{
        const j = (i + 1) % 4;
        out.push(...ringA[i], ...ringA[j], ...ringB[j]);
        out.push(...ringA[i], ...ringB[j], ...ringB[i]);
      }}
    }}
    return new Float32Array(out);
  }}

  // CAD Z-up vector math for camera frustum pyramid rays
  function vSub(a, b) {{ return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]; }}
  function vAdd(a, b) {{ return [a[0]+b[0], a[1]+b[1], a[2]+b[2]]; }}
  function vScale(a, s) {{ return [a[0]*s, a[1]*s, a[2]*s]; }}
  function vNorm(a) {{ const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0]/l, a[1]/l, a[2]/l]; }}
  function vCross(a, b) {{ return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]; }}

  function camBasisCAD(pos, tgt, rollDeg = 0) {{
    const fwd = vNorm(vSub(tgt, pos));
    const upRef = Math.abs(fwd[2]) > 0.95 ? [0, 1, 0] : [0, 0, 1];
    let right = vNorm(vCross(fwd, upRef));
    let up = vNorm(vCross(right, fwd));
    if (Math.abs(rollDeg) > 1e-4) {{
      const rad = rollDeg * Math.PI / 180.0;
      const c = Math.cos(rad), s = Math.sin(rad);
      const r2 = vAdd(vScale(right, c), vScale(up, s));
      const u2 = vSub(vScale(up, c), vScale(right, s));
      right = r2; up = u2;
    }}
    return {{ right, up, fwd }};
  }}

  function rayExitArena(origin, dir) {{
    let tmin = -Infinity, tmax = Infinity;
    for (let k = 0; k < 3; k++) {{
      if (Math.abs(dir[k]) < 1e-6) continue;
      let t1 = (20.0 - origin[k]) / dir[k];
      let t2 = (520.0 - origin[k]) / dir[k];
      if (t1 > t2) {{ const tmp = t1; t1 = t2; t2 = tmp; }}
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
    }}
    return (tmax > 10 && tmax >= tmin) ? Math.min(tmax, 820.0) : 260.0;
  }}

  function makeCameraPyramidRibs(cam, hfovDeg, vfovDeg) {{
    const {{ right, up, fwd }} = camBasisCAD(cam.pos, cam.tgt, cam.roll || 0);
    const th = Math.tan(hfovDeg * Math.PI / 360.0);
    const tv = Math.tan(vfovDeg * Math.PI / 360.0);
    const signs = [[-1,-1], [1,-1], [1,1], [-1,1]];
    const nearCorners = [];
    const segs = [];
    for (const [sx, sy] of signs) {{
      const dir = vNorm(vAdd(fwd, vAdd(vScale(right, sx * th), vScale(up, sy * tv))));
      const tEnd = rayExitArena(cam.pos, dir);
      const pEnd = vAdd(cam.pos, vScale(dir, tEnd));
      nearCorners.push(vAdd(cam.pos, vScale(dir, Math.min(82.0, tEnd * 0.45))));
      segs.push([...cam.pos, ...pEnd]);
    }}
    for (let i = 0; i < 4; i++) segs.push([...nearCorners[i], ...nearCorners[(i + 1) % 4]]);
    return segs;
  }}

  // Build oriented ELP AR0234 50x50x32 mm + Dia 30x35 mm varifocal camera group for alternate placements
  function buildOrientedCameraGroup(cam, centerCAD) {{
    const grp = new THREE.Group();
    const posGL = cadToGLVec(cam.pos, centerCAD);
    const tgtGL = cadToGLVec(cam.tgt, centerCAD);
    grp.position.copy(posGL);
    grp.lookAt(tgtGL);

    const bodyMat = new THREE.MeshStandardMaterial({{ color: 0x20242c, metalness: 0.45, roughness: 0.36 }});
    const barrelMat = new THREE.MeshStandardMaterial({{ color: 0x2c323c, metalness: 0.58, roughness: 0.30 }});
    const ringMat = new THREE.MeshStandardMaterial({{ color: 0x181c22, metalness: 0.40, roughness: 0.45 }});
    const glassMat = new THREE.MeshPhysicalMaterial({{ color: 0x164278, metalness: 0.12, roughness: 0.06, clearcoat: 1.0 }});

    const body = new THREE.Mesh(new THREE.BoxGeometry(50, 50, 32), bodyMat);
    body.position.z = -36;
    body.castShadow = true;
    grp.add(body);

    const barrel = new THREE.Mesh(new THREE.CylinderGeometry(14.3, 14.3, 33, 28), barrelMat);
    barrel.rotation.x = Math.PI / 2;
    barrel.position.z = -2.5;
    barrel.castShadow = true;
    grp.add(barrel);

    for (const rz of [-8.0, 4.2]) {{
      const ring = new THREE.Mesh(new THREE.CylinderGeometry(15.0, 15.0, 8.0, 28), ringMat);
      ring.rotation.x = Math.PI / 2;
      ring.position.z = rz;
      grp.add(ring);
    }}

    const glass = new THREE.Mesh(new THREE.CylinderGeometry(10.8, 10.8, 1.5, 24), glassMat);
    glass.rotation.x = Math.PI / 2;
    glass.position.z = 13.0;
    grp.add(glass);

    return grp;
  }}

  function makePBRMaterial(partId, rgb) {{
    const color = new THREE.Color().setRGB(rgb[0], rgb[1], rgb[2], THREE.SRGBColorSpace);
    if (partId.startsWith("rail_") || partId === "c5_rail") {{
      return new THREE.MeshStandardMaterial({{ color: 0xbac2cc, metalness: 0.74, roughness: 0.28, envMapIntensity: 0.92 }});
    }}
    if (partId.includes("diff")) {{
      return new THREE.MeshStandardMaterial({{ color: 0xfdfeff, emissive: 0xfffdf6, emissiveIntensity: 0.42, metalness: 0.0, roughness: 0.28 }});
    }}
    if (partId.includes("glass") || partId.includes("gls")) {{
      return new THREE.MeshPhysicalMaterial({{ color: 0x184888, metalness: 0.12, roughness: 0.06, clearcoat: 1.0 }});
    }}
    if (partId.includes("silver") || partId.includes("slv") || partId.includes("screws") || partId.includes("scr") || partId.includes("nut") || partId.includes("pivot") || partId === "c5_cam_shoe") {{
      return new THREE.MeshStandardMaterial({{ color: 0x9aa4b0, metalness: 0.86, roughness: 0.24 }});
    }}
    if (partId.includes("rings") || partId.includes("rng") || partId.startsWith("cc_ring_")) {{
      return new THREE.MeshStandardMaterial({{ color: 0x1a1e26, metalness: 0.36, roughness: 0.46 }});
    }}
    if (partId.includes("barrel") || partId.includes("cam_bar")) {{
      return new THREE.MeshStandardMaterial({{ color: 0x2e3540, metalness: 0.60, roughness: 0.28 }});
    }}
    if (partId.includes("cam") || partId.includes("ballhead") || partId === "cc_body" || partId === "cc_bh_blk") {{
      return new THREE.MeshStandardMaterial({{ color: 0x22262e, metalness: 0.48, roughness: 0.34 }});
    }}
    if (partId.startsWith("cable_trunk")) {{
      return new THREE.MeshStandardMaterial({{ color: 0x161a20, metalness: 0.06, roughness: 0.68 }});
    }}
    if (partId.startsWith("cable_C")) {{
      return new THREE.MeshStandardMaterial({{ color: 0x222730, metalness: 0.08, roughness: 0.56 }});
    }}
    if (partId.includes("_tpu_")) {{
      return new THREE.MeshStandardMaterial({{ color: 0xf4c032, metalness: 0.02, roughness: 0.68 }});
    }}
    if (partId.startsWith("r074_") || partId.startsWith("r075_")) {{
      return new THREE.MeshStandardMaterial({{ color: 0x2d9e59, metalness: 0.06, roughness: 0.36 }});
    }}
    if (partId.includes("vl49")) {{
      return new THREE.MeshStandardMaterial({{ color, metalness: 0.14, roughness: 0.48 }});
    }}
    if (partId === "arena_floor") {{
      return new THREE.MeshStandardMaterial({{ color: 0xeaeef3, metalness: 0.0, roughness: 0.82 }});
    }}
    if (partId === "scale_mouse") {{
      return new THREE.MeshStandardMaterial({{ color: 0xb0aca6, metalness: 0.0, roughness: 0.74 }});
    }}
    return new THREE.MeshStandardMaterial({{ color, metalness: 0.06, roughness: 0.42 }});
  }}

  // -------------------------------------------------------------------------
  // Reusable Three.js Studio Stage Factory (PBR + RoomEnvironment + OrbitControls)
  // -------------------------------------------------------------------------
  function createStudioStage(canvas, opts) {{
    if (!canvas) return null;
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, powerPreference: "high-performance" }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.04;

    const scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.62;

    const hemi = new THREE.HemisphereLight(0xffffff, 0xc8d2de, 0.78);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xfffaf2, 1.45);
    key.position.set(520, 820, 620);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.bias = -0.0005;
    scene.add(key);

    const fill = new THREE.DirectionalLight(0xdbe8ff, 0.52);
    fill.position.set(-640, 320, -480);
    scene.add(fill);

    const orbitCam = new THREE.PerspectiveCamera(34, 1.5, 1.0, 12000);
    const povCam = new THREE.PerspectiveCamera(60, 1.5, 5.0, 6000);
    let activeCam = orbitCam;

    const controls = new OrbitControls(orbitCam, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.screenSpacePanning = true;
    controls.maxDistance = 4200;
    controls.minDistance = 20;

    const rootGroup = new THREE.Group();
    const overlayGroup = new THREE.Group();
    scene.add(rootGroup);
    scene.add(overlayGroup);

    // Soft studio contact shadow catcher beneath the assembly
    const shadowPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(2400, 2400),
      new THREE.ShadowMaterial({{ opacity: 0.13 }})
    );
    shadowPlane.rotation.x = -Math.PI / 2;
    shadowPlane.receiveShadow = true;
    shadowPlane.visible = opts.shadowFloor !== false;
    scene.add(shadowPlane);

    const st = {{
      renderer, scene, orbitCam, povCam, controls,
      rootGroup, overlayGroup, shadowPlane, keyLight: key,
      centerCAD: [0, 0, 0],
      radius: 300,
      defAzim: opts.azim ?? 42,
      defElev: opts.elev ?? 24,
      defDistMul: opts.distMul ?? 2.75,
      dirty: true,
      partsById: new Map(),
      wireLines: [],
      wireOn: false,
      onUserOrbit: opts.onUserOrbit || null,
    }};

    function markDirty() {{ st.dirty = true; }}

    function setOrbitSpherical(azimDeg, elevDeg, distMul) {{
      const d = st.radius * (distMul ?? st.defDistMul);
      const a = azimDeg * Math.PI / 180;
      const e = Math.max(-88, Math.min(88, elevDeg)) * Math.PI / 180;
      controls.target.set(0, 0, 0);
      orbitCam.position.set(
        d * Math.cos(e) * Math.sin(a),
        d * Math.sin(e),
        d * Math.cos(e) * Math.cos(a)
      );
      orbitCam.near = Math.max(0.5, st.radius * 0.01);
      orbitCam.far = st.radius * 30.0;
      orbitCam.updateProjectionMatrix();
      controls.update();
      markDirty();
    }}

    function useOrbitCamera() {{
      activeCam = orbitCam;
      controls.enabled = true;
      markDirty();
    }}

    function usePovCamera(posCAD, tgtCAD, vfovDeg, rollDeg) {{
      activeCam = povCam;
      controls.enabled = false;
      const pGL = cadToGLVec(posCAD, st.centerCAD);
      const tGL = cadToGLVec(tgtCAD, st.centerCAD);
      const {{ up }} = camBasisCAD(posCAD, tgtCAD, rollDeg || 0);
      // Map CAD up vector [ux, uy, uz] -> GL [ux, uz, -uy]
      povCam.up.set(up[0], up[2], -up[1]).normalize();
      povCam.fov = vfovDeg;
      povCam.near = 18.0;
      povCam.far = 3500.0;
      povCam.position.copy(pGL);
      povCam.lookAt(tGL);
      povCam.updateProjectionMatrix();
      markDirty();
    }}

    function disposeGroup(grp) {{
      while (grp.children.length) {{
        const ch = grp.children.pop();
        ch.traverse(obj => {{
          if (obj.geometry) obj.geometry.dispose();
          if (obj.material) {{
            if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
            else obj.material.dispose();
          }}
        }});
      }}
    }}

    async function loadPackedParts(submeshes, buildEdges) {{
      disposeGroup(rootGroup);
      st.partsById.clear();
      st.wireLines = [];

      let minX=Infinity, minY=Infinity, minZ=Infinity, maxX=-Infinity, maxY=-Infinity, maxZ=-Infinity;
      const decoded = [];
      for (const sm of submeshes) {{
        const {{ pos, n }} = await decodePackedCAD(sm);
        for (let i = 0; i < pos.length; i += 3) {{
          const x = pos[i], y = pos[i+1], z = pos[i+2];
          if (x<minX) minX=x; if (x>maxX) maxX=x;
          if (y<minY) minY=y; if (y>maxY) maxY=y;
          if (z<minZ) minZ=z; if (z>maxZ) maxZ=z;
        }}
        decoded.push({{ sm, pos, n }});
      }}
      st.centerCAD = [(minX+maxX)*0.5, (minY+maxY)*0.5, (minZ+maxZ)*0.5];
      st.radius = Math.hypot(maxX-minX, maxY-minY, maxZ-minZ)*0.5 || 50.0;

      // Fit shadow camera frustum tightly around model
      const sExt = st.radius * 1.45;
      key.shadow.camera.left = -sExt;
      key.shadow.camera.right = sExt;
      key.shadow.camera.top = sExt;
      key.shadow.camera.bottom = -sExt;
      key.shadow.camera.near = 10;
      key.shadow.camera.far = st.radius * 12;
      key.shadow.camera.updateProjectionMatrix();
      key.position.set(st.radius * 1.6, st.radius * 2.4, st.radius * 1.9);
      shadowPlane.position.y = (minZ - st.centerCAD[2]) - 0.8;

      for (const {{ sm, pos }} of decoded) {{
        const geo = cadArrayToBufferGeo(pos, st.centerCAD, !!sm.smooth);
        const mat = makePBRMaterial(sm.id || "", sm.color || [0.5, 0.5, 0.5]);
        const mesh = new THREE.Mesh(geo, mat);
        mesh.castShadow = sm.id !== "arena_floor";
        mesh.receiveShadow = true;
        const ex = sm.explode || [0, 0, 0];
        mesh.userData = {{
          id: sm.id || "",
          scenes: sm.scenes || [],
          explodeGL: new THREE.Vector3(ex[0], ex[2], -ex[1]),
        }};
        rootGroup.add(mesh);
        if (sm.id) st.partsById.set(sm.id, mesh);

        if (buildEdges) {{
          const eGeo = new THREE.EdgesGeometry(geo, 18);
          const eMat = new THREE.LineBasicMaterial({{ color: 0x1e2833, transparent: true, opacity: 0.42 }});
          const lines = new THREE.LineSegments(eGeo, eMat);
          lines.visible = st.wireOn;
          mesh.add(lines);
          st.wireLines.push(lines);
        }}
      }}
      setOrbitSpherical(st.defAzim, st.defElev, st.defDistMul);
    }}

    function resizeIfNeeded() {{
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (w < 2 || h < 2) return false;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const pw = Math.floor(w * dpr), ph = Math.floor(h * dpr);
      if (canvas.width !== pw || canvas.height !== ph) {{
        renderer.setSize(w, h, false);
        orbitCam.aspect = w / h;
        orbitCam.updateProjectionMatrix();
        povCam.aspect = w / h;
        povCam.updateProjectionMatrix();
        return true;
      }}
      return false;
    }}

    controls.addEventListener("change", markDirty);
    canvas.addEventListener("pointerdown", () => {{
      if (activeCam === povCam && st.onUserOrbit) st.onUserOrbit();
    }});
    canvas.addEventListener("dblclick", () => {{
      if (activeCam === povCam && st.onUserOrbit) st.onUserOrbit();
      setOrbitSpherical(st.defAzim, st.defElev, st.defDistMul);
    }});
    window.addEventListener("resize", () => {{ if (resizeIfNeeded()) markDirty(); }});

    function tick() {{
      requestAnimationFrame(tick);
      if (resizeIfNeeded()) st.dirty = true;
      const moved = controls.enabled && controls.update();
      if (st.dirty || moved) {{
        st.dirty = false;
        if (st.onBeforeMainRender) st.onBeforeMainRender();
        renderer.render(scene, activeCam);
      }}
    }}
    requestAnimationFrame(tick);

    return {{
      st, loadPackedParts, disposeGroup, markDirty,
      setOrbitSpherical, useOrbitCamera, usePovCamera,
    }};
  }}

  // -------------------------------------------------------------------------
  // 1. UNIFIED PARAMETRIC HERO STAGE + LIVE EXACT CSG OPTICS ENGINE
  // -------------------------------------------------------------------------
  const SCENE = JSON.parse(document.getElementById("scene-data").textContent || '{{"parts":[]}}');

  // --- Exact 3D Convex Half-Space Clipping & CSG Overlap Engine (CAD Z-up mm) ---
  const SENSOR_MM = [5.76, 3.60];
  const EDGE_MARGIN = 0.05;

  function vDot(a, b) {{ return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]; }}
  function vDist(a, b) {{ return Math.hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2]); }}

  function boxFaces(lo, hi) {{
    const [x, y, z] = lo, [X, Y, Z] = hi;
    const v = [[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]];
    return [[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]].map(ix => ix.map(i => v[i]));
  }}

  function clipFaces(faces, normal, offset) {{
    if (!faces.length) return [];
    const nl = Math.hypot(normal[0], normal[1], normal[2]) || 1;
    const n = [normal[0]/nl, normal[1]/nl, normal[2]/nl];
    let dMax = -Infinity, dMin = Infinity;
    for (const f of faces) {{
      for (const p of f) {{
        const d = vDot(p, n) - offset;
        if (d > dMax) dMax = d;
        if (d < dMin) dMin = d;
      }}
    }}
    if (dMax <= 1e-5) return faces;
    if (dMin >= -1e-5) return [];
    const result = [], cuts = [];
    for (const face of faces) {{
      const out = [];
      const m = face.length;
      for (let i = 0; i < m; i++) {{
        const a = face[i], b = face[(i + 1) % m];
        const da = vDot(a, n) - offset, db = vDot(b, n) - offset;
        if (da <= 1e-5) out.push(a);
        if ((da > 1e-5) !== (db > 1e-5)) {{
          const t = da / (da - db);
          const p = [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t];
          out.push(p);
          cuts.push(p);
        }}
      }}
      const uniq = [];
      for (const p of out) {{
        if (!uniq.length || vDist(p, uniq[uniq.length - 1]) > 1e-4) uniq.push(p);
      }}
      if (uniq.length > 2 && vDist(uniq[0], uniq[uniq.length - 1]) < 1e-4) uniq.pop();
      if (uniq.length >= 3) result.push(uniq);
    }}
    const uniqC = [];
    for (const p of cuts) {{
      if (!uniqC.some(q => vDist(p, q) < 1e-3)) uniqC.push(p);
    }}
    if (uniqC.length >= 3) {{
      const ctr = [0, 0, 0];
      for (const p of uniqC) {{ ctr[0]+=p[0]; ctr[1]+=p[1]; ctr[2]+=p[2]; }}
      ctr[0] /= uniqC.length; ctr[1] /= uniqC.length; ctr[2] /= uniqC.length;
      const u = vNorm(vSub(uniqC[0], ctr));
      const v = vCross(n, u);
      uniqC.sort((p1, p2) => {{
        const d1 = vSub(p1, ctr), d2 = vSub(p2, ctr);
        return Math.atan2(vDot(d1, v), vDot(d1, u)) - Math.atan2(vDot(d2, v), vDot(d2, u));
      }});
      result.push(uniqC);
    }}
    return result;
  }}

  function splitPoly(face, n, offset) {{
    let dMax = -Infinity, dMin = Infinity;
    for (const p of face) {{
      const d = vDot(p, n) - offset;
      if (d > dMax) dMax = d;
      if (d < dMin) dMin = d;
    }}
    if (dMax <= 1e-4) return [null, face];
    if (dMin >= -1e-4) return [face, null];
    const pos = [], neg = [];
    const m = face.length;
    for (let i = 0; i < m; i++) {{
      const a = face[i], b = face[(i + 1) % m];
      const da = vDot(a, n) - offset, db = vDot(b, n) - offset;
      if (da >= -1e-4) pos.push(a);
      if (da <= 1e-4) neg.push(a);
      if ((da > 1e-4 && db < -1e-4) || (da < -1e-4 && db > 1e-4)) {{
        const t = da / (da - db);
        const p = [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t];
        pos.push(p);
        neg.push(p);
      }}
    }}
    const clean = pts => {{
      const u = [];
      for (const p of pts) if (!u.length || vDist(p, u[u.length - 1]) > 1e-3) u.push(p);
      if (u.length > 2 && vDist(u[0], u[u.length - 1]) < 1e-3) u.pop();
      return u.length >= 3 ? u : null;
    }};
    return [clean(pos), clean(neg)];
  }}

  function subtractConvex(faces, planes) {{
    let outside = [];
    let inside = faces.slice();
    for (const [n, off] of planes) {{
      const nextInside = [];
      for (const f of inside) {{
        const [pf, nf] = splitPoly(f, n, off);
        if (pf) outside.push(pf);
        if (nf) nextInside.push(nf);
      }}
      inside = nextInside;
      if (!inside.length) break;
    }}
    return outside;
  }}

  function isBoxWallFace(face, lo, hi) {{
    for (let ax = 0; ax < 3; ax++) {{
      let mn = Infinity, mx = -Infinity;
      for (const p of face) {{ if (p[ax] < mn) mn = p[ax]; if (p[ax] > mx) mx = p[ax]; }}
      if (Math.abs(mn - lo[ax]) < 0.08 && Math.abs(mx - lo[ax]) < 0.08) return true;
      if (Math.abs(mn - hi[ax]) < 0.08 && Math.abs(mx - hi[ax]) < 0.08) return true;
    }}
    return false;
  }}

  function polyVolume(faces) {{
    let vol = 0;
    for (const f of faces) {{
      const p0 = f[0];
      for (let i = 1; i < f.length - 1; i++) {{
        vol += vDot(p0, vCross(f[i], f[i + 1])) / 6.0;
      }}
    }}
    return Math.abs(vol);
  }}

  function facesToFlatPos(faces) {{
    let nTris = 0;
    for (const f of faces) nTris += Math.max(0, f.length - 2);
    const arr = new Float32Array(nTris * 9);
    let o = 0;
    for (const f of faces) {{
      const p0 = f[0];
      for (let i = 1; i < f.length - 1; i++) {{
        const p1 = f[i], p2 = f[i + 1];
        arr[o++]=p0[0]; arr[o++]=p0[1]; arr[o++]=p0[2];
        arr[o++]=p1[0]; arr[o++]=p1[1]; arr[o++]=p1[2];
        arr[o++]=p2[0]; arr[o++]=p2[1]; arr[o++]=p2[2];
      }}
    }}
    return {{ pos: arr, n: nTris }};
  }}

  function camPlanes(cam, focalMm) {{
    const {{ right: r, up: u, fwd: f }} = camBasisCAD(cam.pos, cam.tgt, cam.roll || 0);
    const p = cam.pos;
    const rh = (SENSOR_MM[0] / (2.0 * focalMm)) * (1.0 - 2.0 * EDGE_MARGIN);
    const rv = (SENSOR_MM[1] / (2.0 * focalMm)) * (1.0 - 2.0 * EDGE_MARGIN);
    const nearMm = 60.0, farMm = 2600.0;
    const raw = [
      [vSub(r, vScale(f, rh)), 0],
      [vSub(vScale(r, -1), vScale(f, rh)), 0],
      [vSub(u, vScale(f, rv)), 0],
      [vSub(vScale(u, -1), vScale(f, rv)), 0],
      [vScale(f, -1), -nearMm],
      [f, farMm],
    ];
    return raw.map(([n, d]) => {{
      const l = Math.hypot(n[0], n[1], n[2]) || 1;
      return [[n[0]/l, n[1]/l, n[2]/l], (vDot(n, p) + d) / l];
    }});
  }}

  function combinations(n, k) {{
    const out = [];
    function rec(start, cur) {{
      if (cur.length === k) {{ out.push(cur.slice()); return; }}
      for (let i = start; i <= n - (k - cur.length); i++) {{
        cur.push(i); rec(i + 1, cur); cur.pop();
      }}
    }}
    rec(0, []);
    return out;
  }}

  function exactKOverlapFaces(cPlanes, k, lo, hi) {{
    const subs = combinations(cPlanes.length, k);
    const subPlanes = [], subPolys = [];
    for (const sub of subs) {{
      let f = boxFaces(lo, hi);
      const pls = [];
      for (const ci of sub) {{
        for (const pl of cPlanes[ci]) {{ pls.push(pl); f = clipFaces(f, pl[0], pl[1]); }}
      }}
      subPlanes.push(pls);
      subPolys.push(f);
    }}
    const shell = [];
    for (let si = 0; si < subs.length; si++) {{
      const faces = subPolys[si];
      if (!faces.length) continue;
      const sub = subs[si];
      const others = [];
      for (let ci = 0; ci < cPlanes.length; ci++) if (!sub.includes(ci)) others.push(ci);
      for (const face of faces) {{
        let pieces = [face];
        if (isBoxWallFace(face, lo, hi)) {{
          for (let pi = 0; pi < si; pi++) {{
            if (!subPolys[pi].length) continue;
            pieces = subtractConvex(pieces, subPlanes[pi]);
            if (!pieces.length) break;
          }}
        }} else {{
          for (const oc of others) {{
            pieces = subtractConvex(pieces, cPlanes[oc]);
            if (!pieces.length) break;
          }}
        }}
        for (const pc of pieces) shell.push(pc);
      }}
    }}
    return shell;
  }}

  function evalCoverageFast(cams, focalMm, W, lowH) {{
    const rh = (SENSOR_MM[0] / (2.0 * focalMm)) * (1.0 - 2.0 * EDGE_MARGIN);
    const rv = (SENSOR_MM[1] / (2.0 * focalMm)) * (1.0 - 2.0 * EDGE_MARGIN);
    const pre = cams.map(c => ({{ pos: c.pos, ...camBasisCAD(c.pos, c.tgt, c.roll || 0) }}));
    const countVis = (x, y, z) => {{
      let cnt = 0;
      for (let i = 0; i < pre.length; i++) {{
        const c = pre[i];
        const dx = x - c.pos[0], dy = y - c.pos[1], dz = z - c.pos[2];
        const cz = dx*c.fwd[0] + dy*c.fwd[1] + dz*c.fwd[2];
        if (cz < 60.0 || cz > 2600.0) continue;
        const cx = dx*c.right[0] + dy*c.right[1] + dz*c.right[2];
        if (Math.abs(cx) > cz * rh) continue;
        const cy = dx*c.up[0] + dy*c.up[1] + dz*c.up[2];
        if (Math.abs(cy) <= cz * rv) cnt++;
      }}
      return cnt;
    }};
    // Floor grid (26 x 26)
    const nf = 26, sf = W / nf;
    const fc = [0, 0, 0, 0, 0, 0];
    for (let ix = 0; ix < nf; ix++) {{
      const x = 20 + (ix + 0.5) * sf;
      for (let iy = 0; iy < nf; iy++) {{
        const y = 20 + (iy + 0.5) * sf;
        const v = countVis(x, y, 20.0);
        for (let k = 2; k <= v; k++) fc[k]++;
      }}
    }}
    const totF = nf * nf;
    // Lower volume grid (16 x 16 x 8)
    const nv = 16, nz = 8, sv = W / nv, sz = lowH / nz;
    const vc = [0, 0, 0, 0, 0, 0];
    for (let ix = 0; ix < nv; ix++) {{
      const x = 20 + (ix + 0.5) * sv;
      for (let iy = 0; iy < nv; iy++) {{
        const y = 20 + (iy + 0.5) * sv;
        for (let iz = 0; iz < nz; iz++) {{
          const z = 20 + (iz + 0.5) * sz;
          const v = countVis(x, y, z);
          for (let k = 2; k <= v; k++) vc[k]++;
        }}
      }}
    }}
    const totV = nv * nv * nz;
    const flr = {{}}, low = {{}};
    for (let k = 2; k <= 5; k++) {{
      flr[String(k)] = (fc[k] / totF) * 100.0;
      low[String(k)] = (vc[k] / totV) * 100.0;
    }}
    return {{ flr, low }};
  }}

  function rayExitArenaBox(origin, dir, W, H) {{
    let tmin = -Infinity, tmax = Infinity;
    const hi = [20.0 + W, 20.0 + W, 20.0 + H];
    for (let k = 0; k < 3; k++) {{
      if (Math.abs(dir[k]) < 1e-6) continue;
      let t1 = (20.0 - origin[k]) / dir[k];
      let t2 = (hi[k] - origin[k]) / dir[k];
      if (t1 > t2) {{ const tmp = t1; t1 = t2; t2 = tmp; }}
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
    }}
    const maxD = Math.max(W, H);
    return (tmax > 10 && tmax >= tmin) ? Math.min(tmax, maxD * 1.9) : maxD * 0.55;
  }}

  function makeCameraPyramidRibsBox(cam, hfovDeg, vfovDeg, W, H) {{
    const {{ right, up, fwd }} = camBasisCAD(cam.pos, cam.tgt, cam.roll || 0);
    const th = Math.tan(hfovDeg * Math.PI / 360.0);
    const tv = Math.tan(vfovDeg * Math.PI / 360.0);
    const signs = [[-1,-1], [1,-1], [1,1], [-1,1]];
    const nearCorners = [], segs = [];
    for (const [sx, sy] of signs) {{
      const dir = vNorm(vAdd(fwd, vAdd(vScale(right, sx * th), vScale(up, sy * tv))));
      const tEnd = rayExitArenaBox(cam.pos, dir, W, H);
      const pEnd = vAdd(cam.pos, vScale(dir, tEnd));
      nearCorners.push(vAdd(cam.pos, vScale(dir, Math.min(82.0, tEnd * 0.45))));
      segs.push([...cam.pos, ...pEnd]);
    }}
    for (let i = 0; i < 4; i++) segs.push([...nearCorners[i], ...nearCorners[(i + 1) % 4]]);
    return segs;
  }}

  // --- Parametric Live State (Midrails R061 only; independent Width & Height with Lock) ---
  const showAnimals = new Set(["mouse"]);
  let showRays = true;
  let showLights = false;
  let showCables = false;
  let optFocal = 2.8;
  let boxWidthMm = 500.0;
  let boxHeightMm = 500.0;
  let sizeLocked = true;
  let midrailZ = 300.0;
  let autoPitch = true;
  let manualPitchDeg = 16.0;
  let optOverlap = "ov5";
  let activePov = "orbit";
  let heroExplode = 0.0;
  let feedsDirty = true;
  let multiviewDirty = true;
  const activeFrustums = new Set();

  const OV_META = {{
    ov2:  {{ label: "≥2-Cam Overlap", k: "2", fill: 0x764cad, edge: 0x4b297a, hex: "#6a429e", alpha: 0.22 }},
    ov3:  {{ label: "≥3-Cam Overlap", k: "3", fill: 0xc77a18, edge: 0x8a4c08, hex: "#b86b0d", alpha: 0.25 }},
    ov4:  {{ label: "≥4-Cam Overlap", k: "4", fill: 0x1c6eb8, edge: 0x0f427a, hex: "#1b68ab", alpha: 0.27 }},
    ov5:  {{ label: "5-Cam Overlap",  k: "5", fill: 0x108f64, edge: 0x085c3d, hex: "#14805c", alpha: 0.30 }},
    none: {{ label: "No Overlap",     k: "5", fill: null,     edge: null,     hex: "#14805c", alpha: 0.0 }},
  }};
  const FRUSTUM_HEX = [0xc03221, 0x1b5aa6, 0xb85a00, 0x6a329f, 0x0f6b5b];
  const CAM_CSS_HEX = ["#c03221", "#1b5aa6", "#b85a00", "#6a329f", "#0f6b5b"];
  const POV_SUFFIX = ["_C1_Front", "_C2_Right", "_C3_Back", "_C4_Left", "_Top"];

  function getMidrailBounds(H) {{
    const minZ = 148;
    const maxZ = Math.max(minZ + 20, Math.round(H - 35));
    return {{ minZ, maxZ }};
  }}

  function computeSidePitchAndOrigin(W, zMid) {{
    const C = 20.0 + W * 0.5;
    const zBall = zMid - 66.0;
    const dBall = C - (-99.85);
    const zAimAuto = 47.5 + 14.5 * Math.min(1.0, Math.max(0.0, (zMid - 148.0) / 122.0));
    let pAuto = 0.0;
    for (let it = 0; it < 4; it++) {{
      const zCam = zBall - 34.5 * Math.cos(pAuto) - 36.0 * Math.sin(pAuto);
      const rCam = dBall - (36.0 * Math.cos(pAuto) - 34.5 * Math.sin(pAuto));
      pAuto = Math.max(0.0, Math.min(Math.PI * 0.42, Math.atan2(zCam - zAimAuto, Math.max(30.0, rCam))));
    }}
    const p = autoPitch ? pAuto : Math.max(0.0, Math.min(55.0, manualPitchDeg)) * Math.PI / 180.0;
    const inShift = 36.0 * Math.cos(p) - 34.5 * Math.sin(p);
    const zCam = zBall - 34.5 * Math.cos(p) - 36.0 * Math.sin(p);
    const rCam = dBall - inShift;
    const rayDist = Math.max(80.0, Math.min(
      rCam / Math.max(0.15, Math.cos(p)),
      p > 0.015 ? Math.max(80.0, (zCam - 20.0) / Math.sin(p)) : 9999.0
    ));
    return {{ pitchRad: p, pitchDeg: p * 180.0 / Math.PI, autoPitchDeg: pAuto * 180.0 / Math.PI, zCam, rCam, rayDist, C }};
  }}

  function computeLiveCameras() {{
    const W = boxWidthMm, H = boxHeightMm;
    const C = 20.0 + W * 0.5;
    const info = computeSidePitchAndOrigin(W, midrailZ);
    const {{ rCam, zCam, rayDist, pitchRad, pitchDeg }} = info;
    const cp = Math.cos(pitchRad), sp = Math.sin(pitchRad);
    const sideCam = (id, pos, inDir) => {{
      const fx = inDir[0]*cp, fy = inDir[1]*cp, fz = -sp;
      const ux = inDir[0]*sp, uy = inDir[1]*sp, uz = cp;
      return {{
        id,
        pos,
        tgt: [pos[0] + fx * rayDist, pos[1] + fy * rayDist, pos[2] + fz * rayDist],
        roll: 0,
        usb: [pos[0] - 9.75*ux - 53.2*fx, pos[1] - 9.75*uy - 53.2*fy, pos[2] - 9.75*uz - 53.2*fz],
        dir: [-fx, -fy, -fz],
      }};
    }};
    const p1 = [C, C - rCam, zCam];
    const p2 = [C + rCam, C, zCam];
    const p3 = [C, C + rCam, zCam];
    const p4 = [C - rCam, C, zCam];
    const topPos = [C, C, H + 103.85];
    const topUsb = [C + 9.75, C, H + 157.05];
    return {{
      pitchDeg, pitchRad, C,
      cameras: [
        sideCam("Camera 1", p1, [0, 1]),
        sideCam("Camera 2", p2, [-1, 0]),
        sideCam("Camera 3", p3, [0, -1]),
        sideCam("Camera 4", p4, [1, 0]),
        {{ id: "Top Camera", pos: topPos, tgt: [C, C, 20.0], roll: 0, usb: topUsb, dir: [0, 0, 1] }},
      ],
    }};
  }}

  function setPovMode(val) {{
    activePov = val;
    document.querySelectorAll("#hero-camgrid .cam-feed-card").forEach(c => c.classList.toggle("active", c.dataset.feed === val));
    applyParametricFrame();
    scheduleOpticsRefresh();
  }}

  function paintRange(el) {{
    if (!el) return;
    const mn = parseFloat(el.min) || 0, mx = parseFloat(el.max) || 100, v = parseFloat(el.value) || 0;
    const pct = mx > mn ? ((v - mn) / (mx - mn)) * 100 : 0;
    el.style.setProperty("--pct", `${{Math.max(0, Math.min(100, pct)).toFixed(2)}}%`);
  }}
  function paintAllRanges() {{
    document.querySelectorAll("input[type='range'].cad-range").forEach(paintRange);
  }}
  let camsDrawerOpen = false;

  const hero = createStudioStage(document.getElementById("hero-canvas"), {{
    azim: 60, elev: 18, distMul: 2.85,
    onUserOrbit: () => setPovMode("orbit"),
  }});

  const assemblyRoot = new THREE.Group();
  const floorGroup = new THREE.Group();
  const axesGroup = new THREE.Group();
  const animalGroup = new THREE.Group();
  const cableGroup = new THREE.Group();
  const opticsGroup = new THREE.Group();
  if (hero) {{
    hero.st.scene.add(assemblyRoot);
    assemblyRoot.add(floorGroup);
    assemblyRoot.add(axesGroup);
    assemblyRoot.add(animalGroup);
    assemblyRoot.add(cableGroup);
    assemblyRoot.add(opticsGroup);
  }}

  // --- High-Contrast Matte Calibration Floor Mat (dot grid + concentric rings + bullseye crosshairs) ---
  let floorMesh = null;
  let lastFloorL = -1;
  function makeFloorTexture(L) {{
    const S = 1024;
    const cv = document.createElement("canvas");
    cv.width = S; cv.height = S;
    const ctx = cv.getContext("2d");
    const plateMm = Math.max(100, L - 4);
    const ppm = S / plateMm;
    const cx = S * 0.5, cy = S * 0.5;

    // Matte lab-slate surface so calibration markings stay dark & legible under studio lighting
    ctx.fillStyle = "#c4cedb";
    ctx.fillRect(0, 0, S, S);

    const pad = 14;
    ctx.strokeStyle = "#1e293b";
    ctx.lineWidth = 6;
    ctx.strokeRect(pad, pad, S - 2*pad, S - 2*pad);

    // Bold 50 mm grid lines
    const stepMm = 50.0;
    const nHalf = Math.floor(plateMm / (2 * stepMm));
    ctx.strokeStyle = "#64748b";
    ctx.lineWidth = 2.5;
    for (let i = -nHalf; i <= nHalf; i++) {{
      const x = cx + i * stepMm * ppm;
      ctx.beginPath(); ctx.moveTo(x, pad); ctx.lineTo(x, S - pad); ctx.stroke();
      const y = cy + i * stepMm * ppm;
      ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(S - pad, y); ctx.stroke();
    }}

    // High-contrast concentric circular target rings every 50 mm radius
    for (let rMm = 50; rMm < plateMm * 0.47; rMm += 50) {{
      const rPx = rMm * ppm;
      ctx.strokeStyle = (rMm === 100) ? "#0f766e" : "#1e293b";
      ctx.lineWidth = (rMm === 100) ? 5 : 3.5;
      ctx.beginPath(); ctx.arc(cx, cy, rPx, 0, Math.PI * 2); ctx.stroke();
    }}

    // Bold near-black crosshairs
    ctx.strokeStyle = "#0f172a";
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(pad, cy); ctx.lineTo(S - pad, cy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, pad); ctx.lineTo(cx, S - pad); ctx.stroke();

    // 25 mm / 50 mm tick marks along crosshairs
    const nSub = Math.floor(plateMm / 50.0);
    ctx.strokeStyle = "#0f172a";
    ctx.lineWidth = 3.5;
    for (let k = -nSub; k <= nSub; k++) {{
      if (k === 0) continue;
      const d = k * 25.0 * ppm;
      const tk = (k % 2 === 0) ? 13 : 7;
      ctx.beginPath(); ctx.moveTo(cx + d, cy - tk); ctx.lineTo(cx + d, cy + tk); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx - tk, cy + d); ctx.lineTo(cx + tk, cy + d); ctx.stroke();
    }}

    // High-contrast dot grid (major 50 mm near-black, minor 25 mm dark slate)
    for (let ix = -nSub; ix <= nSub; ix++) {{
      for (let iy = -nSub; iy <= nSub; iy++) {{
        const x = cx + ix * 25.0 * ppm;
        const y = cy + iy * 25.0 * ppm;
        if (x < pad + 4 || x > S - pad - 4 || y < pad + 4 || y > S - pad - 4) continue;
        const major = (ix % 2 === 0 && iy % 2 === 0);
        ctx.fillStyle = major ? "#0f172a" : "#334155";
        ctx.beginPath(); ctx.arc(x, y, major ? 6.5 : 3.6, 0, Math.PI * 2); ctx.fill();
      }}
    }}

    // Bold teal bullseye center target reticle
    ctx.strokeStyle = "#0f766e";
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(cx, cy, 20 * ppm, 0, Math.PI * 2); ctx.stroke();
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(cx, cy, 10 * ppm, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = "#0f766e";
    ctx.beginPath(); ctx.arc(cx, cy, 6.5, 0, Math.PI * 2); ctx.fill();

    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return tex;
  }}

  function makeCalibrationMatMesh(L) {{
    const sideMat = new THREE.MeshStandardMaterial({{ color: 0x334155, roughness: 0.86, metalness: 0.04, envMapIntensity: 0.22 }});
    const topMat = new THREE.MeshStandardMaterial({{
      map: makeFloorTexture(L),
      roughness: 0.96,
      metalness: 0.0,
      envMapIntensity: 0.14,
    }});
    const geo = new THREE.BoxGeometry(1, 3.0, 1);
    const mesh = new THREE.Mesh(geo, [sideMat, sideMat, topMat, sideMat, sideMat, sideMat]);
    mesh.receiveShadow = true;
    mesh.castShadow = false;
    return mesh;
  }}

  function ensureCalibrationFloor(L) {{
    const C = 20.0 + L * 0.5;
    const plate = Math.max(100, L - 4);
    if (!floorMesh) {{
      floorMesh = makeCalibrationMatMesh(L);
      floorGroup.add(floorMesh);
      lastFloorL = L;
    }} else if (Math.abs(L - lastFloorL) > 1.0) {{
      const topMat = floorMesh.material[2];
      if (topMat && topMat.map) topMat.map.dispose();
      if (topMat) {{
        topMat.map = makeFloorTexture(L);
        topMat.needsUpdate = true;
      }}
      lastFloorL = L;
    }}
    floorMesh.scale.set(plate, 1, plate);
    // 3 mm thick mat: top sits at CAD Z = 19.2 mm (0.8 mm below Z = 20.0 optical floor -> zero z-fighting!)
    floorMesh.position.set(C, 17.7, -C);
  }}

  // --- 3D RGB XYZ Coordinate Axis Arrows at Arena Center ---
  function makeAxisLabelSprite(ch, colorHex) {{
    const cv = document.createElement("canvas");
    cv.width = 64; cv.height = 64;
    const ctx = cv.getContext("2d");
    ctx.font = "bold 42px Consolas, monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = colorHex;
    ctx.fillText(ch, 32, 34);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    const spr = new THREE.Sprite(new THREE.SpriteMaterial({{ map: tex, transparent: true, depthTest: false }}));
    spr.scale.set(16, 16, 1);
    spr.renderOrder = 5;
    return spr;
  }}

  function buildCenterXYZAxes() {{
    const len = 54.0, hHead = 12.0, rShaft = 1.65, rHead = 4.2, shaft = len - hHead;
    // CAD +X -> GL +X (Red), CAD +Y -> GL -Z (Green), CAD +Z -> GL +Y (Blue)
    const specs = [
      {{ lbl: "X", col: 0xdc2626, hex: "#dc2626", dir: new THREE.Vector3(1, 0, 0) }},
      {{ lbl: "Y", col: 0x16a34a, hex: "#16a34a", dir: new THREE.Vector3(0, 0, -1) }},
      {{ lbl: "Z", col: 0x2563eb, hex: "#2563eb", dir: new THREE.Vector3(0, 1, 0) }},
    ];
    const upY = new THREE.Vector3(0, 1, 0);
    for (const sp of specs) {{
      const mat = new THREE.MeshStandardMaterial({{ color: sp.col, roughness: 0.35, metalness: 0.08 }});
      const q = new THREE.Quaternion().setFromUnitVectors(upY, sp.dir);
      const sMesh = new THREE.Mesh(new THREE.CylinderGeometry(rShaft, rShaft, shaft, 12), mat);
      sMesh.quaternion.copy(q);
      sMesh.position.copy(sp.dir).multiplyScalar(shaft * 0.5);
      axesGroup.add(sMesh);

      const cMesh = new THREE.Mesh(new THREE.ConeGeometry(rHead, hHead, 12), mat);
      cMesh.quaternion.copy(q);
      cMesh.position.copy(sp.dir).multiplyScalar(shaft + hHead * 0.5);
      axesGroup.add(cMesh);

      const spr = makeAxisLabelSprite(sp.lbl, sp.hex);
      spr.position.copy(sp.dir).multiplyScalar(len + 10.0);
      axesGroup.add(spr);
    }}
    const origDot = new THREE.Mesh(
      new THREE.SphereGeometry(3.2, 12, 12),
      new THREE.MeshStandardMaterial({{ color: 0x1e293b, roughness: 0.4 }})
    );
    axesGroup.add(origDot);
  }}
  if (hero) buildCenterXYZAxes();

  // --- Real Scale Animals (Mouse & Rat from operator STLs) with Auto-Centered Lineup ---
  const animalMeshes = {{}};
  function decodeAnimalSTL(aRec) {{
    const binP = atob(aRec.pos_b64);
    const bytesP = new Uint8Array(binP.length);
    for (let i = 0; i < binP.length; i++) bytesP[i] = binP.charCodeAt(i);
    const posCAD = new Float32Array(bytesP.buffer);
    const glPos = new Float32Array(posCAD.length);
    for (let i = 0; i < posCAD.length; i += 3) {{
      glPos[i]   =  posCAD[i];
      glPos[i+1] =  posCAD[i+2];
      glPos[i+2] = -posCAD[i+1];
    }}
    const binI = atob(aRec.idx_b64);
    const bytesI = new Uint8Array(binI.length);
    for (let i = 0; i < binI.length; i++) bytesI[i] = binI.charCodeAt(i);
    const idxArr = aRec.idx_type === "u32" ? new Uint32Array(bytesI.buffer) : new Uint16Array(bytesI.buffer);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(glPos, 3));
    geo.setIndex(new THREE.BufferAttribute(idxArr, 1));
    geo.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({{
      color: new THREE.Color(aRec.color || "#7a6f64"),
      roughness: aRec.roughness ?? 0.68,
      metalness: 0.02,
    }});
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData = {{ widthMm: aRec.width_mm || 40 }};
    return mesh;
  }}

  if (hero && SCENE.animals) {{
    for (const key of ["mouse", "rat"]) {{
      if (SCENE.animals[key]) {{
        const m = decodeAnimalSTL(SCENE.animals[key]);
        animalMeshes[key] = m;
        animalGroup.add(m);
      }}
    }}
  }}

  function layoutAnimals() {{
    const C = 20.0 + boxWidthMm * 0.5;
    const order = ["mouse", "rat"].filter(k => showAnimals.has(k) && animalMeshes[k]);
    const gap = 38.0;
    let totalW = 0;
    for (let i = 0; i < order.length; i++) {{
      totalW += animalMeshes[order[i]].userData.widthMm;
      if (i > 0) totalW += gap;
    }}
    let curX = C - totalW * 0.5;
    for (const key of ["mouse", "rat"]) {{
      const m = animalMeshes[key];
      if (!m) continue;
      if (showAnimals.has(key)) {{
        m.visible = true;
        const w = m.userData.widthMm;
        const x = curX + w * 0.5;
        m.position.set(x, 20.0, -C);
        curX += w + gap;
      }} else {{
        m.visible = false;
      }}
    }}
  }}

  // --- Parametric Hardware Loading (CAD raw coords inside assemblyRoot, ZERO baked offset) ---
  const heroParts = [];
  async function loadParametricHeroParts() {{
    if (!hero || !SCENE.parts.length) return;
    const asmParts = SCENE.parts.filter(p => p.scenes.includes("assembly"));
    for (const sm of asmParts) {{
      const {{ pos }} = await decodePackedCAD(sm);
      const pr = sm.param || {{ type: "rigid", sx: 0, sy: 0, sz: 0, zm: 0 }};
      let pivotCAD = [0, 0, 0];
      if (pr.type === "rail") {{
        if (pr.ax === 0) pivotCAD = [20, 0, 0];
        else if (pr.ax === 1) pivotCAD = [0, 20, 0];
        else pivotCAD = [0, 0, 20];
      }} else if (pr.type === "side_cam") {{
        pivotCAD = pr.ball;
      }}
      const geo = cadArrayToBufferGeo(pos, pivotCAD, !!sm.smooth);
      const mat = makePBRMaterial(sm.id || "", sm.color || [0.5, 0.5, 0.5]);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      const ex = sm.explode || [0, 0, 0];
      mesh.userData = {{
        id: sm.id || "",
        scenes: sm.scenes || [],
        param: pr,
        pivotGL: new THREE.Vector3(pivotCAD[0], pivotCAD[2], -pivotCAD[1]),
        explodeGL: new THREE.Vector3(ex[0], ex[2], -ex[1]),
        axisGL: pr.axis ? new THREE.Vector3(pr.axis[0], pr.axis[2], -pr.axis[1]).normalize() : null,
      }};
      assemblyRoot.add(mesh);
      heroParts.push(mesh);
    }}
    updateHeroStageFraming(true);
    applyParametricFrame();
    refreshOpticsNow();
  }}

  function updateHeroStageFraming(resetCam) {{
    if (!hero) return;
    const W = boxWidthMm, H = boxHeightMm;
    const CX = 20.0 + W * 0.5;
    const CZ = 20.0 + H * 0.5;
    const maxDim = Math.max(W, H);
    hero.st.centerCAD = [CX, CX, CZ + 28.0];
    hero.st.radius = Math.max(295.0, maxDim * 0.90 + 125.0);
    const sExt = hero.st.radius * 1.48;
    const key = hero.st.keyLight;
    key.shadow.camera.left = -sExt;
    key.shadow.camera.right = sExt;
    key.shadow.camera.top = sExt;
    key.shadow.camera.bottom = -sExt;
    key.shadow.camera.near = 10;
    key.shadow.camera.far = hero.st.radius * 12;
    key.shadow.camera.updateProjectionMatrix();
    key.position.set(hero.st.radius * 1.6, hero.st.radius * 2.4, hero.st.radius * 1.9);
    hero.st.shadowPlane.position.y = -(CZ + 28.0) - 0.8;
    assemblyRoot.position.set(-CX, -(CZ + 28.0), CX);
    if (resetCam) hero.setOrbitSpherical(hero.st.defAzim, hero.st.defElev, hero.st.defDistMul);
  }}

  // --- Dynamic Procedural USB Cables + Unified Corner Trunk Bundle (updates with W, H, Z_mid!) ---
  function rebuildProceduralCables(camData) {{
    hero.disposeGroup(cableGroup);
    if (!showCables) return;
    const W = boxWidthMm, H = boxHeightMm;
    const CX = 20.0 + W * 0.5;
    const zClip = midrailZ - 20.0;
    const xBar = CX - 103.0;
    const yBack = W + 30.0;
    const zPostLo = 20.0 + 0.26 * H;
    const zPostHi = 20.0 + 0.74 * H;
    const zTop = H + 30.0;
    const zTrunkTop = Math.min(zPostLo, zClip);

    const usbMat = new THREE.MeshStandardMaterial({{ color: 0x20252e, roughness: 0.54, metalness: 0.08 }});
    const trunkMat = new THREE.MeshStandardMaterial({{ color: 0x13171d, roughness: 0.66, metalness: 0.06 }});
    const addCable = (ptsCAD, rad, mat) => {{
      const vecs = ptsCAD.map(p => new THREE.Vector3(p[0], p[2], -p[1]));
      const curve = new THREE.CatmullRomCurve3(vecs, false, "catmullrom", 0.28);
      const geo = new THREE.TubeGeometry(curve, Math.max(24, ptsCAD.length * 10), rad, 10, false);
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = true;
      cableGroup.add(m);
    }};

    const cams = camData.cameras;
    const p1 = cams[0].usb, d1 = cams[0].dir;
    addCable([
      p1, [p1[0]+d1[0]*24, p1[1]+d1[1]*24, p1[2]+d1[2]*24],
      [20 + 0.39*W, -34, zClip], [20 + 0.27*W, 10, zClip],
      [-14, 10, zClip], [-14, yBack, zClip], [-14, yBack, zTrunkTop],
    ], 2.0, usbMat);

    const p2 = cams[1].usb, d2 = cams[1].dir;
    addCable([
      p2, [p2[0]+d2[0]*24, p2[1]+d2[1]*24, p2[2]+d2[2]*24],
      [W + 85, 20 + 0.63*W, zClip], [W + 30, 20 + 0.73*W, zClip],
      [W + 30, yBack + 24, zClip], [10, yBack + 24, zClip], [-10, yBack + 4, zClip - 8], [-10, yBack + 4, zTrunkTop],
    ], 2.0, usbMat);

    const p3 = cams[2].usb, d3 = cams[2].dir;
    addCable([
      p3, [p3[0]+d3[0]*24, p3[1]+d3[1]*24, p3[2]+d3[2]*24],
      [20 + 0.39*W, yBack + 45, zClip], [20 + 0.27*W, yBack, zClip],
      [-8, yBack, zClip], [-8, yBack, zTrunkTop],
    ], 2.0, usbMat);

    const p4 = cams[3].usb, d4 = cams[3].dir;
    addCable([
      p4, [p4[0]+d4[0]*24, p4[1]+d4[1]*24, p4[2]+d4[2]*24],
      [-45, 20 + 0.63*W, zClip], [10, 20 + 0.73*W, zClip],
      [-10, yBack - 4, zClip - 4], [-10, yBack - 4, zTrunkTop],
    ], 2.0, usbMat);

    const p5 = cams[4].usb || [CX + 9.75, CX, zTop + 127];
    addCable([
      p5, [p5[0], p5[1], p5[2] + 18], [xBar - 20, CX, p5[2] + 22],
      [xBar - 20, CX, zTop + 30], [xBar - 20, 20 + 0.75*W, zTop],
      [xBar - 20, yBack + 20, zTop], [-10, yBack + 20, zTop],
      [-10, yBack, zPostHi], [-10, yBack, zTrunkTop],
    ], 2.0, usbMat);

    addCable([
      [-10, yBack, zTrunkTop + 6],
      [-10, yBack, 24],
      [-55, yBack + 45, 10],
      [-155, yBack + 135, 10],
    ], 5.6, trunkMat);

    for (const frac of [0.95, 0.58, 0.26]) {{
      const cz = Math.max(24, zTrunkTop * frac);
      const ring = new THREE.Mesh(new THREE.CylinderGeometry(6.8, 6.8, 5.0, 14), trunkMat);
      ring.position.set(-10, cz, -yBack);
      cableGroup.add(ring);
    }}
  }}

  function applyParametricFrame() {{
    if (!hero) return;
    const W = boxWidthMm, H = boxHeightMm;
    const dW = W - 500.0, dH = H - 500.0;
    const dZ = midrailZ - 270.0;
    const sW = W / 500.0, sH = H / 500.0;
    const CX = 20.0 + W * 0.5;
    const CZ = 20.0 + H * 0.5;
    const inPov = activePov !== "orbit";
    const povSfx = inPov ? POV_SUFFIX[Number(activePov)] : null;
    const sideInfo = computeSidePitchAndOrigin(W, midrailZ);
    const deltaPitchRad = (sideInfo.pitchDeg - 16.0) * Math.PI / 180.0;

    assemblyRoot.position.set(-CX, -(CZ + 28.0), CX);
    hero.st.shadowPlane.position.y = -(CZ + 28.0) - 0.8;

    for (const mesh of heroParts) {{
      const ud = mesh.userData;
      const id = ud.id;
      const pr = ud.param;
      const isOwnPovCam = povSfx && id.endsWith(povSfx) && (id.startsWith("cam_") || id.startsWith("ballhead_"));
      const isLightPart = !!pr.isLight || id.startsWith("vl49_") || id.startsWith("r053_");

      if (isLightPart) mesh.visible = showLights;
      else if (isOwnPovCam) mesh.visible = false;
      else mesh.visible = true;

      const ox = pr.sx * dW;
      const oy = pr.sy * dW;
      const oz = pr.zm ? dZ : (pr.sz * dH);

      mesh.position.set(
        ud.pivotGL.x + ox + ud.explodeGL.x * heroExplode,
        ud.pivotGL.y + oz + ud.explodeGL.y * heroExplode,
        ud.pivotGL.z - oy + ud.explodeGL.z * heroExplode
      );

      if (pr.type === "rail") {{
        if (pr.ax === 0) mesh.scale.set(sW, 1, 1);
        else if (pr.ax === 1) mesh.scale.set(1, 1, sW);
        else mesh.scale.set(1, sH, 1);
      }} else if (pr.type === "side_cam" && ud.axisGL) {{
        mesh.quaternion.setFromAxisAngle(ud.axisGL, -deltaPitchRad);
      }}
    }}

    ensureCalibrationFloor(W);
    axesGroup.position.set(CX, 20.4, -CX);
    layoutAnimals();

    const sizeSum = document.getElementById("box-size-summary");
    if (sizeSum) {{
      sizeSum.textContent = Math.abs(W - H) < 1
        ? `${{(W / 1000).toFixed(2)}} m`
        : `${{(W / 1000).toFixed(2)}} × ${{(H / 1000).toFixed(2)}} m`;
    }}
    const wr = document.getElementById("box-width-readout");
    if (wr) wr.textContent = `${{(W / 1000).toFixed(2)}} m`;
    const hr = document.getElementById("box-height-readout");
    if (hr) hr.textContent = `${{(H / 1000).toFixed(2)}} m`;
    const pitchTxt = sideInfo.pitchDeg < 0.3 ? "0° level" : `${{sideInfo.pitchDeg.toFixed(1)}}°`;
    document.getElementById("midrail-readout").textContent = `${{Math.round(midrailZ)}} mm`;
    const pr = document.getElementById("pitch-readout");
    if (pr) pr.textContent = pitchTxt;
    const pSl = document.getElementById("pitch-slider");
    if (pSl && autoPitch) {{
      manualPitchDeg = sideInfo.pitchDeg;
      pSl.value = sideInfo.pitchDeg.toFixed(1);
    }}
    paintAllRanges();
    feedsDirty = true;
    multiviewDirty = true;
    hero.markDirty();
  }}

  // --- Multi-Pass Offscreen Renderers (Zero extra WebGL contexts!) ---
  const feedCam = new THREE.PerspectiveCamera(60, 1.6, 12.0, 5000.0);
  const orthoCam = new THREE.OrthographicCamera(-400, 400, 320, -320, 1.0, 12000.0);

  function renderSubViewToCanvas(camObj, targetCanvas, bgColor) {{
    const renderer = hero.st.renderer;
    const dom = renderer.domElement;
    const dpr = renderer.getPixelRatio();
    const cssW = Math.max(1, Math.floor(dom.width / dpr));
    const cssH = Math.max(1, Math.floor(dom.height / dpr));
    if (cssW < 40 || cssH < 40) return false;
    const aspect = targetCanvas.width / targetCanvas.height;
    let vw = Math.min(targetCanvas.width, cssW);
    let vh = Math.floor(vw / aspect);
    if (vh > cssH) {{ vh = cssH; vw = Math.floor(vh * aspect); }}
    if (vw < 16 || vh < 16) return false;

    renderer.setScissorTest(true);
    renderer.setViewport(0, 0, vw, vh);
    renderer.setScissor(0, 0, vw, vh);
    renderer.clear();
    renderer.render(hero.st.scene, camObj);

    const ctx = targetCanvas.getContext("2d");
    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, targetCanvas.width, targetCanvas.height);
    const srcW = Math.round(vw * dpr), srcH = Math.round(vh * dpr);
    ctx.drawImage(dom, 0, dom.height - srcH, srcW, srcH, 0, 0, targetCanvas.width, targetCanvas.height);
    return true;
  }}

  function renderLiveCameraFeeds() {{
    const camData = computeLiveCameras();
    const cams = camData.cameras;
    const fullVfov = 2.0 * Math.atan(SENSOR_MM[1] / (2.0 * optFocal)) * 180.0 / Math.PI;
    const prevOptVis = opticsGroup.visible;
    const prevShadVis = hero.st.shadowPlane.visible;
    const savedVis = heroParts.map(m => m.visible);
    opticsGroup.visible = false;
    hero.st.shadowPlane.visible = false;

    for (const ci of [4, 0, 1, 2, 3]) {{
      const cv = document.getElementById(`feed-${{ci}}`);
      const cam = cams[ci];
      if (!cv || !cam) continue;
      const sfx = POV_SUFFIX[ci];
      for (let i = 0; i < heroParts.length; i++) {{
        const id = heroParts[i].userData.id;
        const isLight = !!heroParts[i].userData.param.isLight || id.startsWith("vl49_") || id.startsWith("r053_");
        const isOwn = id.endsWith(sfx) && (id.startsWith("cam_") || id.startsWith("ballhead_"));
        heroParts[i].visible = isLight ? showLights : !isOwn;
      }}
      const pGL = cadToGLVec(cam.pos, hero.st.centerCAD);
      const tGL = cadToGLVec(cam.tgt, hero.st.centerCAD);
      const {{ up }} = camBasisCAD(cam.pos, cam.tgt, cam.roll || 0);
      feedCam.up.set(up[0], up[2], -up[1]).normalize();
      feedCam.fov = fullVfov;
      feedCam.aspect = 1.6;
      feedCam.near = 14.0;
      feedCam.far = 4500.0;
      feedCam.position.copy(pGL);
      feedCam.lookAt(tGL);
      feedCam.updateProjectionMatrix();
      feedCam.updateMatrixWorld();
      renderSubViewToCanvas(feedCam, cv, "#edf1f6");
    }}

    for (let i = 0; i < heroParts.length; i++) heroParts[i].visible = savedVis[i];
    opticsGroup.visible = prevOptVis;
    hero.st.shadowPlane.visible = prevShadVis;

    const hint = document.getElementById("camgrid-focal-hint");
    if (hint) hint.textContent = `· ${{optFocal.toFixed(1)}} mm`;
    const sub4 = document.getElementById("feed-sub-4");
    if (sub4) sub4.textContent = `Z = ${{Math.round(boxHeightMm + 104)}} mm`;
  }}

  // --- Live Scale-Linked Fig. 2 Orthographic Multiview Envelope + LARGE Crisp CAD Dimensions ---
  function drawDimH2D(ctx, x0, x1, y, label, tickFromY, color, above) {{
    if (x0 > x1) {{ const t = x0; x0 = x1; x1 = t; }}
    if (tickFromY !== null) {{
      const s = y > tickFromY ? 5 : -5;
      ctx.strokeStyle = "#94a3b8"; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(x0, tickFromY + s); ctx.lineTo(x0, y + s); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, tickFromY + s); ctx.lineTo(x1, y + s); ctx.stroke();
    }}
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x0 + 9, y - 4); ctx.lineTo(x0 + 9, y + 4); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x1 - 9, y - 4); ctx.lineTo(x1 - 9, y + 4); ctx.closePath(); ctx.fill();
    ctx.font = "bold 20px Consolas, monospace";
    const tw = ctx.measureText(label).width;
    const tx = (x0 + x1 - tw) * 0.5;
    const ty = above ? (y - 8) : (y + 21);
    ctx.fillStyle = "#f8f9fa";
    ctx.fillRect(tx - 6, ty - 17, tw + 12, 22);
    ctx.fillStyle = color;
    ctx.fillText(label, tx, ty);
  }}

  function drawDimV2D(ctx, x, y0, y1, label, tickFromX, color, textRight, yOff) {{
    if (y0 > y1) {{ const t = y0; y0 = y1; y1 = t; }}
    if (tickFromX !== null) {{
      const s = x > tickFromX ? 5 : -5;
      ctx.strokeStyle = "#94a3b8"; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(tickFromX + s, y0); ctx.lineTo(x + s, y0); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(tickFromX + s, y1); ctx.lineTo(x + s, y1); ctx.stroke();
    }}
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, y1); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x - 4, y0 + 9); ctx.lineTo(x + 4, y0 + 9); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x, y1); ctx.lineTo(x - 4, y1 - 9); ctx.lineTo(x + 4, y1 - 9); ctx.closePath(); ctx.fill();
    ctx.font = "bold 20px Consolas, monospace";
    const tw = ctx.measureText(label).width;
    const tx = textRight ? (x + 8) : (x - tw - 8);
    const ty = (y0 + y1) * 0.5 + 6 + (yOff || 0);
    ctx.fillStyle = "#f8f9fa";
    ctx.fillRect(tx - 5, ty - 17, tw + 10, 22);
    ctx.fillStyle = color;
    ctx.fillText(label, tx, ty);
  }}

  function renderLiveMultiviewEnvelope() {{
    const cvF = document.getElementById("mv-front");
    const cvS = document.getElementById("mv-side");
    const cvT = document.getElementById("mv-top");
    if (!cvF || !cvS || !cvT) return;

    const W = boxWidthMm, H = boxHeightMm;
    const outerW = W + 40, outerH = H + 40;
    const camSpan = Math.round(W + 303);
    const topMaxZ = H + 158;
    const CX = 20 + W * 0.5, CZ_c = 20 + H * 0.5;
    const centerShift = hero.st.centerCAD; // [CX, CX, CZ_c + 28]

    // Save & force clean engineering state (lights, cables, optics hidden!)
    const prevOptVis = opticsGroup.visible;
    const prevCabVis = cableGroup.visible;
    const prevShadVis = hero.st.shadowPlane.visible;
    const savedVis = heroParts.map(m => m.visible);
    opticsGroup.visible = false;
    cableGroup.visible = false;
    hero.st.shadowPlane.visible = false;
    for (let i = 0; i < heroParts.length; i++) {{
      const id = heroParts[i].userData.id;
      const isLight = !!heroParts[i].userData.param.isLight || id.startsWith("vl49_") || id.startsWith("r053_");
      heroParts[i].visible = !isLight;
    }}

    const proj2D = (cadPt, cv) => {{
      const v = cadToGLVec(cadPt, centerShift).project(orthoCam);
      return [(v.x * 0.5 + 0.5) * cv.width, (-v.y * 0.5 + 0.5) * cv.height];
    }};

    const setupOrthoView = (cv, camPosGL, targetGL, upGL, spanH_mm, spanV_mm) => {{
      const asp = cv.width / cv.height;
      const pad = 1.40;
      const halfH = Math.max(spanV_mm * 0.5, (spanH_mm * 0.5) / asp) * pad;
      const halfW = halfH * asp;
      orthoCam.left = -halfW; orthoCam.right = halfW;
      orthoCam.top = halfH; orthoCam.bottom = -halfH;
      orthoCam.near = 10.0; orthoCam.far = 10000.0;
      orthoCam.up.copy(upGL);
      orthoCam.position.copy(camPosGL);
      orthoCam.lookAt(targetGL);
      orthoCam.updateProjectionMatrix();
      orthoCam.updateMatrixWorld();
      return cv.width / (2.0 * halfW); // px_per_mm
    }};

    const dist = Math.max(W, H) * 3.5 + 1200;
    // Target centered on full envelope (including raised top arm)
    const midEnvZ = topMaxZ * 0.5;
    const tgtGL_elev = cadToGLVec([CX, CX, midEnvZ], centerShift);
    const tgtGL_top  = cadToGLVec([CX, CX, CZ_c], centerShift);

    // 1) A. Front Elevation
    const ppmF = setupOrthoView(
      cvF,
      new THREE.Vector3(tgtGL_elev.x, tgtGL_elev.y, tgtGL_elev.z + dist),
      tgtGL_elev, new THREE.Vector3(0, 1, 0),
      camSpan, topMaxZ
    );
    if (renderSubViewToCanvas(orthoCam, cvF, "#f8f9fa")) {{
      const ctx = cvF.getContext("2d");
      const p00 = proj2D([0, 0, 0], cvF), px1 = proj2D([outerW, 0, 0], cvF);
      const pcl = proj2D([20, 20, 20], cvF), pch = proj2D([20 + W, 20, 20 + H], cvF);
      const pal = proj2D([-131.5, CX, midrailZ], cvF), par = proj2D([W + 171.5, CX, midrailZ], cvF);
      const ptz = proj2D([CX, CX, topMaxZ], cvF);
      drawDimH2D(ctx, p00[0], px1[0], p00[1] + 24, `${{Math.round(outerW)}} mm`, p00[1], "#2c3540", false);
      drawDimH2D(ctx, pal[0], par[0], Math.max(30, ptz[1] - 18), `${{camSpan}} mm`, pal[1], "#c4622d", true);
      drawDimV2D(ctx, pch[0] - 14, pch[1], pcl[1], `${{Math.round(H)}}`, null, "#0f766e", false, -Math.min(36, (pcl[1]-pch[1])*0.22));
      // Crisp 100 mm scale bar bottom-right
      const sbLen = Math.max(34, 100.0 * ppmF);
      const sx1 = cvF.width - 14, sx0 = sx1 - sbLen, sy = cvF.height - 14;
      ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1.2;
      ctx.fillRect(sx0 - 10, sy - 26, sbLen + 20, 32); ctx.strokeRect(sx0 - 10, sy - 26, sbLen + 20, 32);
      ctx.strokeStyle = "#161c24"; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(sx0, sy); ctx.lineTo(sx1, sy);
      ctx.moveTo(sx0, sy - 5); ctx.lineTo(sx0, sy + 2);
      ctx.moveTo(sx1, sy - 5); ctx.lineTo(sx1, sy + 2); ctx.stroke();
      ctx.fillStyle = "#161c24"; ctx.font = "bold 14px Consolas, monospace";
      const slw = ctx.measureText("100 mm").width;
      ctx.fillText("100 mm", (sx0 + sx1 - slw) * 0.5, sy - 9);
    }}

    // 2) B. Side Profile
    setupOrthoView(
      cvS,
      new THREE.Vector3(tgtGL_elev.x + dist, tgtGL_elev.y, tgtGL_elev.z),
      tgtGL_elev, new THREE.Vector3(0, 1, 0),
      camSpan, topMaxZ
    );
    if (renderSubViewToCanvas(orthoCam, cvS, "#f8f9fa")) {{
      const ctx = cvS.getContext("2d");
      const p00 = proj2D([0, 0, 0], cvS), py1 = proj2D([0, outerW, 0], cvS);
      const pz1 = proj2D([0, outerW, outerH], cvS), pmz = proj2D([0, 0, midrailZ], cvS);
      const pCamL = proj2D([CX, -131.5, midrailZ], cvS);
      drawDimH2D(ctx, p00[0], py1[0], p00[1] + 24, `${{Math.round(outerW)}} mm`, p00[1], "#2c3540", false);
      drawDimV2D(ctx, Math.min(cvS.width - 56, py1[0] + 34), pz1[1], py1[1], `${{Math.round(outerH)}}`, py1[0], "#2c3540", true, -Math.min(36, (py1[1]-pz1[1])*0.22));
      drawDimV2D(ctx, Math.max(56, pCamL[0] - 8), pmz[1], p00[1], `${{Math.round(midrailZ)}}`, p00[0], "#c4622d", false, 0);
    }}

    // 3) C. Top Plan
    setupOrthoView(
      cvT,
      new THREE.Vector3(tgtGL_top.x, tgtGL_top.y + dist, tgtGL_top.z),
      tgtGL_top, new THREE.Vector3(0, 0, -1),
      camSpan, camSpan
    );
    if (renderSubViewToCanvas(orthoCam, cvT, "#f8f9fa")) {{
      const ctx = cvT.getContext("2d");
      const pcl = proj2D([20, 20, 20], cvT), pch = proj2D([20 + W, 20 + W, 20], cvT);
      const pal = proj2D([-131.5, CX, midrailZ], cvT), par = proj2D([W + 171.5, CX, midrailZ], cvT);
      const pbot = proj2D([CX, -131.5, midrailZ], cvT);
      drawDimH2D(ctx, pcl[0], pch[0], (pcl[1] + pch[1]) * 0.5 + 48, `${{Math.round(W)}} × ${{Math.round(W)}}`, null, "#0f766e", true);
      drawDimH2D(ctx, pal[0], par[0], Math.min(cvT.height - 26, pbot[1] + 18), `${{camSpan}} mm`, pal[1], "#c4622d", false);
    }}

    // Restore scene visibility
    for (let i = 0; i < heroParts.length; i++) heroParts[i].visible = savedVis[i];
    opticsGroup.visible = prevOptVis;
    cableGroup.visible = prevCabVis;
    hero.st.shadowPlane.visible = prevShadVis;

    const cap = document.getElementById("fig2-live-caption");
    if (cap) {{
      cap.textContent = `Front (A), side (B), and top (C) orthographic views (${{Math.round(W)}} × ${{Math.round(W)}} × ${{Math.round(H)}} mm clear, ~${{camSpan}} mm span, midrail Z = ${{Math.round(midrailZ)}} mm).`;
    }}
  }}

  if (hero) {{
    hero.st.onBeforeMainRender = () => {{
      const needFeeds = feedsDirty && camsDrawerOpen;
      if (!needFeeds && !multiviewDirty) return;
      const renderer = hero.st.renderer;
      const dom = renderer.domElement;
      const dpr = renderer.getPixelRatio();
      const cssW = Math.floor(dom.width / dpr), cssH = Math.floor(dom.height / dpr);
      if (needFeeds) {{ renderLiveCameraFeeds(); feedsDirty = false; }}
      if (multiviewDirty) {{ renderLiveMultiviewEnvelope(); multiviewDirty = false; }}
      renderer.setScissorTest(false);
      renderer.setViewport(0, 0, cssW, cssH);
      renderer.clear();
    }};
  }}

  function syncFrustumButtons() {{
    document.querySelectorAll("#cam-filter-row .dock-cam-pill").forEach(btn => {{
      const ci = Number(btn.dataset.cam);
      const isOn = activeFrustums.has(ci);
      btn.classList.toggle("on", isOn);
    }});
  }}

  let opticsRafId = 0;
  function scheduleOpticsRefresh() {{
    if (opticsRafId) return;
    opticsRafId = requestAnimationFrame(() => {{
      opticsRafId = 0;
      refreshOpticsNow();
    }});
  }}

  function refreshOpticsNow() {{
    if (!hero) return;
    syncFrustumButtons();
    const W = boxWidthMm, H = boxHeightMm;
    const lo = [20.0, 20.0, 20.0];
    const hi = [20.0 + W, 20.0 + W, 20.0 + H];
    const lowH = Math.round(H * 0.4);
    const camData = computeLiveCameras();
    const cams = camData.cameras;

    rebuildProceduralCables(camData);

    const hfovDeg = 2.0 * Math.atan(SENSOR_MM[0] * (1.0 - 2*EDGE_MARGIN) / (2.0 * optFocal)) * 180.0 / Math.PI;
    const vfovDeg = 2.0 * Math.atan(SENSOR_MM[1] * (1.0 - 2*EDGE_MARGIN) / (2.0 * optFocal)) * 180.0 / Math.PI;

    const ovMeta = OV_META[optOverlap] || OV_META.ov5;
    const partsTag = [];
    if (optOverlap !== "none") partsTag.push(ovMeta.label);
    if (activeFrustums.size === 5) partsTag.push("All 5 Frustums");
    else if (activeFrustums.size > 0) partsTag.push("Frustums: " + [...activeFrustums].sort().map(i => cams[i]?.id).join(", "));
    if (!partsTag.length) partsTag.push("Frame Only");
    const povTag = activePov !== "orbit" ? ` · POV: ${{cams[Number(activePov)]?.id}}` : "";
    const dimTag = Math.abs(W - H) < 1 ? `${{(W/1000).toFixed(2)}} m` : `${{(W/1000).toFixed(2)}} × ${{(H/1000).toFixed(2)}} m`;

    document.getElementById("hero-stage-title").textContent =
      `${{dimTag}} Cube · ${{partsTag.join(" + ")}} · ${{optFocal.toFixed(1)}} mm${{povTag}}`;
    document.getElementById("focal-readout").textContent = `${{optFocal.toFixed(1)}} mm`;
    document.getElementById("hud-fov").textContent = `${{hfovDeg.toFixed(1)}}° × ${{vfovDeg.toFixed(1)}}°`;

    const cPlanes = cams.map(c => camPlanes(c, optFocal));
    const cov = evalCoverageFast(cams, optFocal, W, lowH);

    let f5 = boxFaces(lo, hi);
    for (const pls of cPlanes) for (const pl of pls) f5 = clipFaces(f5, pl[0], pl[1]);
    const f5Low = clipFaces(f5, [0, 0, 1], 20.0 + lowH);
    const exact5LowPct = (polyVolume(f5Low) / (W * W * lowH)) * 100.0;

    const kKey = ovMeta.k;
    const kTag = kKey === "5" ? "=5" : `≥${{kKey}}`;
    const volPct = kKey === "5" ? exact5LowPct : (cov.low[kKey] ?? 0);
    const flrPct = cov.flr[kKey] ?? 0;
    document.getElementById("hud-vol-lbl").textContent = `${{kTag}} · Lower ${{lowH}} mm`;
    document.getElementById("hud-vol").textContent = `${{volPct.toFixed(1)}}%`;
    document.getElementById("hud-vol").style.color = ovMeta.hex;
    const barEl = document.getElementById("hud-vol-bar");
    barEl.style.width = `${{Math.max(2, Math.min(100, volPct))}}%`;
    barEl.style.background = ovMeta.hex;
    document.getElementById("hud-flr-lbl").textContent = `Floor (${{kTag}})`;
    document.getElementById("hud-flr").textContent = `${{flrPct.toFixed(1)}}%`;

    hero.disposeGroup(opticsGroup);
    const og = opticsGroup;
    const zeroCenter = [0, 0, 0];
    const showVols = heroExplode < 0.04;
    const inPov = activePov !== "orbit";

    if (showVols) {{
      if (optOverlap !== "none" && ovMeta.fill !== null) {{
        const kNum = Number(ovMeta.k);
        const faces = kNum === 5 ? f5 : exactKOverlapFaces(cPlanes, kNum, lo, hi);
        const flat = facesToFlatPos(faces);
        if (flat.n > 0) {{
          const creaseSegs = extractCreaseCADSegs(flat.pos, flat.n, 0.992);
          const tubeRad = Math.max(1.1, Math.max(W, H) * 0.0028);
          const tubeGeo = cadArrayToBufferGeo(makeTubeCADPos(creaseSegs, tubeRad), zeroCenter, false);
          const tubeMesh = new THREE.Mesh(tubeGeo, new THREE.MeshStandardMaterial({{ color: ovMeta.edge, roughness: 0.35, metalness: 0.1 }}));
          tubeMesh.renderOrder = 2;
          og.add(tubeMesh);

          const volGeo = cadArrayToBufferGeo(flat.pos, zeroCenter, false);
          const volMat = new THREE.MeshPhysicalMaterial({{
            color: ovMeta.fill,
            transparent: true,
            opacity: ovMeta.alpha,
            roughness: 0.25,
            metalness: 0.02,
            side: THREE.DoubleSide,
            depthWrite: false,
            polygonOffset: true,
            polygonOffsetFactor: -1,
            polygonOffsetUnits: -1,
          }});
          const volMesh = new THREE.Mesh(volGeo, volMat);
          volMesh.renderOrder = 1;
          og.add(volMesh);
        }}
      }}

      if (activeFrustums.size > 0) {{
        const many = activeFrustums.size > 2;
        const withOv = optOverlap !== "none";
        for (const ci of [...activeFrustums].sort()) {{
          if (inPov && Number(activePov) === ci) continue;
          const cam = cams[ci];
          if (!cam) continue;
          let frFaces = boxFaces(lo, hi);
          for (const pl of cPlanes[ci]) frFaces = clipFaces(frFaces, pl[0], pl[1]);
          const flat = facesToFlatPos(frFaces);
          if (!flat.n) continue;
          const hex = FRUSTUM_HEX[ci % FRUSTUM_HEX.length];
          const creaseSegs = extractCreaseCADSegs(flat.pos, flat.n, 0.992);
          const pyRibs = makeCameraPyramidRibsBox(cam, hfovDeg, vfovDeg, W, H);

          const rayMesh = new THREE.Mesh(
            cadArrayToBufferGeo(makeTubeCADPos(pyRibs, many ? 1.55 : 2.15), zeroCenter, false),
            new THREE.MeshStandardMaterial({{ color: hex, roughness: 0.32, metalness: 0.08 }})
          );
          rayMesh.renderOrder = 3;
          og.add(rayMesh);

          const edgeMesh = new THREE.Mesh(
            cadArrayToBufferGeo(makeTubeCADPos(creaseSegs, many ? 1.25 : 1.75), zeroCenter, false),
            new THREE.MeshStandardMaterial({{ color: hex, roughness: 0.32, metalness: 0.08 }})
          );
          edgeMesh.renderOrder = 3;
          og.add(edgeMesh);

          const frVol = new THREE.Mesh(
            cadArrayToBufferGeo(flat.pos, zeroCenter, false),
            new THREE.MeshPhysicalMaterial({{
              color: hex,
              transparent: true,
              opacity: many ? (withOv ? 0.08 : 0.14) : (withOv ? 0.16 : 0.24),
              roughness: 0.30,
              metalness: 0.0,
              side: THREE.DoubleSide,
              depthWrite: false,
              polygonOffset: true,
              polygonOffsetFactor: -2,
              polygonOffsetUnits: -2,
            }})
          );
          frVol.renderOrder = 1;
          og.add(frVol);
        }}
      }}
    }}

    if (showRays && showVols && !inPov && (optOverlap !== "none" || activeFrustums.size > 0)) {{
      const activeCams = activeFrustums.size > 0
        ? [...activeFrustums].map(i => cams[i]).filter(Boolean)
        : cams;
      const raySegs = activeCams.map(c => [...c.pos, ...c.tgt]);
      if (raySegs.length) {{
        const rodMesh = new THREE.Mesh(
          cadArrayToBufferGeo(makeTubeCADPos(raySegs, 1.05), zeroCenter, false),
          new THREE.MeshStandardMaterial({{ color: 0xd65c1f, roughness: 0.38, metalness: 0.1 }})
        );
        rodMesh.renderOrder = 2;
        og.add(rodMesh);
      }}
    }}

    const povOverlay = document.getElementById("pov-overlay");
    if (inPov) {{
      const ci = Number(activePov);
      const cam = cams[ci];
      if (cam) {{
        const fullVfov = 2.0 * Math.atan(SENSOR_MM[1] / (2.0 * optFocal)) * 180.0 / Math.PI;
        hero.usePovCamera(cam.pos, cam.tgt, fullVfov, cam.roll || 0);
        if (povOverlay) {{
          povOverlay.classList.add("active");
          povOverlay.style.setProperty("--pov-col", CAM_CSS_HEX[ci] || "#0f766e");
          document.getElementById("pov-badge").textContent =
            `${{cam.id}} POV · ${{optFocal.toFixed(1)}} mm · ${{hfovDeg.toFixed(1)}}° × ${{vfovDeg.toFixed(1)}}°`;
        }}
      }}
    }} else {{
      if (povOverlay) povOverlay.classList.remove("active");
      hero.useOrbitCamera();
    }}
    feedsDirty = true;
    hero.markDirty();
  }}

  loadParametricHeroParts();

  // --- Event Listeners ---
  document.getElementById("opt-overlap-group").addEventListener("click", e => {{
    const btn = e.target.closest("[data-ov]");
    if (!btn) return;
    optOverlap = btn.dataset.ov;
    document.querySelectorAll("#opt-overlap-group [data-ov]").forEach(b => b.classList.toggle("on-teal", b === btn));
    scheduleOpticsRefresh();
  }});

  document.getElementById("cam-filter-row").addEventListener("click", e => {{
    const btn = e.target.closest(".dock-cam-pill[data-cam]");
    if (!btn) return;
    const ci = Number(btn.dataset.cam);
    if (activeFrustums.has(ci)) activeFrustums.delete(ci);
    else activeFrustums.add(ci);
    scheduleOpticsRefresh();
  }});
  document.getElementById("fr-all-btn").addEventListener("click", () => {{
    for (let i = 0; i < 5; i++) activeFrustums.add(i);
    scheduleOpticsRefresh();
  }});
  document.getElementById("fr-none-btn").addEventListener("click", () => {{
    activeFrustums.clear();
    scheduleOpticsRefresh();
  }});

  // Collapsible Resizable Camera Views Drawer (closed by default, zero height bounce)
  const workbenchEl = document.getElementById("hero-workbench");
  const camDrawerToggle = document.getElementById("cam-drawer-toggle");
  const camDrawerLabel = document.getElementById("cam-drawer-label");
  const camDrawerClose = document.getElementById("cam-drawer-close");
  const camGridEl = document.getElementById("hero-camgrid");
  const splitterEl = document.getElementById("wb-splitter");

  function setCamsDrawerOpen(open) {{
    camsDrawerOpen = !!open;
    if (workbenchEl) workbenchEl.classList.toggle("cams-open", camsDrawerOpen);
    if (camDrawerToggle) {{
      camDrawerToggle.classList.toggle("open", camsDrawerOpen);
      camDrawerToggle.setAttribute("aria-expanded", String(camsDrawerOpen));
    }}
    if (camDrawerLabel) {{
      camDrawerLabel.textContent = camsDrawerOpen ? "Hide Camera Views" : "Show Camera Views";
    }}
    if (camsDrawerOpen) feedsDirty = true;
    requestAnimationFrame(() => {{ if (hero) hero.markDirty(); }});
  }}
  if (camDrawerToggle) camDrawerToggle.addEventListener("click", () => setCamsDrawerOpen(!camsDrawerOpen));
  if (camDrawerClose) camDrawerClose.addEventListener("click", () => setCamsDrawerOpen(false));
  const povExitBtn = document.getElementById("pov-exit-btn");
  if (povExitBtn) povExitBtn.addEventListener("click", () => setPovMode("orbit"));

  if (camGridEl) {{
    camGridEl.addEventListener("click", e => {{
      const card = e.target.closest(".cam-feed-card[data-feed]");
      if (!card) return;
      const f = card.dataset.feed;
      setPovMode(activePov === f ? "orbit" : f);
    }});
  }}

  // Drag-resize splitter between 3D Stage and Camera Views Drawer
  if (splitterEl && camGridEl) {{
    let draggingSplit = false, startX = 0, startW = 340;
    splitterEl.addEventListener("pointerdown", e => {{
      draggingSplit = true;
      startX = e.clientX;
      startW = camGridEl.getBoundingClientRect().width;
      splitterEl.classList.add("dragging");
      splitterEl.setPointerCapture(e.pointerId);
      document.body.style.cursor = "col-resize";
      e.preventDefault();
    }});
    splitterEl.addEventListener("pointermove", e => {{
      if (!draggingSplit) return;
      const dx = startX - e.clientX; // dragging left widens Camera Views drawer
      const maxW = Math.min(580, Math.max(280, (workbenchEl?.clientWidth || 1200) - 620));
      const nextW = Math.max(240, Math.min(maxW, Math.round(startW + dx)));
      camGridEl.style.width = `${{nextW}}px`;
      camGridEl.style.flexBasis = `${{nextW}}px`;
      if (hero) hero.markDirty();
    }});
    const endDrag = () => {{
      if (!draggingSplit) return;
      draggingSplit = false;
      splitterEl.classList.remove("dragging");
      document.body.style.cursor = "";
      if (hero) {{ feedsDirty = true; hero.markDirty(); }}
    }};
    splitterEl.addEventListener("pointerup", endDrag);
    splitterEl.addEventListener("pointercancel", endDrag);
  }}

  // Continuous 2.8–12 mm Focal Length Slider
  const focalSlider = document.getElementById("focal-slider");
  if (focalSlider) {{
    focalSlider.addEventListener("input", () => {{
      optFocal = parseFloat(focalSlider.value);
      document.getElementById("focal-readout").textContent = `${{optFocal.toFixed(1)}} mm`;
      paintRange(focalSlider);
      scheduleOpticsRefresh();
    }});
  }}

  // Clean Locked/Unlocked Enclosure Size Controls (single slider when locked, compact W/H when free)
  const boxUniformSlider = document.getElementById("box-uniform-slider");
  const boxWidthSlider = document.getElementById("box-width-slider");
  const boxHeightSlider = document.getElementById("box-height-slider");
  const whSingleEl = document.getElementById("wh-single");
  const whSplitEl = document.getElementById("wh-split");
  const sizeLockBtn = document.getElementById("size-lock-btn");
  const midrailSlider = document.getElementById("midrail-slider");
  const LOCK_PATH_CLOSED = "M4.5 7V5a3.5 3.5 0 1 1 7 0v2h1a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 12.5 15h-9A1.5 1.5 0 0 1 2 13.5v-5A1.5 1.5 0 0 1 3.5 7h1zm1.5 0h4V5a2 2 0 1 0-4 0v2z";
  const LOCK_PATH_OPEN   = "M11.5 5a2 2 0 1 0-4 0v2h5a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 12.5 15h-9A1.5 1.5 0 0 1 2 13.5v-5A1.5 1.5 0 0 1 3.5 7H6V5a3.5 3.5 0 0 1 7 0h-1.5z";

  function syncSizeLockUI() {{
    if (sizeLockBtn) {{
      sizeLockBtn.classList.toggle("locked", sizeLocked);
      sizeLockBtn.setAttribute("aria-pressed", String(sizeLocked));
      sizeLockBtn.title = sizeLocked ? "Unlock width & height" : "Lock width & height";
    }}
    const ic = document.getElementById("size-lock-icon");
    if (ic) ic.setAttribute("d", sizeLocked ? LOCK_PATH_CLOSED : LOCK_PATH_OPEN);
    if (whSingleEl) whSingleEl.classList.toggle("hidden", !sizeLocked);
    if (whSplitEl) whSplitEl.classList.toggle("hidden", sizeLocked);
    paintAllRanges();
  }}
  function syncMidrailBoundsUI() {{
    const {{ minZ, maxZ }} = getMidrailBounds(boxHeightMm);
    if (midrailSlider) {{
      midrailSlider.min = String(minZ);
      midrailSlider.max = String(maxZ);
      midrailZ = Math.max(minZ, Math.min(maxZ, midrailZ));
      midrailSlider.value = String(Math.round(midrailZ));
      paintRange(midrailSlider);
    }}
  }}
  function applyBoxDimChange(newW, newH) {{
    const prevR = hero.st.radius;
    boxWidthMm = Math.max(250, Math.min(1000, newW));
    boxHeightMm = Math.max(250, Math.min(1000, newH));
    if (boxUniformSlider) boxUniformSlider.value = String(boxWidthMm);
    if (boxWidthSlider) boxWidthSlider.value = String(boxWidthMm);
    if (boxHeightSlider) boxHeightSlider.value = String(boxHeightMm);
    syncMidrailBoundsUI();
    updateHeroStageFraming(false);
    if (activePov === "orbit" && prevR > 10) {{
      const ratio = hero.st.radius / prevR;
      hero.st.orbitCam.position.multiplyScalar(ratio);
      hero.st.controls.update();
    }}
    applyParametricFrame();
    scheduleOpticsRefresh();
  }}

  if (sizeLockBtn) {{
    sizeLockBtn.addEventListener("click", () => {{
      sizeLocked = !sizeLocked;
      syncSizeLockUI();
      if (sizeLocked && Math.abs(boxWidthMm - boxHeightMm) > 1) {{
        applyBoxDimChange(boxWidthMm, boxWidthMm);
      }}
    }});
  }}
  if (boxUniformSlider) {{
    boxUniformSlider.addEventListener("input", () => {{
      const v = parseFloat(boxUniformSlider.value);
      applyBoxDimChange(v, v);
    }});
  }}
  if (boxWidthSlider) {{
    boxWidthSlider.addEventListener("input", () => {{
      const v = parseFloat(boxWidthSlider.value);
      applyBoxDimChange(v, sizeLocked ? v : boxHeightMm);
    }});
  }}
  if (boxHeightSlider) {{
    boxHeightSlider.addEventListener("input", () => {{
      const v = parseFloat(boxHeightSlider.value);
      applyBoxDimChange(sizeLocked ? v : boxWidthMm, v);
    }});
  }}
  if (midrailSlider) {{
    midrailSlider.addEventListener("input", () => {{
      midrailZ = parseFloat(midrailSlider.value);
      applyParametricFrame();
      scheduleOpticsRefresh();
    }});
  }}

  const pitchSlider = document.getElementById("pitch-slider");
  const pitchAutoBtn = document.getElementById("pitch-auto-btn");
  function syncPitchAutoUI() {{
    if (pitchAutoBtn) {{
      pitchAutoBtn.classList.toggle("on", autoPitch);
      pitchAutoBtn.setAttribute("aria-pressed", String(autoPitch));
      pitchAutoBtn.textContent = autoPitch ? "Auto" : "Manual";
    }}
  }}
  if (pitchSlider) {{
    pitchSlider.addEventListener("input", () => {{
      autoPitch = false;
      manualPitchDeg = parseFloat(pitchSlider.value);
      syncPitchAutoUI();
      applyParametricFrame();
      scheduleOpticsRefresh();
    }});
  }}
  if (pitchAutoBtn) {{
    pitchAutoBtn.addEventListener("click", () => {{
      autoPitch = !autoPitch;
      syncPitchAutoUI();
      applyParametricFrame();
      scheduleOpticsRefresh();
    }});
  }}

  document.querySelectorAll("[data-animal]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const a = btn.dataset.animal;
      if (showAnimals.has(a)) showAnimals.delete(a);
      else showAnimals.add(a);
      btn.classList.toggle("on", showAnimals.has(a));
      layoutAnimals();
      feedsDirty = true;
      multiviewDirty = true;
      hero.markDirty();
    }});
  }});

  const raysBtn = document.getElementById("hero-rays-btn");
  if (raysBtn && hero) {{
    raysBtn.addEventListener("click", () => {{
      showRays = !showRays;
      raysBtn.classList.toggle("on", showRays);
      scheduleOpticsRefresh();
    }});
  }}
  const lightsBtn = document.getElementById("hero-lights-btn");
  if (lightsBtn && hero) {{
    lightsBtn.addEventListener("click", () => {{
      showLights = !showLights;
      lightsBtn.classList.toggle("on", showLights);
      applyParametricFrame();
    }});
  }}
  const cablesBtn = document.getElementById("hero-cables-btn");
  if (cablesBtn && hero) {{
    cablesBtn.addEventListener("click", () => {{
      showCables = !showCables;
      cablesBtn.classList.toggle("on", showCables);
      scheduleOpticsRefresh();
    }});
  }}

  const expSlider = document.getElementById("hero-explode");
  if (expSlider && hero) {{
    let wasExp = false;
    expSlider.addEventListener("input", () => {{
      const v = parseFloat(expSlider.value);
      heroExplode = v / 100.0;
      document.getElementById("explode-readout").textContent = `${{Math.round(v)}}%`;
      applyParametricFrame();
      const isExp = heroExplode >= 0.04;
      if (isExp !== wasExp) {{ wasExp = isExp; scheduleOpticsRefresh(); }}
    }});
  }}

  document.querySelectorAll("[data-hero]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!hero) return;
      if (activePov !== "orbit") setPovMode("orbit");
      const v = btn.dataset.hero;
      if (v === "iso")   hero.setOrbitSpherical(60, 18, 2.85);
      if (v === "front") hero.setOrbitSpherical(0, 2, 2.85);
      if (v === "side")  hero.setOrbitSpherical(90, 2, 2.85);
      if (v === "top")   hero.setOrbitSpherical(0, 88, 2.85);
      if (v === "reset") {{
        sizeLocked = true;
        syncSizeLockUI();
        boxWidthMm = 500.0;
        boxHeightMm = 500.0;
        if (boxUniformSlider) boxUniformSlider.value = "500";
        if (boxWidthSlider) boxWidthSlider.value = "500";
        if (boxHeightSlider) boxHeightSlider.value = "500";
        midrailZ = 300.0;
        autoPitch = true;
        syncPitchAutoUI();
        syncMidrailBoundsUI();
        optFocal = 2.8;
        if (focalSlider) {{ focalSlider.value = "2.8"; paintRange(focalSlider); }}
        document.getElementById("focal-readout").textContent = "2.8 mm";
        if (expSlider) {{ expSlider.value = "0"; heroExplode = 0; document.getElementById("explode-readout").textContent = "0%"; }}
        paintAllRanges();
        updateHeroStageFraming(true);
        applyParametricFrame();
        scheduleOpticsRefresh();
      }}
    }});
  }});

  // -------------------------------------------------------------------------
  // 1B. FIG. 3: Interactive Spinnable 3D Exploded Assembly (BOM-linked!)
  // -------------------------------------------------------------------------
  const explodeStage = createStudioStage(document.getElementById("explode-canvas"), {{
    azim: 29, elev: 24, distMul: 3.70, shadowFloor: true,
  }});
  const exp3dSlider = document.getElementById("exp3d-slider");
  const exp3dReadout = document.getElementById("exp3d-readout");
  const exp3dLightsBtn = document.getElementById("exp3d-lights");
  const bomRowEls = document.querySelectorAll("tr.bom-row[data-bom]");
  let exp3dVal = 0.65;
  let exp3dShowLights = true;
  let selectedBomNum = null;
  const exp3dMeshes = [];

  function partIdToBomNum(id) {{
    if (id.startsWith("rail_")) return "1";
    if (id.startsWith("r074_inner_")) return "2";
    if (id.startsWith("r074_outer_")) return "2b";
    if (id.startsWith("r075_midrail_")) return "3";
    if (id.startsWith("r075_crossbar_")) return "4";
    if (id.startsWith("r061_arm_")) return "5";
    if (id.startsWith("r061_jaw_")) return "6";
    if (id.startsWith("r053_shoe_") || id.startsWith("vl49_")) return "7";
    if (id.startsWith("r053_clip_")) return "7b";
    if (id.startsWith("clip_")) return "8";
    if (id.startsWith("cam_") || id.startsWith("ballhead_")) return "9";
    return "";
  }}

  function syncExplode3D() {{
    if (!explodeStage) return;
    if (exp3dReadout) exp3dReadout.textContent = `${{Math.round(exp3dVal * 100)}}%`;
    for (const mesh of exp3dMeshes) {{
      const ud = mesh.userData;
      const isLight = ud.bomNum === "7" || ud.bomNum === "7b";
      mesh.visible = isLight ? exp3dShowLights : true;
      mesh.position.set(
        ud.explodeGL.x * exp3dVal,
        ud.explodeGL.y * exp3dVal,
        ud.explodeGL.z * exp3dVal
      );
      const mat = mesh.material;
      if (!selectedBomNum) {{
        mat.transparent = false;
        mat.opacity = 1.0;
        if (mat.emissive && !ud.id.includes("diff")) {{ mat.emissive.setHex(0x000000); mat.emissiveIntensity = 0.0; }}
        mat.depthWrite = true;
      }} else if (ud.bomNum === selectedBomNum) {{
        mat.transparent = false;
        mat.opacity = 1.0;
        if (mat.emissive && !ud.id.includes("diff")) {{ mat.emissive.setHex(0xd97706); mat.emissiveIntensity = 0.32; }}
        mat.depthWrite = true;
      }} else {{
        mat.transparent = true;
        mat.opacity = 0.16;
        if (mat.emissive && !ud.id.includes("diff")) {{ mat.emissive.setHex(0x000000); mat.emissiveIntensity = 0.0; }}
        mat.depthWrite = false;
      }}
      mat.needsUpdate = true;
    }}
    explodeStage.markDirty();
  }}

  if (explodeStage && SCENE.parts.length) {{
    (async () => {{
      const asmParts = SCENE.parts.filter(p => p.scenes.includes("assembly"));
      const centerCAD = [270.0, 270.0, 316.0];
      explodeStage.st.centerCAD = centerCAD;
      explodeStage.st.radius = 490.0;
      const sExt = 760.0;
      const key = explodeStage.st.keyLight;
      key.shadow.camera.left = -sExt; key.shadow.camera.right = sExt;
      key.shadow.camera.top = sExt; key.shadow.camera.bottom = -sExt;
      key.shadow.camera.near = 10; key.shadow.camera.far = 6500;
      key.shadow.camera.updateProjectionMatrix();
      key.position.set(780, 1180, 920);
      explodeStage.st.shadowPlane.position.y = -317.5;

      // Grounded calibration mat inside bottom rails
      const expMat = makeCalibrationMatMesh(500.0);
      expMat.scale.set(496.0, 1.0, 496.0);
      expMat.position.set(0.0, 17.7 - centerCAD[2], 0.0);
      explodeStage.st.rootGroup.add(expMat);

      for (const sm of asmParts) {{
        const {{ pos }} = await decodePackedCAD(sm);
        const geo = cadArrayToBufferGeo(pos, centerCAD, !!sm.smooth);
        const mat = makePBRMaterial(sm.id || "", sm.color || [0.5, 0.5, 0.5]);
        const mesh = new THREE.Mesh(geo, mat);
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        const ex = sm.explode || [0, 0, 0];
        mesh.userData = {{
          id: sm.id || "",
          bomNum: partIdToBomNum(sm.id || ""),
          explodeGL: new THREE.Vector3(ex[0], ex[2], -ex[1]),
        }};
        explodeStage.st.rootGroup.add(mesh);
        exp3dMeshes.push(mesh);
      }}
      explodeStage.setOrbitSpherical(29, 24, 3.70);
      syncExplode3D();
    }})();
  }}

  if (exp3dSlider) {{
    exp3dSlider.addEventListener("input", () => {{
      exp3dVal = parseFloat(exp3dSlider.value) / 100.0;
      syncExplode3D();
    }});
  }}
  if (exp3dLightsBtn) {{
    exp3dLightsBtn.addEventListener("click", () => {{
      exp3dShowLights = !exp3dShowLights;
      exp3dLightsBtn.classList.toggle("on", exp3dShowLights);
      syncExplode3D();
    }});
  }}
  document.querySelectorAll(".vbtn[data-exp3d-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!explodeStage) return;
      const v = btn.dataset.exp3dV;
      if (v === "iso")   explodeStage.setOrbitSpherical(29, 24, 3.70);
      if (v === "top")   explodeStage.setOrbitSpherical(0, 86, 3.70);
      if (v === "front") explodeStage.setOrbitSpherical(0, 6, 3.70);
      if (v === "reset") {{
        exp3dVal = 0.65;
        if (exp3dSlider) exp3dSlider.value = "65";
        selectedBomNum = null;
        bomRowEls.forEach(r => r.classList.remove("selected"));
        explodeStage.setOrbitSpherical(29, 24, 3.70);
        syncExplode3D();
      }}
    }});
  }});
  bomRowEls.forEach(row => {{
    row.addEventListener("click", () => {{
      const num = row.dataset.bom;
      selectedBomNum = (selectedBomNum === num) ? null : num;
      if (selectedBomNum === "7" || selectedBomNum === "7b") {{
        exp3dShowLights = true;
        if (exp3dLightsBtn) exp3dLightsBtn.classList.add("on");
      }}
      bomRowEls.forEach(r => r.classList.toggle("selected", r.dataset.bom === selectedBomNum));
      syncExplode3D();
    }});
  }});

  // -------------------------------------------------------------------------
  // 2. FIG. 4 LEFT: Three.js R061 Clamping & Camera Seating Animation
  // -------------------------------------------------------------------------
  const CKIN = SCENE.clamp_kinematics || null;
  const clampSlider = document.getElementById("clamp-slider");
  const clampPlayBtn = document.getElementById("clamp-play");
  const clampStepCards = document.querySelectorAll("#clamp-step-cards .step-card");
  let clampPct = 22.0;
  let clampPlaying = false;
  let clampLastTs = 0;

  const clampStage = createStudioStage(document.getElementById("clamp-canvas"), {{
    azim: -124, elev: 20, distMul: 2.35, shadowFloor: false,
  }});
  let jawPivotGrp = null;

  function computeClampState(pct) {{
    if (!CKIN) return {{ jawDeg: 0, latchDz: 0, camDy: 0, shoeDx: 0, showCam: true }};
    const p = Math.max(0, Math.min(100, pct));
    const jawDeg = p < 40 ? CKIN.max_jaw_deg * (1.0 - p / 40.0) : 0.0;
    const latchDz = p < 40 ? CKIN.latch_retract_mm : (p < 65 ? CKIN.latch_retract_mm * (1.0 - (p - 40) / 25.0) : 0.0);
    const showCam = p >= 62;
    const camDy = p < 65 ? CKIN.cam_slide_y_mm : (p < 86 ? CKIN.cam_slide_y_mm * (1.0 - (p - 65) / 21.0) : 0.0);
    const shoeDx = p < 86 ? CKIN.shoe_retract_mm : CKIN.shoe_retract_mm * (1.0 - (p - 86) / 14.0);
    return {{ jawDeg, latchDz, camDy, shoeDx, showCam }};
  }}

  function syncClampUI() {{
    if (clampSlider) clampSlider.value = String(Math.round(clampPct));
    const activeStep = clampPct < 42 ? "1" : (clampPct < 72 ? "2" : "3");
    clampStepCards.forEach(c => c.classList.toggle("active", c.dataset.step === activeStep));
    if (!clampStage) return;
    const k = computeClampState(clampPct);
    if (jawPivotGrp) jawPivotGrp.rotation.x = -k.jawDeg * Math.PI / 180.0;
    const lscr = clampStage.st.partsById.get("c5_latch_scr");
    if (lscr) lscr.position.set(0, k.latchDz, 0);
    const sscr = clampStage.st.partsById.get("c5_shoe_scr");
    if (sscr) sscr.position.set(-k.shoeDx, 0, 0);
    for (const [id, mesh] of clampStage.st.partsById.entries()) {{
      if (id.startsWith("c5_cam_")) {{
        mesh.visible = k.showCam;
        mesh.position.set(0, 0, -k.camDy);
      }}
    }}
    clampStage.markDirty();
  }}

  if (clampStage && SCENE.parts.length) {{
    clampStage.loadPackedParts(SCENE.parts.filter(p => p.scenes.includes("clamp")), false).then(() => {{
      const jaw = clampStage.st.partsById.get("c5_jaw");
      if (jaw && CKIN) {{
        const pivGL = cadToGLVec(CKIN.hinge_pivot_cad, clampStage.st.centerCAD);
        jawPivotGrp = new THREE.Group();
        jawPivotGrp.position.copy(pivGL);
        clampStage.st.rootGroup.add(jawPivotGrp);
        jaw.position.copy(pivGL).negate();
        jawPivotGrp.add(jaw);
      }}
      syncClampUI();
    }});
  }}

  if (clampSlider) {{
    clampSlider.addEventListener("input", () => {{
      clampPlaying = false;
      if (clampPlayBtn) {{ clampPlayBtn.textContent = "Play"; clampPlayBtn.classList.remove("on"); }}
      clampPct = parseFloat(clampSlider.value);
      syncClampUI();
    }});
  }}
  clampStepCards.forEach(card => {{
    card.addEventListener("click", () => {{
      clampPlaying = false;
      if (clampPlayBtn) {{ clampPlayBtn.textContent = "Play"; clampPlayBtn.classList.remove("on"); }}
      clampPct = parseFloat(card.dataset.pct || "22");
      syncClampUI();
    }});
  }});
  document.querySelectorAll(".vbtn[data-clamp-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!clampStage) return;
      const v = btn.dataset.clampV;
      if (v === "iso")   clampStage.setOrbitSpherical(-124, 20, 2.35);
      if (v === "jaw")   clampStage.setOrbitSpherical(-150, 8, 1.85);
      if (v === "shoe")  clampStage.setOrbitSpherical(-65, 14, 1.80);
      if (v === "reset") {{
        clampPlaying = false;
        if (clampPlayBtn) {{ clampPlayBtn.textContent = "Play"; clampPlayBtn.classList.remove("on"); }}
        clampStage.setOrbitSpherical(-124, 20, 2.35);
        clampPct = 22.0; syncClampUI();
      }}
    }});
  }});
  function tickClamp(ts) {{
    if (!clampPlaying) return;
    if (!clampLastTs) clampLastTs = ts;
    const dt = Math.min(0.05, (ts - clampLastTs) / 1000.0);
    clampLastTs = ts;
    clampPct += dt * 28.0;
    if (clampPct >= 100.0) {{
      clampPct = 100.0;
      clampPlaying = false;
      if (clampPlayBtn) {{ clampPlayBtn.textContent = "Play"; clampPlayBtn.classList.remove("on"); }}
      syncClampUI();
      return;
    }}
    syncClampUI();
    requestAnimationFrame(tickClamp);
  }}
  if (clampPlayBtn) {{
    clampPlayBtn.addEventListener("click", () => {{
      clampPlaying = !clampPlaying;
      if (clampPlaying && clampPct >= 99.0) {{ clampPct = 0.0; syncClampUI(); }}
      clampPlayBtn.textContent = clampPlaying ? "Pause" : "Play";
      clampPlayBtn.classList.toggle("on", clampPlaying);
      if (clampPlaying) {{ clampLastTs = 0; requestAnimationFrame(tickClamp); }}
    }});
  }}

  // -------------------------------------------------------------------------
  // 2B. FIG. 4 RIGHT: Interactive Spinnable 3D Representative Camera & 3-Ring Lens
  // -------------------------------------------------------------------------
  const camCloseupStage = createStudioStage(document.getElementById("cam-closeup-canvas"), {{
    azim: 34, elev: 18, distMul: 2.75, shadowFloor: false,
  }});
  const camPartBtns = document.querySelectorAll(".vbtn[data-cam-part]");
  const camPartInfoEl = document.getElementById("cam3d-part-info");
  let activeCamPart = null;

  const CAM_PART_META = {{
    aperture: {{
      ids: ["cc_ring_ap"],
      color: 0xd97706,
      azim: 52, elev: 20, dist: 2.55,
      text: "Aperture Ring (O / C) — rear knurled ring with locking thumbscrew; controls exposure & depth of field.",
    }},
    zoom: {{
      ids: ["cc_ring_zoom"],
      color: 0xea580c,
      azim: 44, elev: 16, dist: 2.55,
      text: "Zoom Ring (W / T) — middle knurled ring with locking thumbscrew; sets focal length (2.8–12 mm).",
    }},
    focus: {{
      ids: ["cc_ring_focus"],
      color: 0x0f766e,
      azim: 30, elev: 14, dist: 2.55,
      text: "Focus Ring (N / ∞) — front knurled ring with locking thumbscrew; sharpens arena floor plane.",
    }},
    ballhead: {{
      ids: ["cc_bh_blk", "cc_bh_slv"],
      color: 0x2563eb,
      azim: 42, elev: 28, dist: 2.65,
      text: "Mini Cold-Shoe Ball Head — slides into R061 receiver pocket; 1/4-20 stud mounts camera body.",
    }},
  }};

  function syncCamCloseupHighlight() {{
    if (!camCloseupStage) return;
    const spec = activeCamPart ? CAM_PART_META[activeCamPart] : null;
    for (const [id, mesh] of camCloseupStage.st.partsById.entries()) {{
      const mat = mesh.material;
      if (!spec) {{
        mat.transparent = false;
        mat.opacity = 1.0;
        if (mat.emissive) {{ mat.emissive.setHex(0x000000); mat.emissiveIntensity = 0.0; }}
        mat.depthWrite = true;
      }} else if (spec.ids.includes(id)) {{
        mat.transparent = false;
        mat.opacity = 1.0;
        if (mat.emissive) {{ mat.emissive.setHex(spec.color); mat.emissiveIntensity = 0.65; }}
        mat.depthWrite = true;
      }} else {{
        mat.transparent = true;
        mat.opacity = 0.34;
        if (mat.emissive) {{ mat.emissive.setHex(0x000000); mat.emissiveIntensity = 0.0; }}
        mat.depthWrite = true;
      }}
      mat.needsUpdate = true;
    }}
    camPartBtns.forEach(b => b.classList.toggle("on", b.dataset.camPart === activeCamPart));
    if (camPartInfoEl) {{
      camPartInfoEl.textContent = spec
        ? spec.text
        : "Drag to orbit · Select a ring or ball head to inspect in 3D.";
    }}
    camCloseupStage.markDirty();
  }}

  if (camCloseupStage && SCENE.parts.length) {{
    camCloseupStage.loadPackedParts(SCENE.parts.filter(p => p.scenes.includes("camera_closeup")), false).then(() => {{
      camCloseupStage.setOrbitSpherical(34, 18, 2.75);
      syncCamCloseupHighlight();
    }});
  }}

  camPartBtns.forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!camCloseupStage) return;
      const p = btn.dataset.camPart;
      if (p === "reset" || activeCamPart === p) {{
        activeCamPart = null;
        camCloseupStage.setOrbitSpherical(34, 18, 2.75);
      }} else {{
        activeCamPart = p;
        const spec = CAM_PART_META[p];
        if (spec) camCloseupStage.setOrbitSpherical(spec.azim, spec.elev, spec.dist);
      }}
      syncCamCloseupHighlight();
    }});
  }});

  // -------------------------------------------------------------------------
  // 3. BOTTOM INDIVIDUAL 9-STL INSPECTOR (Three.js PBR + EdgesGeometry)
  // -------------------------------------------------------------------------
  const MODELS = JSON.parse(document.getElementById("stl-data").textContent || "[]");
  const stlStage = createStudioStage(document.getElementById("stl-canvas"), {{
    azim: 40, elev: 22, distMul: 2.55, shadowFloor: true,
  }});
  let currentModel = null;

  const stlSelectEl = document.getElementById("stl-select");
  const stlPrevBtn = document.getElementById("stl-prev-btn");
  const stlNextBtn = document.getElementById("stl-next-btn");

  async function selectModel(id) {{
    if (!stlStage || !MODELS.length) return;
    const m = MODELS.find(x => x.id === id) || MODELS[0];
    currentModel = m;
    if (stlSelectEl) stlSelectEl.value = m.id;
    document.getElementById("vm-desc").textContent = m.desc;
    document.getElementById("vm-stats").textContent = `${{m.file}}  ·  ${{m.size}}  ·  ${{m.volume}}`;
    stlStage.st.defAzim = m.defaultAzim;
    stlStage.st.defElev = m.defaultElev;
    await stlStage.loadPackedParts(m.submeshes, true);
  }}

  if (stlSelectEl) {{
    stlSelectEl.addEventListener("change", () => selectModel(stlSelectEl.value));
  }}
  if (stlPrevBtn) {{
    stlPrevBtn.addEventListener("click", () => {{
      if (!MODELS.length) return;
      const idx = Math.max(0, MODELS.findIndex(x => currentModel && x.id === currentModel.id));
      selectModel(MODELS[(idx - 1 + MODELS.length) % MODELS.length].id);
    }});
  }}
  if (stlNextBtn) {{
    stlNextBtn.addEventListener("click", () => {{
      if (!MODELS.length) return;
      const idx = Math.max(0, MODELS.findIndex(x => currentModel && x.id === currentModel.id));
      selectModel(MODELS[(idx + 1) % MODELS.length].id);
    }});
  }}
  document.querySelectorAll(".vbtn[data-view]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      if (!stlStage) return;
      const v = btn.dataset.view;
      if (v === "iso")    stlStage.setOrbitSpherical(40, 22, 2.55);
      if (v === "front")  stlStage.setOrbitSpherical(0, 0, 2.55);
      if (v === "side")   stlStage.setOrbitSpherical(90, 0, 2.55);
      if (v === "top")    stlStage.setOrbitSpherical(0, 88, 2.55);
      if (v === "bottom") stlStage.setOrbitSpherical(0, -88, 2.55);
    }});
  }});
  document.getElementById("btn-wire").addEventListener("click", e => {{
    if (!stlStage) return;
    stlStage.st.wireOn = !stlStage.st.wireOn;
    e.target.classList.toggle("on", stlStage.st.wireOn);
    stlStage.st.wireLines.forEach(l => l.visible = stlStage.st.wireOn);
    stlStage.markDirty();
  }});
  document.getElementById("btn-reset").addEventListener("click", () => {{
    if (!stlStage || !currentModel) return;
    stlStage.setOrbitSpherical(currentModel.defaultAzim, currentModel.defaultElev, 2.55);
  }});

  if (MODELS.length > 0) selectModel(MODELS[0].id);

  // Automated verification / deep-link hash support (#demo=W=...&H=...&lock=0|1&zmid=...&lens=...&focal=...&ov=...&fr=...&animals=...&lights=...&cables=...&pov=...&scroll=fig2)
  if (location.hash.startsWith("#demo=")) {{
    const params = new URLSearchParams(location.hash.slice(6));
    if (params.get("cams") === "1") {{
      setCamsDrawerOpen(true);
      if (params.get("drawerW") && camGridEl) {{
        const dw = Math.max(240, Math.min(580, parseInt(params.get("drawerW"), 10)));
        camGridEl.style.width = `${{dw}}px`;
        camGridEl.style.flexBasis = `${{dw}}px`;
      }}
    }}
    if (params.get("lock") !== null) {{
      sizeLocked = params.get("lock") === "1";
      syncSizeLockUI();
    }}
    if (params.get("L")) {{
      const lVal = Math.max(250, Math.min(1000, parseFloat(params.get("L"))));
      boxWidthMm = lVal; boxHeightMm = lVal;
    }}
    if (params.get("W")) boxWidthMm = Math.max(250, Math.min(1000, parseFloat(params.get("W"))));
    if (params.get("H")) boxHeightMm = Math.max(250, Math.min(1000, parseFloat(params.get("H"))));
    if (boxUniformSlider) boxUniformSlider.value = String(boxWidthMm);
    if (boxWidthSlider) boxWidthSlider.value = String(boxWidthMm);
    if (boxHeightSlider) boxHeightSlider.value = String(boxHeightMm);
    syncMidrailBoundsUI();
    if (params.get("zmid")) {{
      midrailZ = parseFloat(params.get("zmid"));
      syncMidrailBoundsUI();
    }}
    if (params.get("focal")) {{
      const f = parseFloat(params.get("focal"));
      if (!Number.isNaN(f)) {{
        optFocal = Math.max(2.8, Math.min(12.0, f));
        if (focalSlider) {{ focalSlider.value = String(optFocal); paintRange(focalSlider); }}
      }}
    }}
    if (params.get("ov")) {{
      optOverlap = params.get("ov");
      document.querySelectorAll("#opt-overlap-group [data-ov]").forEach(b => b.classList.toggle("on-teal", b.dataset.ov === optOverlap));
    }}
    if (params.get("fr")) {{
      activeFrustums.clear();
      const fr = params.get("fr");
      if (fr === "all") {{ for (let i = 0; i < 5; i++) activeFrustums.add(i); }}
      else if (fr !== "none") {{ fr.split(",").forEach(s => {{ const n = Number(s); if (!Number.isNaN(n)) activeFrustums.add(n); }}); }}
    }}
    if (params.get("animals") !== null) {{
      showAnimals.clear();
      const al = params.get("animals");
      if (al && al !== "none") al.split(",").forEach(k => showAnimals.add(k));
      document.querySelectorAll("[data-animal]").forEach(b => b.classList.toggle("on", showAnimals.has(b.dataset.animal)));
    }}
    if (params.get("lights") !== null) {{
      showLights = params.get("lights") === "1";
      if (lightsBtn) lightsBtn.classList.toggle("on", showLights);
    }}
    if (params.get("cables") !== null) {{
      showCables = params.get("cables") === "1";
      if (cablesBtn) cablesBtn.classList.toggle("on", showCables);
    }}
    if (params.get("pov")) {{
      activePov = params.get("pov");
      document.querySelectorAll("#hero-camgrid .cam-feed-card").forEach(c => c.classList.toggle("active", c.dataset.feed === activePov));
    }}
    if (params.get("scroll")) {{
      const tgtEl = document.getElementById(params.get("scroll"));
      if (tgtEl) setTimeout(() => tgtEl.scrollIntoView({{ behavior: "instant", block: "start" }}), 320);
    }}
    if (params.get("camPart") && CAM_PART_META[params.get("camPart")]) {{
      setTimeout(() => {{
        activeCamPart = params.get("camPart");
        const sp = CAM_PART_META[activeCamPart];
        if (camCloseupStage && sp) camCloseupStage.setOrbitSpherical(sp.azim, sp.elev, sp.dist);
        syncCamCloseupHighlight();
      }}, 360);
    }}
    if (params.get("bom")) {{
      setTimeout(() => {{
        selectedBomNum = params.get("bom");
        bomRowEls.forEach(r => r.classList.toggle("selected", r.dataset.bom === selectedBomNum));
        syncExplode3D();
      }}, 360);
    }}
    paintAllRanges();
    setTimeout(() => {{
      updateHeroStageFraming(true);
      applyParametricFrame();
      refreshOpticsNow();
    }}, 260);
  }}

  // Clean headless figure-export mode (?exportFig=hero_a|hero_b|multiview|exploded)
  const expFig = new URLSearchParams(window.location.search).get("exportFig");
  if (expFig) {{
    document.documentElement.style.background = "#ffffff";
    document.body.style.background = "#ffffff";
    document.body.style.margin = "0";
    document.body.style.padding = "0";
    document.body.style.overflow = "hidden";

    function mountFigShell(titleText, bodyEl, w, h) {{
      const shell = document.createElement("div");
      shell.id = "fig-export-shell";
      shell.style.cssText = `position:fixed;inset:0;width:${{w}}px;height:${{h}}px;background:#ffffff;z-index:99999;display:flex;flex-direction:column;border:1px solid #d5dde7;box-sizing:border-box;font-family:Inter,-apple-system,Segoe UI,sans-serif;`;
      if (titleText) {{
        const bar = document.createElement("div");
        bar.textContent = titleText;
        bar.style.cssText = "padding:10px 16px;font-size:16px;font-weight:700;color:#0f172a;border-bottom:1px solid #e2e8f0;background:#ffffff;flex:0 0 auto;";
        shell.appendChild(bar);
      }}
      bodyEl.style.cssText += "flex:1 1 auto;position:relative;width:100%;height:100%;min-height:0;background:#f8fafc;";
      shell.appendChild(bodyEl);
      document.body.appendChild(shell);
      return shell;
    }}

    if (expFig === "hero_a" || expFig === "hero_b") {{
      midrailZ = 270.0;
      showLights = false;
      showCables = false;
      showAnimals.clear();
      showAnimals.add("mouse");
      optOverlap = expFig === "hero_b" ? "5" : "none";
      const wrap = document.createElement("div");
      const cv = document.getElementById("hero-canvas");
      cv.style.cssText = "width:100%;height:100%;display:block;";
      wrap.appendChild(cv);
      const title = expFig === "hero_a"
        ? "A. Complete 5-Camera Cube (500 mm Clear Interior · R074 & R075 PETG + 95A TPU)"
        : "B. 5-Camera Overlap Volume @ 2.8 mm (71.2% Lower-200 mm)";
      mountFigShell(title, wrap, 900, 640);
      setTimeout(() => {{
        window.dispatchEvent(new Event("resize"));
        hero.setOrbitSpherical(hero.st.defAzim, hero.st.defElev, hero.st.defDistMul * 1.04);
        applyParametricFrame();
        refreshOpticsNow();
        hero.markDirty();
        setTimeout(() => {{
          const c = hero.st.orbitCam;
          c.updateMatrixWorld();
          const p0 = new THREE.Vector3(0, 0, 0).project(c);
          const p1 = new THREE.Vector3(100, 0, 0).project(c);
          const pxPer100 = Math.max(48, Math.round(Math.hypot((p1.x - p0.x) * 450, (p1.y - p0.y) * 295)));
          const sb = document.createElement("div");
          sb.style.cssText = "position:absolute;right:18px;bottom:16px;background:rgba(255,255,255,0.92);border:1px solid #cbd5e1;border-radius:4px;padding:6px 10px;text-align:center;";
          sb.innerHTML = `<div style="font-size:11px;font-family:ui-monospace,monospace;color:#0f172a;margin-bottom:3px;">100 mm</div><div style="width:${{pxPer100}}px;height:6px;border-left:2px solid #0f172a;border-right:2px solid #0f172a;border-bottom:2px solid #0f172a;"></div>`;
          wrap.appendChild(sb);
        }}, 250);
      }}, 350);
    }} else if (expFig === "multiview") {{
      midrailZ = 270.0;
      showLights = false;
      showCables = false;
      showAnimals.clear();
      showAnimals.add("mouse");
      const mv = document.getElementById("mv-live-grid");
      mv.style.cssText = "position:fixed;inset:0;width:1800px;height:560px;z-index:99999;background:#ffffff;display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;padding:8px;box-sizing:border-box;";
      for (const cid of ["mv-front", "mv-side", "mv-top"]) {{
        const c = document.getElementById(cid);
        if (c) {{ c.width = 580; c.height = 496; c.style.width = "100%"; c.style.height = "calc(100% - 34px)"; }}
      }}
      setTimeout(() => {{
        applyParametricFrame();
        renderLiveMultiviewEnvelope();
      }}, 450);
    }} else if (expFig === "exploded") {{
      exp3dVal = 0.65;
      exp3dShowLights = true;
      selectedBomNum = null;
      const wrap = document.createElement("div");
      const cv = document.getElementById("explode-canvas");
      cv.style.cssText = "width:100%;height:100%;display:block;";
      wrap.appendChild(cv);
      mountFigShell("Exploded Component Key (Matches Bill of Materials)", wrap, 1280, 800);
      setTimeout(() => {{
        window.dispatchEvent(new Event("resize"));
        explodeStage.setOrbitSpherical(29, 24, 4.35);
        syncExplode3D();
        explodeStage.markDirty();
        setTimeout(() => {{
          const eCam = explodeStage.st.orbitCam;
          eCam.updateMatrixWorld();
          const W = wrap.clientWidth, H = wrap.clientHeight;
          const byId = new Map();
          for (const m of exp3dMeshes) byId.set(m.userData.id, m);
          function projMesh(id, offsetY = 0) {{
            const m = byId.get(id);
            if (!m) return [W * 0.5, H * 0.5];
            m.updateWorldMatrix(true, false);
            const box = new THREE.Box3().setFromObject(m);
            const pt = box.getCenter(new THREE.Vector3());
            pt.y += offsetY;
            pt.project(eCam);
            return [(pt.x * 0.5 + 0.5) * W, (-pt.y * 0.5 + 0.5) * H];
          }}
          const callouts = [
            // Left side (top to bottom)
            {{ side: "L", y: 115, num: "7",  label: "R053 + LED (3×)",        col: "#475569", target: projMesh("vl49_body_L3_Left") }},
            {{ side: "L", y: 235, num: "6",  label: "R061 Jaw (5×)",          col: "#24809e", target: projMesh("r061_jaw_Top") }},
            {{ side: "L", y: 360, num: "8",  label: "R054 Cable Clip (8×)",   col: "#475569", target: projMesh("clip_mid_left") }},
            {{ side: "L", y: 485, num: "2",  label: "R074 Inner Corner (8×)", col: "#2d9e59", target: projMesh("r074_inner_petg_1") }},
            {{ side: "L", y: 610, num: "2b", label: "R074 Outer Corner (8×)", col: "#2d9e59", ring: "#f4c032", target: projMesh("r074_outer_petg_1") }},
            // Right side (top to bottom)
            {{ side: "R", y: 115, num: "4",  label: "R075 Crossbar (2×)",     col: "#2d9e59", ring: "#f4c032", target: projMesh("r075_crossbar_petg_2") }},
            {{ side: "R", y: 235, num: "1",  label: "2020 Rail (17×)",        col: "#64748b", target: projMesh("rail_top_right") }},
            {{ side: "R", y: 360, num: "3",  label: "R075 Mid-Rail (4×)",     col: "#2d9e59", ring: "#f4c032", target: projMesh("r075_midrail_petg_3") }},
            {{ side: "R", y: 485, num: "5",  label: "R061 Arm (5×)",          col: "#d6761c", target: projMesh("r061_arm_C2_Right") }},
            {{ side: "R", y: 610, num: "9",  label: "AR0234 Camera (5×)",     col: "#1e293b", target: projMesh("cam_housing_C2_Right") }},
          ];
          const svgNS = "http://www.w3.org/2000/svg";
          const svg = document.createElementNS(svgNS, "svg");
          svg.setAttribute("viewBox", `0 0 ${{W}} ${{H}}`);
          svg.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;";
          for (const c of callouts) {{
            const [tx, ty] = c.target;
            const isL = c.side === "L";
            const boxW = 264, boxH = 44;
            const bx = isL ? 20 : W - boxW - 20;
            const by = c.y - boxH / 2;
            const ax = isL ? bx + boxW : bx;
            const ay = c.y;
            const elbowX = isL ? Math.min(tx - 16, ax + 55) : Math.max(tx + 16, ax - 55);
            const path = document.createElementNS(svgNS, "polyline");
            path.setAttribute("points", `${{ax}},${{ay}} ${{elbowX}},${{ay}} ${{tx}},${{ty}}`);
            path.setAttribute("fill", "none");
            path.setAttribute("stroke", "#475569");
            path.setAttribute("stroke-width", "1.6");
            svg.appendChild(path);

            const dot = document.createElementNS(svgNS, "circle");
            dot.setAttribute("cx", tx); dot.setAttribute("cy", ty); dot.setAttribute("r", "4.5");
            dot.setAttribute("fill", c.col); dot.setAttribute("stroke", "#ffffff"); dot.setAttribute("stroke-width", "2");
            svg.appendChild(dot);

            const rect = document.createElementNS(svgNS, "rect");
            rect.setAttribute("x", bx); rect.setAttribute("y", by);
            rect.setAttribute("width", boxW); rect.setAttribute("height", boxH);
            rect.setAttribute("rx", "9"); rect.setAttribute("fill", "rgba(255,255,255,0.96)");
            rect.setAttribute("stroke", "#94a3b8"); rect.setAttribute("stroke-width", "1.3");
            svg.appendChild(rect);

            const badgeX = isL ? bx + 22 : bx + boxW - 22;
            const badge = document.createElementNS(svgNS, "circle");
            badge.setAttribute("cx", badgeX); badge.setAttribute("cy", c.y); badge.setAttribute("r", "14");
            badge.setAttribute("fill", c.col);
            if (c.ring) {{ badge.setAttribute("stroke", c.ring); badge.setAttribute("stroke-width", "3"); }}
            svg.appendChild(badge);

            const btxt = document.createElementNS(svgNS, "text");
            btxt.setAttribute("x", badgeX); btxt.setAttribute("y", c.y + 5);
            btxt.setAttribute("text-anchor", "middle");
            btxt.setAttribute("fill", "#ffffff");
            btxt.setAttribute("font-size", c.num.length > 1 ? "12" : "14");
            btxt.setAttribute("font-weight", "700");
            btxt.setAttribute("font-family", "ui-monospace,monospace");
            btxt.textContent = c.num;
            svg.appendChild(btxt);

            const lbl = document.createElementNS(svgNS, "text");
            lbl.setAttribute("x", isL ? bx + 46 : bx + boxW - 46);
            lbl.setAttribute("y", c.y + 5);
            lbl.setAttribute("text-anchor", isL ? "start" : "end");
            lbl.setAttribute("fill", "#0f172a");
            lbl.setAttribute("font-size", "15");
            lbl.setAttribute("font-weight", "700");
            lbl.setAttribute("font-family", "ui-monospace,SFMono-Regular,Menlo,monospace");
            lbl.textContent = c.label;
            svg.appendChild(lbl);
          }}
          wrap.appendChild(svg);
        }}, 450);
      }}, 350);
    }}
  }}
}})();
</script>
</body>
</html>
"""


def build_pdf() -> bool:
    return _build_pdf(HTML_PATH, PDF_PATH, prefix="fmc_cube_pdf_", timeout=90)


def build_zip() -> None:
    _build_zip(ROOT, ZIP_PATH, SLUG, exclude_files={Path(__file__).name})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF generation")
    ap.add_argument("--no-zip", action="store_true", help="Skip share ZIP packaging")
    args = ap.parse_args()

    md_text = README_PATH.read_text(encoding="utf-8")
    data = parse_readme(md_text)
    models = build_viewer_models()
    scene_json = SCENE_PATH.read_text(encoding="utf-8") if SCENE_PATH.exists() else '{"parts":[]}'
    three_js = load_three_bundle(fallback_path=LOCAL_THREE_BUNDLE_PATH)
    html_out = render_html(data, models, scene_json, three_js)
    HTML_PATH.write_text(html_out, encoding="utf-8")
    print(
        f"Wrote {HTML_PATH.name} ({HTML_PATH.stat().st_size:,} bytes, "
        f"Three.js r170 PBR + 2/3/4/5 overlap + frustums + camera POV + R061 clamp + {len(models)} STLs)"
    )

    if not args.no_pdf:
        if not build_pdf():
            return 1
    if not args.no_zip:
        build_zip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
