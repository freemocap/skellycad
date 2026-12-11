#!/usr/bin/env python3
"""Build freemocap-rodent-eye-tracker.html (100% standalone offline Three.js r170 PBR
guide with swappable Mouse Single-Eye, Rat Dual-Eye Binocular, and Rat Eye+World rigs,
Mouse & Rat anatomy, swappable Pupil Core & OV9281 camera modules, interactive attach/detach
animation, Sample Data video players, and grouped multi-variant STL inspector),
freemocap-rodent-eye-tracker.pdf (balanced 3-page Letter print pack), and
../freemocap-rodent-eye-tracker.zip from freemocap-rodent-eye-tracker.md.

Single source of truth: edit freemocap-rodent-eye-tracker.md and run:
    python -B tools/guides/build.py freemocap-rodent-eye-tracker
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import sys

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
    rotate_tris,
)
from guides.packaging import build_pdf as _build_pdf, build_zip as _build_zip

SLUG = "freemocap-rodent-eye-tracker"
README_PATH = ROOT / f"{SLUG}.md"
HTML_PATH = ROOT / f"{SLUG}.html"
PDF_PATH = ROOT / f"{SLUG}.pdf"
ZIP_PATH = ROOT.parent / f"{SLUG}.zip"
SCENE_PATH = ROOT / "viewer" / "eye-trackers-scene.json"


def embed_image(rel_path: str) -> str:
    return _embed_image_from(ROOT, rel_path)


def parse_readme(md_text: str) -> dict:
    title, meta, lead, sections = parse_sections_and_meta(
        md_text, default_title="FreeMoCap Rodent Eye Tracker"
    )
    figs = parse_figures(sections.get("Technical Figures", []))
    bom_lines = sections.get("Included STL Files", [])
    return {
        "title": title,
        "eyebrow": meta.get("Eyebrow", "FreeMoCap Hardware Documentation"),
        "doc_type": meta.get("Doc Type", "Product Guide"),
        "units": meta.get("Units", "Millimeters (mm)"),
        "page2_title": meta.get("Page 2 Title", "Variants, Components & Baseplate Interface"),
        "page3_title": meta.get("Page 3 Title", "Mounting, Camera Options & Printing"),
        "lead": lead,
        "config_matrix": parse_table(sections.get("Configuration Matrix", [])),
        "camera_matrix": parse_table(sections.get("Swappable Camera Modules", [])),
        "mech_specs": parse_table(sections.get("Mechanical & Fabrication Specifications", [])),
        "figs": figs,
        "baseplate_variants": parse_table(sections.get("Baseplate Variants", [])),
        "attach_steps": parse_table(sections.get("Attach & Detach Steps", [])),
        "orient_steps": parse_table(sections.get("Orient & Focus Steps", [])),
        "bom": parse_table(bom_lines),
        "bom_note": extract_bom_note(bom_lines),
        "surgical_bullets": parse_bullets(sections.get("Skull Attachment & Baseplating", [])),
        "printing_bullets": parse_bullets(sections.get("3D Printing & Verification Notes", [])),
    }


def build_viewer_models() -> list[dict]:
    """Pack printable STLs across all three rodent eye-tracker variants for the STL Inspector."""
    specs = [
        # Mouse Single Eye (R19)
        ("monocular", "Mouse Single Eye", "m-carrier", "Mouse Single Eye · Carrier & Captive Holder (2 shells)", "stls/monocular-mouse-r19/camera-carrier-and-holder.stl", "Print-in-place carrier and ball-joint camera cradle (keep shells locked).", [0.22, 0.26, 0.31], None),
        ("monocular", "Mouse Single Eye", "m-cap", "Mouse Single Eye · PCB Cap", "stls/monocular-mouse-r19/pcb-cap.stl", "Protective enclosure cap over main PCB and JST-SH connector.", [0.44, 0.49, 0.55], "rx90"),
        ("monocular", "Mouse Single Eye", "m-clip", "Mouse Single Eye · Sensor Clip", "stls/monocular-mouse-r19/sensor-clip.stl", "Snap-fit clip securing the Pupil Core sensor PCB in the holder.", [0.20, 0.46, 0.66], None),
        ("monocular", "Mouse Single Eye", "m-bp-c", "Mouse Single Eye · Contoured Baseplate", "stls/monocular-mouse-r19/baseplate-contoured.stl", "Concave underside matched to dorsal mouse skull curvature (~21.9 mm²).", [0.82, 0.49, 0.14], None),
        ("monocular", "Mouse Single Eye", "m-bp-u", "Mouse Single Eye · Flat Uncut Baseplate", "stls/monocular-mouse-r19/baseplate-uncut.stl", "Flat-bottom baseplate for custom trimming to individual anatomy.", [0.50, 0.56, 0.62], None),
        ("monocular", "Mouse Single Eye", "m-skull", "Mouse Single Eye · Skull + Baseplate Reference", "stls/monocular-mouse-r19/skull-and-baseplate-reference.stl", "Printed bench reference model for aiming and focusing before surgery.", [0.85, 0.80, 0.72], None),
        ("monocular", "Shared Tool", "m-wrench", "Shared Tool · M4 Lens Focus Wrench", "stls/monocular-mouse-r19/m4-lens-adjuster.stl", "Printable focus wrench sized for the notched M4 camera lens bezel.", [0.14, 0.50, 0.62], None),
        # Rat Dual Eye (R43)
        ("binocular", "Rat Dual Eye", "r43-carrier", "Rat Dual Eye · Carrier & Two Captive Holders (3 shells)", "stls/binocular-rat-r43/RAT-R43-carrier-and-two-holders.stl", "Binocular carrier with left & right captive ball-joint holders locked in place.", [0.22, 0.26, 0.31], None),
        ("binocular", "Rat Dual Eye", "r43-plate", "Rat Dual Eye · Complete Print Plate (5 shells)", "stls/binocular-rat-r43/RAT-R43-carrier-holders-and-clips.stl", "Carrier + both captive holders + left & right sensor clips laid flat on bed.", [0.28, 0.34, 0.42], None),
        ("binocular", "Rat Dual Eye", "r43-lclip", "Rat Dual Eye · Left Sensor Clip", "stls/binocular-rat-r43/RAT-R43-leftclip.stl", "Flat-on-bed sensor PCB retention clip for left eye camera.", [0.20, 0.46, 0.66], None),
        ("binocular", "Rat Dual Eye", "r43-rclip", "Rat Dual Eye · Right Sensor Clip", "stls/binocular-rat-r43/RAT-R43-rightclip.stl", "Flat-on-bed sensor PCB retention clip for right eye camera.", [0.20, 0.46, 0.66], None),
        ("binocular", "Rat Dual Eye", "r43-bp", "Rat Dual Eye · Skull Baseplate", "stls/binocular-rat-r43/RAT-R43-separate-baseplate.stl", "Rat dorsal skull baseplate matched to the dual-eye binocular carrier.", [0.82, 0.49, 0.14], None),
        # Rat Eye + World (W06)
        ("eye_world", "Rat Eye + World", "w06-carrier", "Rat Eye + World · Carrier & Captive Holders (3 shells)", "stls/eye-world-rat-w06/RAT-W06-PIP-carrier-with-captive-holders.stl", "Eye + forward world carrier with both captive holders at 0.333 mm clearance.", [0.22, 0.26, 0.31], None),
        ("eye_world", "Rat Eye + World", "w06-all", "Rat Eye + World · Complete Hardware Plate (6 shells)", "stls/eye-world-rat-w06/RAT-W06-PIP-all-hardware.stl", "Carrier + captive holders + eye clip + world clip + skull baseplate.", [0.28, 0.34, 0.42], None),
        ("eye_world", "Rat Eye + World", "w06-eclip", "Rat Eye + World · Eye Sensor Clip", "stls/eye-world-rat-w06/RAT-W06-PIP-eye-clip.stl", "Flat-on-bed retention clip for the eye-facing camera PCB.", [0.20, 0.46, 0.66], None),
        ("eye_world", "Rat Eye + World", "w06-wclip", "Rat Eye + World · World Sensor Clip", "stls/eye-world-rat-w06/RAT-W06-PIP-world-clip.stl", "Flat-on-bed retention clip for the forward-facing world camera PCB.", [0.14, 0.50, 0.62], None),
        ("eye_world", "Rat Eye + World", "w06-bp", "Rat Eye + World · Skull Baseplate", "stls/eye-world-rat-w06/RAT-W06-PIP-baseplate.stl", "Rat dorsal skull baseplate matched to the eye + world carrier.", [0.82, 0.49, 0.14], None),
    ]

    models: list[dict] = []
    for variant, badge, mid, label, rel_file, desc, col, rot in specs:
        p = ROOT / rel_file
        if not p.is_file():
            print(f"WARN: Missing STL for inspector: {p}")
            continue
        tris, metrics = read_binary_stl(p)
        tris = rotate_tris(tris, rot)
        sm = pack_submesh(tris, col, smooth=False)
        models.append({
            "id": mid,
            "variant": variant,
            "badge": badge,
            "label": label,
            "file": rel_file,
            "desc": desc,
            "size": f"{metrics['dx']} × {metrics['dy']} × {metrics['dz']} mm",
            "volume": f"{int(metrics['volume_mm3'])} mm³",
            "triangles": metrics["triangles"],
            "submeshes": [sm],
        })
    return models


def render_html(data: dict, models: list[dict], scene_json: str, three_js: str) -> str:
    f1 = data["figs"].get("Fig.1", {})
    f2 = data["figs"].get("Fig.2", {})
    f3 = data["figs"].get("Fig.3", {})
    f4 = data["figs"].get("Fig.4", {})
    f5 = data["figs"].get("Fig.5", {})
    f6 = data["figs"].get("Fig.6", {})

    def spec_rows(rows: list[list[str]]) -> str:
        return "\n".join(
            f'          <tr><td class="k">{inline_md(r[0])}</td><td class="v">{inline_md(r[1])}</td></tr>'
            for r in rows if len(r) >= 2
        )

    cfg_rows = "\n".join(
        f"""          <tr class="cfg-row" data-rig="{ 'monocular_mouse_r19' if 'Monocular' in r[0] else ('binocular_rat_r43' if 'Dual-Eye' in r[0] else 'eye_world_rat_w06') }">
            <td>{inline_md(r[0])}</td>
            <td>{inline_md(r[1])}</td>
            <td>{inline_md(r[2])}</td>
            <td class="mono">{inline_md(r[3])}</td>
            <td>{inline_md(r[4])}</td>
          </tr>"""
        for r in data["config_matrix"] if len(r) >= 5
    )

    cam_rows = "\n".join(
        f"""          <tr class="cam-row" data-cam="{ 'pupil_core_r08' if 'Pupil' in r[0] else 'ov9281_r11' }">
            <td>{inline_md(r[0])}</td>
            <td>{inline_md(r[1])}</td>
            <td class="mono">{inline_md(r[2])}</td>
            <td>{inline_md(r[3])}</td>
          </tr>"""
        for r in data["camera_matrix"] if len(r) >= 4
    )

    bom_rows = "\n".join(
        f"""          <tr class="bom-row" data-variant="{ 'monocular_mouse_r19' if 'Mouse' in r[1] or 'Shared' in r[1] else ('binocular_rat_r43' if 'R43' in r[1] else 'eye_world_rat_w06') }" data-bom="{html.escape(r[0])}">
            <td><span class="num-badge">{html.escape(r[0])}</span></td>
            <td><strong>{inline_md(r[1])}</strong></td>
            <td><strong>{inline_md(r[2])}</strong><br><span class="mono">{html.escape(r[3].replace('`', ''))}</span></td>
            <td>{inline_md(r[4])}</td>
          </tr>"""
        for r in data["bom"] if len(r) >= 5
    )

    step_targets = {"1": 18, "2": 62, "3": 100}
    step_cards_html = "\n".join(
        f"""        <button type="button" class="step-card{' active' if r[0] == '1' else ''}" data-step="{html.escape(r[0])}" data-pct="{step_targets.get(r[0], 50)}">
          <div class="sc-title">{inline_md(r[1])}</div>
          <div class="sc-desc">{inline_md(r[2])}</div>
        </button>"""
        for r in data["attach_steps"] if len(r) >= 3
    )
    step_print_html = "\n".join(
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

    bp_cols_html = "\n".join(
        f"""        <div>
          <div class="col-title">{inline_md(r[1])}</div>
          <div class="col-file">{html.escape(r[2].replace('`', ''))}</div>
          <div class="col-sub">{inline_md(r[3])}</div>
        </div>"""
        for r in data["baseplate_variants"] if len(r) >= 4
    )

    surg_html = "\n".join(f"        <li>{inline_md(b)}</li>" for b in data["surgical_bullets"])
    print_html = "\n".join(f"        <li>{inline_md(b)}</li>" for b in data["printing_bullets"])

    models_json = json.dumps(models, separators=(",", ":"))
    footer_brand = f"{data['eyebrow'].upper()} · {data['title'].upper()}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data['title'])} — {html.escape(data['doc_type'])}</title>
<style>
  @page {{ size: letter portrait; margin: 10mm 11mm 10mm 11mm; }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    background: #eef1f5; color: #161c24;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 13.5px; line-height: 1.48;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  .sheet {{
    width: min(1440px, calc(100vw - 24px));
    margin: 14px auto 34px auto;
    padding: 22px 26px 32px 26px;
    background: #ffffff;
    border: 1px solid #d5dce6;
    border-radius: 8px;
    box-shadow: 0 8px 28px rgba(18, 28, 42, 0.08);
  }}
  .print-only {{ display: none !important; }}
  .page-break {{ margin-top: 28px; padding-top: 22px; border-top: 1px solid #e2e8f0; }}

  .viewer-topbar-note {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    background: #f6f8fa; border: 1px solid #e2e7ee; border-radius: 5px;
    padding: 7px 12px; margin-bottom: 14px; font-size: 12px; color: #3c4654;
  }}
  .viewer-topbar-note a {{ font-weight: 700; color: #0f766e; border-bottom: 1px solid #99f6e4; text-decoration: none; }}

  .masthead {{
    display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 10px;
    border-bottom: 2px solid #161c24; padding-bottom: 10px; margin-bottom: 12px;
  }}
  .eyebrow {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;
    color: #c4701a; margin-bottom: 3px;
  }}
  h1 {{ margin: 0; font-size: 24px; line-height: 1.15; letter-spacing: -0.02em; color: #0f172a; }}
  .doc-meta {{
    text-align: right; font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px; color: #475569; line-height: 1.45;
  }}
  .lead {{ margin: 0 0 14px 0; font-size: 14px; color: #334155; max-width: 960px; }}
  h2 {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 12.5px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    color: #0f172a; border-bottom: 1.5px solid #cbd5e1; padding-bottom: 4px; margin: 18px 0 10px 0;
  }}

  .workbench {{
    border: 1px solid #bcc7d6; border-radius: 8px; overflow: hidden; background: #ffffff;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  }}
  .wb-main {{ display: flex; height: 610px; min-height: 520px; }}
  .wb-stage {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; background: radial-gradient(circle at 50% 42%, #f8fafc 0%, #e4eaf2 100%); }}
  .wb-topbar {{
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    padding: 8px 14px; background: #ffffff; border-bottom: 1px solid #d5dce6;
  }}
  .wb-title {{ font-size: 13px; font-weight: 700; color: #0f172a; }}
  .status-pill {{
    display: inline-flex; align-items: center; gap: 5px; padding: 2px 9px; border-radius: 999px;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px; font-weight: 700;
    white-space: nowrap;
  }}
  .status-pill.selected {{ background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }}
  .status-pill.review {{ background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }}
  .status-pill.draft {{ background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }}

  .canvas-wrap {{ position: relative; flex: 1 1 0; min-height: 0; }}
  #hero-canvas {{ display: block; width: 100%; height: 100%; cursor: grab; touch-action: none; }}
  #hero-canvas:active {{ cursor: grabbing; }}
  .hero-dock {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    padding: 7px 12px; background: #f1f5f9; border-top: 1px solid #cbd5e1;
  }}
  .dock-hint {{ font-size: 11.5px; color: #475569; }}

  .wb-inspector {{
    width: 318px; flex: 0 0 318px; background: #f8fafc; border-left: 1px solid #cbd5e1;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 11px; overflow-y: auto;
  }}
  .insp-group {{ display: flex; flex-direction: column; gap: 6px; }}
  .insp-head {{ display: flex; justify-content: space-between; align-items: center; }}
  .insp-label {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px;
    font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #475569;
  }}
  .insp-val {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; font-weight: 700; color: #0f172a; }}
  .insp-divider {{ height: 1px; background: #dbe3ee; }}

  .rig-picker {{ display: flex; flex-direction: column; gap: 6px; }}
  .rig-btn {{
    appearance: none; text-align: left; width: 100%; padding: 8px 10px;
    border: 1.5px solid #cbd5e1; border-radius: 6px; background: #ffffff; cursor: pointer;
    transition: all 0.12s ease; font-family: inherit;
  }}
  .rig-btn:hover {{ border-color: #64748b; background: #f8fafc; }}
  .rig-btn.active {{ border-color: #0f766e; background: #f0fdfa; box-shadow: 0 0 0 1px #0f766e; }}
  .rig-btn .rb-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
  .rig-btn .rb-name {{ font-size: 12.5px; font-weight: 700; color: #0f172a; }}
  .rig-btn .rb-sub {{ font-size: 11px; color: #475569; margin-top: 2px; }}

  .seg-track {{ display: inline-flex; background: #e2e8f0; padding: 2px; border-radius: 6px; gap: 2px; }}
  .seg-full {{ display: flex; width: 100%; }}
  .seg-full .seg-btn {{ flex: 1; }}
  .seg-btn {{
    appearance: none; border: none; background: transparent; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 700; padding: 5px 8px;
    border-radius: 4px; cursor: pointer; transition: all 0.12s ease;
  }}
  .seg-btn:hover {{ color: #0f172a; }}
  .seg-btn.on {{ background: #ffffff; color: #0f172a; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.14); }}
  .seg-btn.on-teal {{ background: #0f766e; color: #ffffff; }}

  .tbtn-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px; }}
  .tbtn {{
    appearance: none; border: 1px solid #cbd5e1; background: #ffffff; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 600; padding: 6px 8px;
    border-radius: 5px; cursor: pointer; transition: all 0.12s ease;
  }}
  .tbtn:hover {{ border-color: #64748b; color: #0f172a; }}
  .tbtn.on {{ background: #0f172a; border-color: #0f172a; color: #ffffff; }}

  input[type="range"].cad-range {{
    -webkit-appearance: none; appearance: none; width: 100%; height: 4px; border-radius: 999px;
    background: #cbd5e1; outline: none; cursor: pointer; margin: 4px 0;
  }}
  input[type="range"].cad-range::-webkit-slider-thumb {{
    -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%;
    background: #ffffff; border: 2px solid #0f766e; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.25);
  }}

  .cov-summary {{
    margin-top: auto; padding: 10px 12px; background: #ffffff; border: 1px solid #bcc7d6;
    border-radius: 7px; display: flex; flex-direction: column; gap: 6px;
  }}
  .cov-meta-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px 10px; }}
  .cov-stat-k {{ font-size: 10.5px; color: #64748b; font-weight: 600; }}
  .cov-stat-v {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.2px; font-weight: 700; color: #0f172a; margin-top: 1px; }}

  .legend-strip {{
    display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 14px;
    border-top: 1px solid #cbd5e1; background: #f8fafc; padding: 8px 14px; font-size: 11.5px; color: #334155;
  }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}

  figure {{ margin: 0; }}
  figure img {{ display: block; width: 100%; height: auto; background: #ffffff; }}
  figcaption {{ font-size: 12px; color: #4f5b69; margin-top: 6px; line-height: 1.4; }}

  .grid-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; align-items: start; }}
  .grid-cam-panel {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 18px; align-items: stretch; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 12.8px; }}
  th {{
    text-align: left; font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px;
    text-transform: uppercase; letter-spacing: 0.06em; color: #475569;
    border-bottom: 1.5px solid #161c24; padding: 5px 8px 5px 0;
  }}
  td {{ border-bottom: 1px solid #e6eaf0; padding: 6px 8px 6px 0; vertical-align: top; }}
  td.k {{ font-weight: 600; color: #0f172a; width: 34%; }}
  tr.cfg-row, tr.cam-row, tr.bom-row {{ cursor: pointer; transition: background 0.12s ease; }}
  tr.cfg-row:hover td, tr.cam-row:hover td, tr.bom-row:hover td {{ background: #f1f5f9; }}
  tr.cfg-row.selected td, tr.cam-row.selected td, tr.bom-row.selected td {{ background: #f0fdfa; }}
  .mono {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.3px; }}
  .num-badge {{
    display: inline-block; min-width: 22px; height: 20px; line-height: 20px; text-align: center;
    padding: 0 5px; border-radius: 999px; font-size: 10.5px; font-weight: 700; color: #ffffff; background: #1e293b;
  }}
  .bom-note {{ font-size: 12px; color: #475569; margin: 8px 0 0 0; padding: 6px 10px; background: #f8fafc; border-left: 3px solid #94a3b8; }}

  .sample-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .sample-card {{ border: 1px solid #cbd5e1; border-radius: 6px; overflow: hidden; background: #0f172a; }}
  .sample-bar {{
    display: flex; justify-content: space-between; align-items: center; padding: 6px 10px;
    background: #ffffff; border-bottom: 1px solid #e2e8f0; font-size: 12px; font-weight: 700; color: #0f172a;
  }}
  .sample-card video {{ display: block; width: 100%; max-height: 240px; background: #000000; }}

  .stage-card {{
    border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden;
    background: radial-gradient(circle at 50% 44%, #f8fafc 0%, #e4eaf2 100%);
    display: flex; flex-direction: column;
  }}
  #cam-module-canvas {{ display: block; width: 100%; height: 320px; cursor: grab; touch-action: none; }}
  #attach-canvas {{ display: block; width: 100%; height: 340px; cursor: grab; touch-action: none; }}
  #stl-canvas {{ display: block; width: 100%; height: 420px; cursor: grab; touch-action: none; }}
  .stage-bar {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px;
    padding: 7px 12px; background: #f1f5f9; border-top: 1px solid #cbd5e1;
  }}
  .vbtn {{
    appearance: none; border: 1px solid #cbd5e1; background: rgba(255, 255, 255, 0.94); color: #161c24;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11px; font-weight: 700;
    padding: 4px 9px; border-radius: 4px; cursor: pointer;
  }}
  .vbtn:hover {{ background: #ffffff; border-color: #0f172a; }}
  .vbtn.on {{ background: #0f766e; border-color: #0f766e; color: #ffffff; }}

  .step-cards-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px; }}
  .step-card {{
    appearance: none; text-align: left; border: 1px solid #d8dee6; border-radius: 6px;
    background: #fafbfc; padding: 9px 12px; cursor: pointer; font-family: inherit;
  }}
  .step-card.active {{ border-color: #0f766e; background: #f0fdfa; box-shadow: inset 0 0 0 1px #0f766e; }}
  .step-card .sc-title {{ font-size: 12.5px; font-weight: 700; color: #0f172a; margin-bottom: 2px; }}
  .step-card .sc-desc {{ font-size: 11.8px; color: #475569; }}

  .panel-headers-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 8px; text-align: center; }}
  .panel-headers-3 .col-title {{ font-size: 12.5px; font-weight: 700; color: #0f172a; }}
  .panel-headers-3 .col-file {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11px; color: #475569; }}
  .panel-headers-3 .col-sub {{ font-size: 11.8px; color: #475569; }}

  .orient-desc-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 8px; }}
  .step-print-col {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 5px; padding: 8px 10px; text-align: left; }}
  .step-print-col .col-title {{ font-size: 12.5px; font-weight: 700; color: #0f172a; margin-bottom: 2px; }}
  .step-print-col .col-sub {{ font-size: 12px; color: #334155; }}

  .compact-list {{ margin: 6px 0 0 0; padding-left: 18px; font-size: 13px; line-height: 1.48; color: #2c3540; }}
  .compact-list li {{ margin-bottom: 6px; }}

  .viewer-section {{ margin-top: 28px; padding-top: 18px; border-top: 2px solid #161c24; }}
  .viewer-picker-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; }}
  .stl-select {{
    flex: 1 1 320px; height: 35px; padding: 0 10px; border: 1.5px solid #94a3b8; border-radius: 6px;
    background: #ffffff; color: #0f172a; font-family: inherit; font-size: 12.5px; font-weight: 600;
  }}
  .viewer-meta {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    padding: 9px 12px; border-top: 1px solid #cbd5e1; background: #fafbfc; font-size: 12.2px;
  }}

  .page-footer {{
    margin-top: 14px; padding-top: 6px; border-top: 1px solid #d8dee6;
    display: flex; justify-content: space-between;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px; color: #64748b;
  }}

  @media screen and (max-width: 960px) {{
    .wb-main {{ flex-direction: column; height: auto; }}
    .canvas-wrap {{ height: 420px; }}
    .wb-inspector {{ width: 100%; flex: none; border-left: none; border-top: 1px solid #cbd5e1; }}
    .grid-two, .grid-cam-panel, .sample-grid, .step-cards-3, .panel-headers-3, .orient-desc-2 {{ grid-template-columns: 1fr; }}
  }}

  @media print {{
    html, body {{ background: #ffffff; font-size: 8.6pt; line-height: 1.36; }}
    .sheet {{ width: auto; max-width: none; margin: 0; padding: 0; border: none; box-shadow: none; }}
    .no-print {{ display: none !important; }}
    .print-only {{ display: block !important; }}
    .print-flex {{ display: flex !important; }}
    .print-page {{ display: flex; flex-direction: column; min-height: 248mm; }}
    .page-break {{ page-break-before: always; break-before: page; margin-top: 0; padding-top: 0; border-top: none; }}
    .masthead {{ padding-bottom: 5px; margin-bottom: 6px; }}
    h1 {{ font-size: 15.5pt; }}
    .lead {{ font-size: 8.6pt; margin-bottom: 6px; }}
    h2 {{ font-size: 8.2pt; margin: 7px 0 4px 0; }}
    .pdf-html-callout {{
      background: #f0fdfa; border: 1px solid #99f6e4; border-left: 3.5px solid #0f766e;
      border-radius: 4px; padding: 5px 9px; margin: 0 0 6px 0; font-size: 7.8pt; color: #134e4a;
    }}
    .fig1-img {{ max-height: 215px; object-fit: contain; }}
    .fig2-img {{ max-height: 165px; object-fit: contain; }}
    .fig3-img {{ max-height: 225px; object-fit: contain; }}
    .fig4-img {{ max-height: 145px; object-fit: contain; }}
    .fig5-img {{ max-height: 155px; object-fit: contain; }}
    .fig6-img {{ max-height: 155px; object-fit: contain; }}
    table {{ font-size: 7.4pt; }}
    td, th {{ padding: 2.5px 5px 2.5px 0; }}
    .grid-two {{ grid-template-columns: 1fr 1fr; gap: 12px; }}
    .panel-headers-3 {{ grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    .orient-desc-2 {{ grid-template-columns: 1fr 1fr; gap: 8px; }}
    .compact-list {{ font-size: 7.6pt; line-height: 1.32; }}
    .page-footer {{ margin-top: auto; font-size: 7pt; }}
    .sample-print-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .sample-print-card {{ border: 1px solid #cbd5e1; border-radius: 4px; overflow: hidden; }}
    .sample-print-card img {{ max-height: 100px; object-fit: cover; }}
    .sample-print-cap {{ display: flex; justify-content: space-between; padding: 3px 6px; font-size: 7.2pt; background: #f8fafc; }}
  }}
</style>
</head>
<body>
<div class="sheet">
  <div class="viewer-topbar-note no-print">
    <span>Drag: orbit · Right-drag: pan · Scroll: zoom · Switch tracker models, animal views &amp; cameras interactively</span>
    <span><a href="#configs-section">Configurations</a> · <a href="#sample-data">Sample Data</a> · <a href="#cameras-section">Camera Modules</a> · <a href="#bom-section">Parts List</a> · <a href="#attach-section">Attach &amp; Focus</a> · <a href="#interactive-3d">STL Inspector</a> · <a href="javascript:window.print()">Print PDF</a></span>
  </div>

  <!-- PAGE 1 -->
  <div class="print-page">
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

    <div class="pdf-html-callout print-only">
      <strong>Interactive 3D HTML Guide Available:</strong> Open <code>{SLUG}.html</code> offline in any browser to switch live between <strong>Mouse Single-Eye</strong>, <strong>Rat Dual-Eye (Binocular)</strong>, and <strong>Rat Eye + World</strong> configurations, toggle Mouse/Rat skull and body views, compare <strong>Pupil Core</strong> and <strong>OV9281</strong> camera modules, animate session attach/detach, and inspect all printable STL files.
    </div>

    <!-- FIG 1: SWAPPABLE THREE.JS PBR WORKBENCH -->
    <figure style="margin-bottom:10px;">
      <div class="workbench no-print">
        <div class="wb-main">
          <div class="wb-stage">
            <div class="wb-topbar">
              <span class="wb-title" id="hero-stage-title">Mouse · Single Eye — Skull View</span>
              <span class="status-pill selected" id="hero-status-pill">Selected</span>
            </div>
            <div class="canvas-wrap">
              <canvas id="hero-canvas"></canvas>
            </div>
            <div class="hero-dock">
              <span class="dock-hint">Drag: orbit · Right-drag: pan · Scroll: zoom</span>
              <div class="seg-track">
                <button type="button" class="seg-btn on" data-hero-v="iso">3/4 View</button>
                <button type="button" class="seg-btn" data-hero-v="front">Front</button>
                <button type="button" class="seg-btn" data-hero-v="side">Side</button>
                <button type="button" class="seg-btn" data-hero-v="top">Top</button>
                <button type="button" class="seg-btn" data-hero-v="rear">Rear</button>
                <button type="button" class="seg-btn" data-hero-v="reset">Reset</button>
              </div>
            </div>
          </div>

          <aside class="wb-inspector">
            <div class="insp-group">
              <div class="insp-head"><span class="insp-label">Eye Tracker Model</span></div>
              <div class="rig-picker" id="rig-picker">
                <button type="button" class="rig-btn active" data-rig="monocular_mouse_r19">
                  <div class="rb-top"><span class="rb-name">Mouse · Single Eye</span><span class="status-pill selected">Selected</span></div>
                  <div class="rb-sub">1 eye camera · 28.7 × 49.6 × 24.7 mm</div>
                </button>
                <button type="button" class="rig-btn" data-rig="binocular_rat_r43">
                  <div class="rb-top"><span class="rb-name">Rat · Dual Eye (Binocular)</span><span class="status-pill review">Review</span></div>
                  <div class="rb-sub">2 eye cameras (left + right) · 37.9 × 81.7 × 26.4 mm</div>
                </button>
                <button type="button" class="rig-btn" data-rig="eye_world_rat_w06">
                  <div class="rb-top"><span class="rb-name">Rat · Eye + World</span><span class="status-pill review">Review</span></div>
                  <div class="rb-sub">1 eye + 1 forward world camera · 33.3 × 60.9 × 30.5 mm</div>
                </button>
              </div>
            </div>

            <div class="insp-group">
              <div class="insp-head"><span class="insp-label">Animal Reference</span></div>
              <div class="seg-track seg-full" id="subject-mode">
                <button type="button" class="seg-btn on" data-subj="skull">Skull</button>
                <button type="button" class="seg-btn" data-subj="body">Full Animal</button>
                <button type="button" class="seg-btn" data-subj="none">Rig Only</button>
              </div>
            </div>

            <div class="insp-group">
              <div class="insp-head"><span class="insp-label">Show / Hide</span></div>
              <div class="tbtn-row">
                <button type="button" class="tbtn on" id="tog-cameras">Cameras</button>
                <button type="button" class="tbtn on" id="tog-axes">Sight Lines</button>
                <button type="button" class="tbtn on" id="tog-tether">Tether Cable</button>
                <button type="button" class="tbtn" id="tog-wire">Wireframe</button>
              </div>
            </div>

            <div class="insp-divider"></div>

            <div class="insp-group">
              <div class="insp-head">
                <span class="insp-label">Explode Parts</span>
                <span class="insp-val" id="hero-explode-val">0%</span>
              </div>
              <input id="hero-explode" class="cad-range" type="range" min="0" max="100" value="0">
            </div>

            <div class="cov-summary">
              <div class="cov-meta-grid">
                <div><div class="cov-stat-k">Species</div><div class="cov-stat-v" id="hud-species">Mouse</div></div>
                <div><div class="cov-stat-k">Cameras</div><div class="cov-stat-v" id="hud-cams">1 Eye Camera</div></div>
                <div><div class="cov-stat-k">Size (mm)</div><div class="cov-stat-v" id="hud-env">28.7 × 49.6 × 24.7</div></div>
                <div><div class="cov-stat-k">Revision</div><div class="cov-stat-v" id="hud-rev">Mouse R19</div></div>
              </div>
            </div>
          </aside>
        </div>

        <div class="legend-strip">
          <span class="legend-item"><span class="dot" style="background:#38424f;"></span>Carrier &amp; Captive Holders</span>
          <span class="legend-item"><span class="dot" style="background:#3375a8;"></span>Sensor Clips</span>
          <span class="legend-item"><span class="dot" style="background:#d17d24;"></span>Skull Baseplate</span>
          <span class="legend-item"><span class="dot" style="background:#176638;"></span>Camera PCBs &amp; Lens</span>
          <span class="legend-item"><span class="dot" style="background:#c2661f;"></span>Flex Ribbon</span>
          <span class="legend-item"><span class="dot" style="background:#e0381a;"></span>Eye Sight Line</span>
          <span class="legend-item"><span class="dot" style="background:#1a8fdb;"></span>World Sight Line</span>
        </div>
      </div>

      <div class="print-only">
        <img class="fig1-img" src="{embed_image(f1.get('Image', 'images/fig1-assembled.png'))}" alt="Assembled rodent eye tracker overview">
      </div>
      <figcaption><strong>Fig. 1</strong> — {inline_md(f1.get('Caption', ''))}</figcaption>
    </figure>

    <h2 id="configs-section">Rodent Eye-Tracker Configurations</h2>
    <table>
      <thead><tr><th>Configuration</th><th>Species</th><th>Cameras</th><th>Envelope</th><th>Selection &amp; Validation</th></tr></thead>
      <tbody>
{cfg_rows}
      </tbody>
    </table>

    <div class="grid-two" style="margin-top:8px;">
      <div>
        <h2>Mechanical &amp; Fabrication Specifications</h2>
        <table><tbody>
{spec_rows(data['mech_specs'])}
        </tbody></table>
      </div>
      <div>
        <h2 id="sample-data">Sample Data (Mouse Single Eye)</h2>
        <div class="sample-grid no-print">
          <div class="sample-card">
            <div class="sample-bar"><span>Eye Camera View</span><a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" target="_blank" rel="noopener">MP4 &#8599;</a></div>
            <video controls playsinline loop muted preload="metadata" poster="{embed_image('images/sample-eye-poster.jpg')}">
              <source src="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" type="video/mp4">
            </video>
          </div>
          <div class="sample-card">
            <div class="sample-bar"><span>External Arena View</span><a href="https://shop.freemocap.org/sfn/animal-mouse-external.mp4" target="_blank" rel="noopener">MP4 &#8599;</a></div>
            <video controls playsinline loop muted preload="metadata" poster="{embed_image('images/sample-external-poster.jpg')}">
              <source src="https://shop.freemocap.org/sfn/animal-mouse-external.mp4" type="video/mp4">
            </video>
          </div>
        </div>
        <div class="print-only">
          <div class="sample-print-grid">
            <div class="sample-print-card">
              <img src="{embed_image('images/sample-eye-poster.jpg')}" alt="Eye camera sample">
              <div class="sample-print-cap"><strong>Eye Camera</strong><a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4">MP4 &#8599;</a></div>
            </div>
            <div class="sample-print-card">
              <img src="{embed_image('images/sample-external-poster.jpg')}" alt="External camera sample">
              <div class="sample-print-cap"><strong>External View</strong><a href="https://shop.freemocap.org/sfn/animal-mouse-external.mp4">MP4 &#8599;</a></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="page-footer print-only print-flex">
      <span>{html.escape(footer_brand)}</span>
      <span>ALL DIMENSIONS IN {html.escape(data['units'].upper())} · PAGE 1 / 3</span>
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
      <div class="doc-meta">
        {html.escape(data['doc_type'].upper())}<br>
        UNITS: {html.escape(data['units'].upper())} · PAGE 2 / 3
      </div>
    </div>

    <h2 id="cameras-section">Swappable Camera Modules</h2>
    <div class="grid-cam-panel">
      <div class="stage-card no-print">
        <div class="wb-topbar">
          <span class="wb-title" id="cam-mod-title">Pupil Core Eye Camera</span>
          <span class="status-pill selected" id="cam-mod-pill">Standard COTS</span>
        </div>
        <canvas id="cam-module-canvas"></canvas>
        <div class="stage-bar">
          <div class="seg-track" id="cam-mod-picker">
            <button type="button" class="seg-btn on-teal" data-cam-mod="pupil_core_r08">Pupil Core Eye</button>
            <button type="button" class="seg-btn" data-cam-mod="ov9281_r11">OV9281 Slim-Flex</button>
          </div>
          <label style="font-size:11.5px;display:inline-flex;align-items:center;gap:6px;">
            Explode <input id="cam-mod-explode" type="range" min="0" max="100" value="0" style="width:90px;">
          </label>
        </div>
      </div>
      <div>
        <table>
          <thead><tr><th>Camera Module</th><th>Sensor &amp; Optics</th><th>Envelope</th><th>Status</th></tr></thead>
          <tbody>
{cam_rows}
          </tbody>
        </table>
        <figure style="margin-top:10px;">
          <img class="fig2-img" src="{embed_image(f2.get('Image', 'images/fig2-orthographic.png'))}" alt="Multiview orthographic dimensions">
          <figcaption><strong>Fig. 2</strong> — {inline_md(f2.get('Caption', ''))}</figcaption>
        </figure>
      </div>
    </div>

    <h2 id="bom-section">Included STL Parts Across All Three Models</h2>
    <div class="grid-two">
      <figure>
        <img class="fig3-img" src="{embed_image(f3.get('Image', 'images/fig3-exploded.png'))}" alt="Exploded assembly">
        <figcaption><strong>Fig. 3</strong> — {inline_md(f3.get('Caption', ''))}</figcaption>
      </figure>
      <div>
        <table>
          <thead><tr><th>#</th><th>Variant</th><th>Component &amp; STL File</th><th>Notes</th></tr></thead>
          <tbody>
{bom_rows}
          </tbody>
        </table>
        <p class="bom-note">{inline_md(data['bom_note'])}</p>
      </div>
    </div>

    <div class="page-footer print-only print-flex">
      <span>{html.escape(footer_brand)}</span>
      <span>ALL DIMENSIONS IN {html.escape(data['units'].upper())} · PAGE 2 / 3</span>
    </div>
  </div>

  <!-- PAGE 3 -->
  <div class="page-break"></div>
  <div class="print-page">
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

    <h2 id="attach-section">Session Attach &amp; Detach &amp; Baseplate Interface</h2>
    <div class="grid-two">
      <figure>
        <div class="no-print stage-card">
          <div class="wb-topbar">
            <span class="wb-title">Session Attach &amp; Detach</span>
            <span class="mono" style="font-size:11px;color:#475569;">5° Dovetail + M2 Set Screw</span>
          </div>
          <canvas id="attach-canvas"></canvas>
          <div class="stage-bar">
            <div style="display:inline-flex;align-items:center;gap:7px;">
              <button type="button" class="vbtn on" id="attach-play">Pause</button>
              <span class="mono">Detached</span>
              <input id="attach-slider" type="range" min="0" max="100" value="45" style="width:130px;">
              <span class="mono">Locked</span>
            </div>
            <button type="button" class="vbtn" id="attach-reset">Reset View</button>
          </div>
        </div>
        <div class="step-cards-3 no-print" id="attach-step-cards">
{step_cards_html}
        </div>
        <div class="print-only">
          <img class="fig5-img" src="{embed_image(f5.get('Image', 'images/fig5-attach-detach.png'))}" alt="Session attach and detach">
          <div class="panel-headers-3">{step_print_html}</div>
        </div>
        <figcaption><strong>Fig. 5</strong> — {inline_md(f5.get('Caption', ''))}</figcaption>
      </figure>

      <div>
        <figure style="margin-bottom:8px;">
          <img class="fig4-img" src="{embed_image(f4.get('Image', 'images/fig4-baseplate.png'))}" alt="Baseplate variants">
          <div class="panel-headers-3">
{bp_cols_html}
          </div>
          <figcaption><strong>Fig. 4</strong> — {inline_md(f4.get('Caption', ''))}</figcaption>
        </figure>
        <figure>
          <img class="fig6-img" src="{embed_image(f6.get('Image', 'images/fig6-orient-focus.png'))}" alt="Camera orientation and M4 focus">
          <div class="orient-desc-2">
{orient_cols_html}
          </div>
          <figcaption><strong>Fig. 6</strong> — {inline_md(f6.get('Caption', ''))}</figcaption>
        </figure>
      </div>
    </div>

    <div class="grid-two" style="margin-top:10px;">
      <div>
        <h2>Skull Attachment &amp; Baseplating</h2>
        <ul class="compact-list">
{surg_html}
        </ul>
      </div>
      <div>
        <h2>3D Printing &amp; Verification Notes</h2>
        <ul class="compact-list">
{print_html}
        </ul>
      </div>
    </div>

    <div class="page-footer">
      <span>{html.escape(footer_brand)}</span>
      <span>{SLUG.upper()} (.HTML · .PDF · .MD) · STLS/</span>
    </div>
  </div>

  <!-- INTERACTIVE MULTI-VARIANT STL INSPECTOR (Screen-only) -->
  <section id="interactive-3d" class="viewer-section no-print">
    <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
      <span class="mono" style="font-size:13px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;">Printable STL Inspector</span>
      <span style="font-size:12px;color:#475569;">Filter by model or select any STL · Drag to orbit · Scroll to zoom</span>
    </div>
    <div class="viewer-picker-row">
      <div class="seg-track" id="stl-variant-filter">
        <button type="button" class="seg-btn on-teal" data-vf="all">All ({len(models)})</button>
        <button type="button" class="seg-btn" data-vf="monocular">Mouse Single Eye</button>
        <button type="button" class="seg-btn" data-vf="binocular">Rat Dual Eye</button>
        <button type="button" class="seg-btn" data-vf="eye_world">Rat Eye + World</button>
      </div>
      <select id="stl-select" class="stl-select"></select>
      <button type="button" class="vbtn" id="stl-prev">&larr; Prev</button>
      <button type="button" class="vbtn" id="stl-next">Next &rarr;</button>
      <button type="button" class="vbtn" id="stl-wire">Wireframe</button>
      <button type="button" class="vbtn" id="stl-reset">Reset View</button>
    </div>
    <div class="stage-card">
      <canvas id="stl-canvas"></canvas>
      <div class="viewer-meta">
        <span id="vm-desc"></span>
        <span class="mono" id="vm-stats"></span>
      </div>
    </div>
  </section>
</div>

<script>{three_js}</script>
<script id="scene-data" type="application/json">{scene_json}</script>
<script id="stl-data" type="application/json">{models_json}</script>
<script>
(function() {{
  const THREE = window.THREE;
  const OrbitControls = window.OrbitControls;
  const RoomEnvironment = window.RoomEnvironment;
  if (!THREE || !OrbitControls) return;

  const SCENE_DATA = JSON.parse(document.getElementById("scene-data").textContent);
  const STL_MODELS = JSON.parse(document.getElementById("stl-data").textContent);

  async function decompressInt16(b64) {{
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const ds = new DecompressionStream("deflate");
    const writer = ds.writable.getWriter();
    writer.write(bytes);
    writer.close();
    const buf = await new Response(ds.readable).arrayBuffer();
    return new Int16Array(buf);
  }}

  // Convert CAD Z-up [x, y, z] -> Three.js Y-up [x, z, -y]
  async function buildSubmeshGeometry(sm) {{
    const q = await decompressInt16(sm.b64);
    const n = sm.n;
    const glPos = new Float32Array(n * 9);
    const [ox, oy, oz] = sm.min;
    const s = sm.invScale;
    for (let i = 0; i < n * 9; i += 3) {{
      const cx = ox + q[i] * s;
      const cy = oy + q[i + 1] * s;
      const cz = oz + q[i + 2] * s;
      glPos[i]     =  cx;
      glPos[i + 1] =  cz;
      glPos[i + 2] = -cy;
    }}
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(glPos, 3));
    geo.computeVertexNormals();
    return geo;
  }}

  function decodeAnimalMesh(aRec) {{
    const binP = atob(aRec.pos_b64);
    const bytesP = new Uint8Array(binP.length);
    for (let i = 0; i < binP.length; i++) bytesP[i] = binP.charCodeAt(i);
    const posCAD = new Float32Array(bytesP.buffer);
    const glPos = new Float32Array(posCAD.length);
    for (let i = 0; i < posCAD.length; i += 3) {{
      // Rotate rat body -90 deg around Z so nose faces +X (matching skull), then CAD Z-up -> GL Y-up
      const rx = -posCAD[i + 1];
      const ry =  posCAD[i];
      const rz =  posCAD[i + 2];
      glPos[i]     =  rx;
      glPos[i + 1] =  rz;
      glPos[i + 2] = -ry;
    }}
    const binI = atob(aRec.idx_b64);
    const bytesI = new Uint8Array(binI.length);
    for (let i = 0; i < binI.length; i++) bytesI[i] = binI.charCodeAt(i);
    const idxArr = aRec.idx_type === "u32" ? new Uint32Array(bytesI.buffer) : new Uint16Array(bytesI.buffer);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(glPos, 3));
    geo.setIndex(new THREE.BufferAttribute(idxArr, 1));
    geo.computeVertexNormals();
    // Place rat head close to RatDesignSkull (nose at X=+30.6, dorsal top at Z=0.4)
    geo.translate(-42, -62, 0);
    const mat = new THREE.MeshStandardMaterial({{
      color: new THREE.Color(aRec.color || "#bfb5a6"),
      roughness: 0.72, metalness: 0.02, transparent: true, opacity: 0.88,
    }});
    return new THREE.Mesh(geo, mat);
  }}

  function makeViewport(canvas) {{
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    const scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(renderer);
    if (RoomEnvironment) {{
      scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    }}
    const camera = new THREE.PerspectiveCamera(36, 1, 0.2, 3000);
    const controls = new OrbitControls(camera, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    scene.add(new THREE.AmbientLight(0xffffff, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 1.15);
    key.position.set(120, 180, 140);
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xdce8f8, 0.55);
    fill.position.set(-140, 90, -120);
    scene.add(fill);
    const root = new THREE.Group();
    scene.add(root);

    function resize() {{
      const w = canvas.clientWidth || 640;
      const h = canvas.clientHeight || 420;
      const pw = Math.round(w * renderer.getPixelRatio());
      const ph = Math.round(h * renderer.getPixelRatio());
      if (canvas.width !== pw || canvas.height !== ph) {{
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
      }}
    }}

    function frameObject(obj, viewDir) {{
      const box = new THREE.Box3();
      obj.updateMatrixWorld(true);
      obj.traverse(ch => {{
        if (ch.isMesh && ch.visible) box.expandByObject(ch);
      }});
      if (box.isEmpty()) box.setFromObject(obj);
      if (box.isEmpty()) return;
      const center = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3());
      const radius = Math.max(size.length() * 0.5, 5);
      const dir = (viewDir || new THREE.Vector3(1.15, 0.85, 1.25)).clone().normalize();
      const dist = radius / Math.sin(THREE.MathUtils.degToRad(camera.fov * 0.5)) * 1.12;
      controls.target.copy(center);
      camera.position.copy(center).addScaledVector(dir, dist);
      controls.update();
    }}

    return {{ renderer, scene, camera, controls, root, resize, frameObject }};
  }}

  function makeMaterial(sm) {{
    const c = sm.color || [0.5, 0.55, 0.6];
    const isAxis = sm.role === "optical_axis" || sm.id === "optical_axis";
    const isAnatomy = sm.role === "anatomy" || (sm.id && (sm.id.includes("skull") || sm.id.includes("body") || sm.id.includes("sclera") || sm.id.includes("cornea") || sm.id.includes("pupil")));
    return new THREE.MeshStandardMaterial({{
      color: new THREE.Color().setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace),
      roughness: isAxis ? 0.25 : (isAnatomy ? 0.68 : 0.40),
      metalness: isAxis ? 0.10 : (isAnatomy ? 0.04 : 0.16),
      emissive: isAxis ? new THREE.Color(c[0] * 0.35, c[1] * 0.35, c[2] * 0.35) : new THREE.Color(0x000000),
      transparent: (sm.alpha !== undefined && sm.alpha < 1.0),
      opacity: sm.alpha !== undefined ? sm.alpha : 1.0,
    }});
  }}

  const RIG_META = {{
    monocular_mouse_r19: {{
      title: "Mouse · Single Eye",
      badge: "Selected",
      badgeClass: "selected",
      species: "Mouse",
      cams: "1 Eye Camera",
      env: "28.7 × 49.6 × 24.7",
      rev: "Mouse R19",
    }},
    binocular_rat_r43: {{
      title: "Rat · Dual Eye (Binocular)",
      badge: "Review",
      badgeClass: "review",
      species: "Rat",
      cams: "2 Eye Cameras",
      env: "37.9 × 81.7 × 26.4",
      rev: "Rat R43",
    }},
    eye_world_rat_w06: {{
      title: "Rat · Eye + World",
      badge: "Review",
      badgeClass: "review",
      species: "Rat",
      cams: "1 Eye + 1 World",
      env: "33.3 × 60.9 × 30.5",
      rev: "Rat W06",
    }},
  }};

  const heroVP = makeViewport(document.getElementById("hero-canvas"));
  const camVP = makeViewport(document.getElementById("cam-module-canvas"));
  const attachVP = makeViewport(document.getElementById("attach-canvas"));
  const stlVP = makeViewport(document.getElementById("stl-canvas"));

  const heroCache = {{}};
  let activeRig = "monocular_mouse_r19";
  let subjectMode = "skull";
  let showCameras = true;
  let showAxes = true;
  let showTether = true;
  let showWire = false;
  let heroExplode = 0;

  async function loadRigGroup(rigId) {{
    if (heroCache[rigId]) return heroCache[rigId];
    const rigData = SCENE_DATA.rigs[rigId];
    const grp = new THREE.Group();
    const entries = [];
    for (const sm of rigData.parts) {{
      if (sm.scenes && sm.scenes.length === 1 && sm.scenes[0] === "orient") continue;
      const geo = await buildSubmeshGeometry(sm);
      const mat = makeMaterial(sm);
      const mesh = new THREE.Mesh(geo, mat);
      const id = sm.id || "";
      const role = sm.role || (
        id.startsWith("mouse_") ? "body_anatomy" :
        ["skull", "sclera", "cornea"].includes(id) ? "skull_anatomy" :
        id.startsWith("tether_") ? "tether" :
        id.includes("optical_axis") ? "optical_axis" :
        ["pcb", "jst", "lens", "ir_leds", "ribbon"].includes(id) ? "camera" :
        "hardware"
      );
      const e = sm.explode || [0, 0, 0];
      // Convert explode vector from CAD Z-up to GL Y-up
      mesh.userData = {{ id, role, explodeGL: [e[0], e[2], -e[1]] }};
      grp.add(mesh);
      entries.push(mesh);
    }}
    if (rigId !== "monocular_mouse_r19" && SCENE_DATA.animals && SCENE_DATA.animals.rat) {{
      const ratMesh = decodeAnimalMesh(SCENE_DATA.animals.rat);
      ratMesh.userData = {{ id: "rat_body_ref", role: "body_anatomy", explodeGL: [0, 0, 0] }};
      grp.add(ratMesh);
      entries.push(ratMesh);
    }}
    heroCache[rigId] = {{ group: grp, entries }};
    return heroCache[rigId];
  }}

  function applyHeroState() {{
    const cached = heroCache[activeRig];
    if (!cached) return;
    const t = heroExplode / 100.0;
    for (const mesh of cached.entries) {{
      const r = mesh.userData.role;
      let vis = true;
      if (r === "body_anatomy") vis = (subjectMode === "body");
      else if (r === "skull_anatomy" || r === "anatomy") vis = (subjectMode === "skull");
      else if (r === "camera") vis = showCameras;
      else if (r === "optical_axis") vis = showAxes;
      else if (r === "tether") vis = showTether && (subjectMode === "body");
      mesh.visible = vis;
      mesh.material.wireframe = showWire;
      const e = mesh.userData.explodeGL || [0, 0, 0];
      mesh.position.set(e[0] * t, e[1] * t, e[2] * t);
    }}
  }}

  async function selectRig(rigId, refit = true) {{
    activeRig = rigId;
    while (heroVP.root.children.length) heroVP.root.remove(heroVP.root.children[0]);
    const cached = await loadRigGroup(rigId);
    heroVP.root.add(cached.group);
    applyHeroState();
    const m = RIG_META[rigId];
    const subjLabel = subjectMode === "body" ? "Full Animal" : (subjectMode === "skull" ? "Skull View" : "Hardware Only");
    document.getElementById("hero-stage-title").textContent = `${{m.title}} — ${{subjLabel}}`;
    const pill = document.getElementById("hero-status-pill");
    pill.textContent = m.badge;
    pill.className = `status-pill ${{m.badgeClass}}`;
    document.getElementById("hud-species").textContent = m.species;
    document.getElementById("hud-cams").textContent = m.cams;
    document.getElementById("hud-env").textContent = m.env;
    document.getElementById("hud-rev").textContent = m.rev;
    document.querySelectorAll("#rig-picker .rig-btn").forEach(b => b.classList.toggle("active", b.dataset.rig === rigId));
    document.querySelectorAll("tr.cfg-row").forEach(tr => tr.classList.toggle("selected", tr.dataset.rig === rigId));
    if (refit) heroVP.frameObject(cached.group, new THREE.Vector3(1.15, 0.85, 1.25));
  }}

  document.querySelectorAll("#rig-picker .rig-btn").forEach(btn => {{
    btn.addEventListener("click", () => selectRig(btn.dataset.rig, true));
  }});
  document.querySelectorAll("tr.cfg-row").forEach(tr => {{
    tr.addEventListener("click", () => {{ selectRig(tr.dataset.rig, true); window.scrollTo({{ top: 0, behavior: "smooth" }}); }});
  }});
  document.querySelectorAll("tr.bom-row").forEach(tr => {{
    tr.addEventListener("click", () => {{ selectRig(tr.dataset.variant, true); window.scrollTo({{ top: 0, behavior: "smooth" }}); }});
  }});
  document.querySelectorAll("#subject-mode .seg-btn").forEach(btn => {{
    btn.addEventListener("click", () => {{
      subjectMode = btn.dataset.subj;
      document.querySelectorAll("#subject-mode .seg-btn").forEach(b => b.classList.toggle("on", b === btn));
      selectRig(activeRig, true);
    }});
  }});
  document.getElementById("tog-cameras").addEventListener("click", e => {{ showCameras = !showCameras; e.target.classList.toggle("on", showCameras); applyHeroState(); }});
  document.getElementById("tog-axes").addEventListener("click", e => {{ showAxes = !showAxes; e.target.classList.toggle("on", showAxes); applyHeroState(); }});
  document.getElementById("tog-tether").addEventListener("click", e => {{ showTether = !showTether; e.target.classList.toggle("on", showTether); applyHeroState(); }});
  document.getElementById("tog-wire").addEventListener("click", e => {{ showWire = !showWire; e.target.classList.toggle("on", showWire); applyHeroState(); }});
  document.getElementById("hero-explode").addEventListener("input", e => {{
    heroExplode = Number(e.target.value);
    document.getElementById("hero-explode-val").textContent = `${{heroExplode}}%`;
    applyHeroState();
  }});

  const VIEW_DIRS = {{
    iso: new THREE.Vector3(1.15, 0.85, 1.25),
    front: new THREE.Vector3(1, 0.12, 0),
    side: new THREE.Vector3(0, 0.12, 1),
    top: new THREE.Vector3(0.05, 1, 0.05),
    rear: new THREE.Vector3(-1, 0.25, 0),
    reset: new THREE.Vector3(1.15, 0.85, 1.25),
  }};
  document.querySelectorAll("[data-hero-v]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      document.querySelectorAll("[data-hero-v]").forEach(b => b.classList.toggle("on", b === btn));
      const cached = heroCache[activeRig];
      if (cached) heroVP.frameObject(cached.group, VIEW_DIRS[btn.dataset.heroV]);
    }});
  }});

  // Swappable Camera Module Explorer
  const camCache = {{}};
  let activeCamMod = "pupil_core_r08";
  let camModExplode = 0;

  async function selectCamModule(cid) {{
    activeCamMod = cid;
    while (camVP.root.children.length) camVP.root.remove(camVP.root.children[0]);
    if (!camCache[cid]) {{
      const cd = SCENE_DATA.cameras[cid];
      const grp = new THREE.Group();
      const entries = [];
      for (const sm of cd.parts) {{
        const geo = await buildSubmeshGeometry(sm);
        const mesh = new THREE.Mesh(geo, makeMaterial(sm));
        const e = sm.explode || [0, 0, 0];
        mesh.userData = {{ explodeGL: [e[0], e[2], -e[1]] }};
        grp.add(mesh);
        entries.push(mesh);
      }}
      camCache[cid] = {{ group: grp, entries, meta: cd }};
    }}
    const c = camCache[cid];
    camVP.root.add(c.group);
    applyCamExplode();
    camVP.frameObject(c.group, new THREE.Vector3(1.1, 0.8, 1.2));
    document.getElementById("cam-mod-title").textContent = cid === "pupil_core_r08" ? "Pupil Core Eye Camera" : "OV9281 Slim-Flex Prototype";
    const pill = document.getElementById("cam-mod-pill");
    pill.textContent = cid === "pupil_core_r08" ? "Standard COTS" : "Open-HW Draft";
    pill.className = `status-pill ${{cid === "pupil_core_r08" ? "selected" : "draft"}}`;
    document.querySelectorAll("#cam-mod-picker .seg-btn").forEach(b => b.classList.toggle("on-teal", b.dataset.camMod === cid));
    document.querySelectorAll("tr.cam-row").forEach(tr => tr.classList.toggle("selected", tr.dataset.cam === cid));
  }}

  function applyCamExplode() {{
    const c = camCache[activeCamMod];
    if (!c) return;
    const t = camModExplode / 100.0;
    for (const m of c.entries) {{
      const e = m.userData.explodeGL || [0, 0, 0];
      m.position.set(e[0] * t, e[1] * t, e[2] * t);
    }}
  }}
  document.querySelectorAll("#cam-mod-picker .seg-btn").forEach(b => b.addEventListener("click", () => selectCamModule(b.dataset.camMod)));
  document.querySelectorAll("tr.cam-row").forEach(tr => tr.addEventListener("click", () => selectCamModule(tr.dataset.cam)));
  document.getElementById("cam-mod-explode").addEventListener("input", e => {{ camModExplode = Number(e.target.value); applyCamExplode(); }});

  // Session Attach & Detach PBR Animation (Mouse R19 kinematics in GL Y-up space)
  let attachPlaying = true;
  let attachPct = 45;
  let attachDir = 1;
  const attachEntries = [];
  let attachKin = null;

  async function initAttachScene() {{
    const mono = SCENE_DATA.rigs.monocular_mouse_r19;
    attachKin = mono.kinematics || null;
    const grp = new THREE.Group();
    for (const sm of mono.parts) {{
      if (!sm.scenes || !sm.scenes.includes("attach")) continue;
      const geo = await buildSubmeshGeometry(sm);
      const mesh = new THREE.Mesh(geo, makeMaterial(sm));
      mesh.userData = {{ id: sm.id }};
      grp.add(mesh);
      attachEntries.push(mesh);
    }}
    attachVP.root.add(grp);
    applyAttachPose(attachPct);
    attachVP.frameObject(grp, new THREE.Vector3(-0.9, 0.75, 1.25));
  }}

  function applyAttachPose(pct) {{
    if (!attachKin) return;
    const u = Math.max(0, Math.min(1, pct / 100));
    const s1 = attachKin.s1_end || 0.35;
    const s2 = attachKin.s2_end || 0.75;
    let deg = 0, dx = 0, dz = 0, screwBack = 0;
    if (u < s1) {{
      const f = u / s1;
      deg = attachKin.deg3 + (attachKin.deg2 - attachKin.deg3) * f;
      dx = attachKin.dx3 * (1 - f);
      dz = attachKin.dz3 * (1 - f);
      screwBack = attachKin.screw_retract_mm;
    }} else if (u < s2) {{
      const f = (u - s1) / (s2 - s1);
      deg = attachKin.deg2 * (1 - f);
      screwBack = attachKin.screw_retract_mm;
    }} else {{
      const f = (u - s2) / (1 - s2);
      screwBack = attachKin.screw_retract_mm * (1 - f);
    }}
    // CAD [x,y,z] -> GL [x, z, -y]; CAD rotation around +Y maps to GL rotation around -Z
    const pCAD = attachKin.pivot_cad;
    const piv = new THREE.Vector3(pCAD[0], pCAD[2], -pCAD[1]);
    const aCAD = attachKin.bore_axis_cad;
    const axis = new THREE.Vector3(aCAD[0], aCAD[2], -aCAD[1]).normalize();
    const rad = -THREE.MathUtils.degToRad(deg);
    const rotM = new THREE.Matrix4()
      .makeTranslation(piv.x + dx, piv.y + dz, piv.z)
      .multiply(new THREE.Matrix4().makeRotationZ(rad))
      .multiply(new THREE.Matrix4().makeTranslation(-piv.x, -piv.y, -piv.z));
    const movable = new Set(attachKin.movable_ids || []);
    for (const m of attachEntries) {{
      m.matrixAutoUpdate = false;
      if (movable.has(m.userData.id)) {{
        m.matrix.copy(rotM);
      }} else if (m.userData.id === "set_screw") {{
        m.matrix.makeTranslation(-axis.x * screwBack, -axis.y * screwBack, -axis.z * screwBack);
      }} else {{
        m.matrix.identity();
      }}
      m.matrixWorldNeedsUpdate = true;
    }}
    const activeStep = u < s1 ? "1" : (u < s2 ? "2" : "3");
    document.querySelectorAll("#attach-step-cards .step-card").forEach(c => c.classList.toggle("active", c.dataset.step === activeStep));
  }}

  document.getElementById("attach-slider").addEventListener("input", e => {{
    attachPlaying = false;
    document.getElementById("attach-play").classList.remove("on");
    document.getElementById("attach-play").textContent = "Play";
    attachPct = Number(e.target.value);
    applyAttachPose(attachPct);
  }});
  document.getElementById("attach-play").addEventListener("click", e => {{
    attachPlaying = !attachPlaying;
    e.target.classList.toggle("on", attachPlaying);
    e.target.textContent = attachPlaying ? "Pause" : "Play";
  }});
  document.getElementById("attach-reset").addEventListener("click", () => {{
    attachVP.frameObject(attachVP.root, new THREE.Vector3(-0.9, 0.75, 1.25));
  }});
  document.querySelectorAll("#attach-step-cards .step-card").forEach(card => {{
    card.addEventListener("click", () => {{
      attachPlaying = false;
      document.getElementById("attach-play").classList.remove("on");
      document.getElementById("attach-play").textContent = "Play";
      attachPct = Number(card.dataset.pct);
      document.getElementById("attach-slider").value = String(attachPct);
      applyAttachPose(attachPct);
    }});
  }});

  // Multi-Variant STL Inspector
  let stlFilter = "all";
  let filteredModels = STL_MODELS.slice();
  let stlIdx = 0;
  let stlWire = false;
  const stlCache = {{}};
  const stlSelect = document.getElementById("stl-select");

  function populateStlSelect() {{
    filteredModels = stlFilter === "all" ? STL_MODELS.slice() : STL_MODELS.filter(m => m.variant === stlFilter);
    stlSelect.innerHTML = "";
    filteredModels.forEach((m, i) => {{
      const opt = document.createElement("option");
      opt.value = String(i);
      opt.textContent = `${{m.label}} (${{m.size}})`;
      stlSelect.appendChild(opt);
    }});
    stlIdx = 0;
    if (filteredModels.length) showStl(0);
  }}

  async function showStl(idx) {{
    stlIdx = (idx + filteredModels.length) % filteredModels.length;
    stlSelect.value = String(stlIdx);
    const m = filteredModels[stlIdx];
    while (stlVP.root.children.length) stlVP.root.remove(stlVP.root.children[0]);
    if (!stlCache[m.id]) {{
      const grp = new THREE.Group();
      for (const sm of m.submeshes) {{
        const geo = await buildSubmeshGeometry(sm);
        grp.add(new THREE.Mesh(geo, makeMaterial(sm)));
      }}
      stlCache[m.id] = grp;
    }}
    const grp = stlCache[m.id];
    grp.traverse(o => {{ if (o.isMesh) o.material.wireframe = stlWire; }});
    stlVP.root.add(grp);
    stlVP.frameObject(grp, new THREE.Vector3(1.1, 0.85, 1.2));
    document.getElementById("vm-desc").textContent = `${{m.desc}} (${{m.file}})`;
    document.getElementById("vm-stats").textContent = `${{m.size}} · ${{m.volume}} · ${{m.triangles.toLocaleString()}} tris`;
  }}

  document.querySelectorAll("#stl-variant-filter .seg-btn").forEach(btn => {{
    btn.addEventListener("click", () => {{
      stlFilter = btn.dataset.vf;
      document.querySelectorAll("#stl-variant-filter .seg-btn").forEach(b => b.classList.toggle("on-teal", b === btn));
      populateStlSelect();
    }});
  }});
  stlSelect.addEventListener("change", () => showStl(Number(stlSelect.value)));
  document.getElementById("stl-prev").addEventListener("click", () => showStl(stlIdx - 1));
  document.getElementById("stl-next").addEventListener("click", () => showStl(stlIdx + 1));
  document.getElementById("stl-wire").addEventListener("click", e => {{
    stlWire = !stlWire;
    e.target.classList.toggle("on", stlWire);
    stlVP.root.traverse(o => {{ if (o.isMesh) o.material.wireframe = stlWire; }});
  }});
  document.getElementById("stl-reset").addEventListener("click", () => stlVP.frameObject(stlVP.root, new THREE.Vector3(1.1, 0.85, 1.2)));

  let lastTs = performance.now();
  function animate(now) {{
    requestAnimationFrame(animate);
    const dt = Math.min(0.05, (now - lastTs) / 1000);
    lastTs = now;
    if (attachPlaying && attachKin) {{
      attachPct += attachDir * dt * 26;
      if (attachPct >= 100) {{ attachPct = 100; attachDir = -1; }}
      else if (attachPct <= 0) {{ attachPct = 0; attachDir = 1; }}
      document.getElementById("attach-slider").value = String(Math.round(attachPct));
      applyAttachPose(attachPct);
    }}
    for (const vp of [heroVP, camVP, attachVP, stlVP]) {{
      vp.resize();
      vp.controls.update();
      vp.renderer.render(vp.scene, vp.camera);
    }}
  }}

  (async function boot() {{
    await selectRig("monocular_mouse_r19", true);
    await selectCamModule("pupil_core_r08");
    await initAttachScene();
    populateStlSelect();
    window.__GUIDE_READY = true;
    requestAnimationFrame(animate);
  }})();
}})();
</script>
</body>
</html>
"""


def build_pdf() -> bool:
    return _build_pdf(HTML_PATH, PDF_PATH, prefix="fmc_rodent_et_pdf_", timeout=90)


def build_zip() -> None:
    _build_zip(ROOT, ZIP_PATH, SLUG, exclude_files={Path(__file__).name})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF generation")
    ap.add_argument("--no-zip", action="store_true", help="Skip ZIP packaging")
    args = ap.parse_args()

    md_text = README_PATH.read_text(encoding="utf-8")
    data = parse_readme(md_text)
    models = build_viewer_models()
    scene_json = SCENE_PATH.read_text(encoding="utf-8") if SCENE_PATH.exists() else '{"rigs":{},"cameras":{}}'
    three_js = load_three_bundle()
    html_out = render_html(data, models, scene_json, three_js)
    HTML_PATH.write_text(html_out, encoding="utf-8")
    print(
        f"Wrote {HTML_PATH.name} ({HTML_PATH.stat().st_size:,} bytes, "
        f"Three.js r170 PBR · 3 swappable rigs · 2 swappable cameras · {len(models)} STLs)"
    )

    if not args.no_pdf:
        if not build_pdf():
            return 1
    if not args.no_zip:
        build_zip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
