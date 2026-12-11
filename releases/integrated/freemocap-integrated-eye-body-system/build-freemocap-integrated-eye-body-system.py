#!/usr/bin/env python3
"""Build freemocap-integrated-eye-body-system.html (100% standalone offline Three.js r170 PBR
combined Eye + Body system workbench composing the 5-camera 17-rail 2020 capture cube with
swappable Mouse R19 / Rat R43 / Rat W06 head-mounted eye trackers, overhead tether clearance
zone, and 1x / inspection zoom focus presets), freemocap-integrated-eye-body-system.pdf,
and ../freemocap-integrated-eye-body-system.zip.

Single source of truth: edit freemocap-integrated-eye-body-system.md and run:
    python -B tools/guides/build.py freemocap-integrated-eye-body-system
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
)
from guides.packaging import build_pdf as _build_pdf, build_zip as _build_zip

SLUG = "freemocap-integrated-eye-body-system"
README_PATH = ROOT / f"{SLUG}.md"
HTML_PATH = ROOT / f"{SLUG}.html"
PDF_PATH = ROOT / f"{SLUG}.pdf"
ZIP_PATH = ROOT.parent / f"{SLUG}.zip"

CUBE_SCENE_PATH = REPO_ROOT / "releases/enclosure/freemocap-camera-cube-enclosure/viewer/cube-scene.json"
EYE_SCENE_PATH = REPO_ROOT / "releases/eye-tracker/freemocap-rodent-eye-tracker/viewer/eye-trackers-scene.json"


def embed_image(rel_path: str) -> str:
    return _embed_image_from(ROOT, rel_path)


def parse_readme(md_text: str) -> dict:
    title, meta, lead, sections = parse_sections_and_meta(
        md_text, default_title="FreeMoCap Integrated Eye & Body Tracking System"
    )
    figs = parse_figures(sections.get("Technical Figures", []))
    bom_lines = sections.get("Additive Bill of Materials (Body Cube + Eye Tracker + Integration)", [])
    return {
        "title": title,
        "eyebrow": meta.get("Eyebrow", "FreeMoCap Hardware Documentation"),
        "doc_type": meta.get("Doc Type", "Integrated System Guide"),
        "units": meta.get("Units", "Millimeters (mm)"),
        "page2_title": meta.get("Page 2 Title", "Optical Coexistence, Tether Routing & Combined BOM"),
        "lead": lead,
        "presets": parse_table(sections.get("Integrated System Presets", [])),
        "integration_specs": parse_table(sections.get("Mechanical, Tether & Optical Integration", [])),
        "figs": figs,
        "bom": parse_table(bom_lines),
        "bom_note": extract_bom_note(bom_lines),
        "notes_bullets": parse_bullets(sections.get("Assembly, Calibration & Verification Notes", [])),
    }


def build_combined_scene() -> str:
    """Compose a compact integrated 3D scene directly from the canonical Cube and Eye Tracker scenes."""
    cube = json.loads(CUBE_SCENE_PATH.read_text(encoding="utf-8"))
    eye = json.loads(EYE_SCENE_PATH.read_text(encoding="utf-8"))

    # Keep only hero enclosure parts (rails, corners, saddles, cameras, lights) for crisp fast rendering
    cube_hero_parts = [
        p for p in cube.get("parts", [])
        if "hero" in (p.get("scenes") or []) and not str(p.get("id", "")).startswith("cable_")
    ]

    # Strip orient-only helper meshes from Mouse R19 to keep the combined HTML sleek
    rigs_clean: dict[str, list[dict]] = {}
    for rig_id, rig_data in eye.get("rigs", {}).items():
        rigs_clean[rig_id] = [
            p for p in rig_data.get("parts", [])
            if not (p.get("scenes") and len(p["scenes"]) == 1 and p["scenes"][0] == "orient")
        ]

    combined = {
        "enclosure_parts": cube_hero_parts,
        "rigs": rigs_clean,
        "animals": cube.get("animals", {}),
    }
    return json.dumps(combined, separators=(",", ":"))


def render_html(data: dict, combined_scene_json: str, three_js: str) -> str:
    f1 = data["figs"].get("Fig.1", {})
    f2 = data["figs"].get("Fig.2", {})

    preset_rows = "\n".join(
        f"""          <tr class="preset-row" data-rig="{ 'monocular_mouse_r19' if 'Mouse' in r[0] else ('binocular_rat_r43' if 'Binocular' in r[0] else 'eye_world_rat_w06') }">
            <td>{inline_md(r[0])}</td>
            <td>{inline_md(r[1])}</td>
            <td>{inline_md(r[2])}</td>
            <td>{inline_md(r[3])}</td>
            <td>{inline_md(r[4])}</td>
          </tr>"""
        for r in data["presets"] if len(r) >= 5
    )

    spec_rows = "\n".join(
        f'          <tr><td class="k">{inline_md(r[0])}</td><td class="v">{inline_md(r[1])}</td></tr>'
        for r in data["integration_specs"] if len(r) >= 2
    )

    bom_rows = "\n".join(
        f"""          <tr>
            <td><strong>{inline_md(r[0])}</strong></td>
            <td>{inline_md(r[1])}</td>
            <td>{inline_md(r[2])}</td>
            <td class="mono">{inline_md(r[3])}</td>
          </tr>"""
        for r in data["bom"] if len(r) >= 4
    )

    notes_html = "\n".join(f"        <li>{inline_md(b)}</li>" for b in data["notes_bullets"])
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
    margin: 0; padding: 0; background: #eef1f5; color: #161c24;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 13.5px; line-height: 1.48;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  .sheet {{
    width: min(1440px, calc(100vw - 24px));
    margin: 14px auto 34px auto; padding: 22px 26px 32px 26px;
    background: #ffffff; border: 1px solid #d5dce6; border-radius: 8px;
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
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11px; font-weight: 700;
    letter-spacing: 0.12em; text-transform: uppercase; color: #c4701a; margin-bottom: 3px;
  }}
  h1 {{ margin: 0; font-size: 24px; line-height: 1.15; letter-spacing: -0.02em; color: #0f172a; }}
  .doc-meta {{
    text-align: right; font-family: Consolas, "SFMono-Regular", Menlo, monospace;
    font-size: 11px; color: #475569; line-height: 1.45;
  }}
  .lead {{ margin: 0 0 14px 0; font-size: 14px; color: #334155; max-width: 980px; }}
  h2 {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 12.5px; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; color: #0f172a;
    border-bottom: 1.5px solid #cbd5e1; padding-bottom: 4px; margin: 18px 0 10px 0;
  }}

  .workbench {{
    border: 1px solid #bcc7d6; border-radius: 8px; overflow: hidden; background: #ffffff;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  }}
  .wb-main {{ display: flex; height: 630px; min-height: 540px; }}
  .wb-stage {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; background: radial-gradient(circle at 50% 42%, #f8fafc 0%, #e4eaf2 100%); }}
  .wb-topbar {{
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    padding: 8px 14px; background: #ffffff; border-bottom: 1px solid #d5dce6;
  }}
  .wb-title {{ font-size: 13px; font-weight: 700; color: #0f172a; }}
  .canvas-wrap {{ position: relative; flex: 1 1 0; min-height: 0; }}
  #combo-canvas {{ display: block; width: 100%; height: 100%; cursor: grab; touch-action: none; }}
  #combo-canvas:active {{ cursor: grabbing; }}
  .hero-dock {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    padding: 7px 12px; background: #f1f5f9; border-top: 1px solid #cbd5e1;
  }}
  .dock-hint {{ font-size: 11.5px; color: #475569; }}

  .wb-inspector {{
    width: 326px; flex: 0 0 326px; background: #f8fafc; border-left: 1px solid #cbd5e1;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 11px; overflow-y: auto;
  }}
  .insp-group {{ display: flex; flex-direction: column; gap: 6px; }}
  .insp-label {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px;
    font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #475569;
  }}
  .insp-divider {{ height: 1px; background: #dbe3ee; }}

  .rig-picker {{ display: flex; flex-direction: column; gap: 5px; }}
  .rig-btn {{
    appearance: none; text-align: left; width: 100%; padding: 8px 10px;
    border: 1.5px solid #cbd5e1; border-radius: 6px; background: #ffffff; cursor: pointer; font-family: inherit;
  }}
  .rig-btn:hover {{ border-color: #64748b; }}
  .rig-btn.active {{ border-color: #0f766e; background: #f0fdfa; box-shadow: 0 0 0 1px #0f766e; }}
  .rig-btn .rb-name {{ font-size: 12.5px; font-weight: 700; color: #0f172a; }}
  .rig-btn .rb-sub {{ font-size: 11px; color: #475569; margin-top: 2px; }}

  .seg-track {{ display: inline-flex; background: #e2e8f0; padding: 2px; border-radius: 6px; gap: 2px; }}
  .seg-full {{ display: flex; width: 100%; }}
  .seg-full .seg-btn {{ flex: 1; }}
  .seg-btn {{
    appearance: none; border: none; background: transparent; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 700; padding: 5px 8px; border-radius: 4px; cursor: pointer;
  }}
  .seg-btn.on {{ background: #ffffff; color: #0f172a; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.14); }}
  .seg-btn.on-teal {{ background: #0f766e; color: #ffffff; }}

  .tbtn-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px; }}
  .tbtn {{
    appearance: none; border: 1px solid #cbd5e1; background: #ffffff; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 600; padding: 5px 8px; border-radius: 5px; cursor: pointer;
  }}
  .tbtn.on {{ background: #0f172a; border-color: #0f172a; color: #ffffff; }}

  .cov-summary {{
    margin-top: auto; padding: 9px 11px; background: #ffffff; border: 1px solid #bcc7d6;
    border-radius: 7px; display: grid; grid-template-columns: 1fr 1fr; gap: 7px;
  }}
  .cov-stat-k {{ font-size: 10.5px; color: #64748b; font-weight: 600; }}
  .cov-stat-v {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; font-weight: 700; color: #0f172a; }}

  .legend-strip {{
    display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 14px;
    border-top: 1px solid #cbd5e1; background: #f8fafc; padding: 8px 14px; font-size: 11.5px; color: #334155;
  }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 6px; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}

  .grid-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; align-items: start; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.6px; }}
  th {{
    text-align: left; font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px;
    text-transform: uppercase; letter-spacing: 0.06em; color: #475569;
    border-bottom: 1.5px solid #161c24; padding: 5px 8px 5px 0;
  }}
  td {{ border-bottom: 1px solid #e6eaf0; padding: 6px 8px 6px 0; vertical-align: top; }}
  td.k {{ font-weight: 600; color: #0f172a; width: 26%; }}
  tr.preset-row {{ cursor: pointer; }}
  tr.preset-row:hover td {{ background: #f1f5f9; }}
  tr.preset-row.selected td {{ background: #f0fdfa; }}
  .mono {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.2px; }}
  .bom-note {{ font-size: 12px; color: #475569; margin: 8px 0 0 0; padding: 6px 10px; background: #f8fafc; border-left: 3px solid #94a3b8; }}
  .compact-list {{ margin: 6px 0 0 0; padding-left: 18px; font-size: 13px; line-height: 1.48; color: #2c3540; }}
  .compact-list li {{ margin-bottom: 6px; }}

  figure {{ margin: 0; }}
  figure img {{ display: block; width: 100%; height: auto; }}
  figcaption {{ font-size: 12px; color: #4f5b69; margin-top: 6px; }}

  .sample-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .sample-card {{ border: 1px solid #cbd5e1; border-radius: 6px; overflow: hidden; background: #0f172a; }}
  .sample-bar {{
    display: flex; justify-content: space-between; align-items: center; padding: 6px 10px;
    background: #ffffff; border-bottom: 1px solid #e2e8f0; font-size: 12px; font-weight: 700;
  }}
  .sample-card video {{ display: block; width: 100%; max-height: 220px; background: #000; }}

  .page-footer {{
    margin-top: 14px; padding-top: 6px; border-top: 1px solid #d8dee6;
    display: flex; justify-content: space-between;
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px; color: #64748b;
  }}

  @media screen and (max-width: 960px) {{
    .wb-main {{ flex-direction: column; height: auto; }}
    .canvas-wrap {{ height: 420px; }}
    .wb-inspector {{ width: 100%; flex: none; border-left: none; border-top: 1px solid #cbd5e1; }}
    .grid-two, .sample-grid {{ grid-template-columns: 1fr; }}
  }}

  @media print {{
    html, body {{ background: #ffffff; font-size: 8.5pt; line-height: 1.35; }}
    .sheet {{ width: auto; max-width: none; margin: 0; padding: 0; border: none; box-shadow: none; }}
    .no-print {{ display: none !important; }}
    .print-only {{ display: block !important; }}
    .print-flex {{ display: flex !important; }}
    .print-page {{ display: flex; flex-direction: column; min-height: 248mm; }}
    .page-break {{ page-break-before: always; break-before: page; margin-top: 0; padding-top: 0; border-top: none; }}
    .pdf-html-callout {{
      background: #f0fdfa; border: 1px solid #99f6e4; border-left: 3.5px solid #0f766e;
      border-radius: 4px; padding: 5px 9px; margin: 0 0 6px 0; font-size: 7.8pt; color: #134e4a;
    }}
    .print-hero-pair {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 10px; align-items: center; }}
    .print-hero-pair img {{ max-height: 215px; object-fit: contain; }}
    .fig2-img {{ max-height: 170px; object-fit: contain; }}
    table {{ font-size: 7.4pt; }}
    td, th {{ padding: 2.5px 5px 2.5px 0; }}
    .compact-list {{ font-size: 7.6pt; }}
    .page-footer {{ margin-top: auto; font-size: 7pt; }}
  }}
</style>
</head>
<body>
<div class="sheet">
  <div class="viewer-topbar-note no-print">
    <span>Drag: orbit · Right-drag: pan · Scroll: zoom · Click "Focus Head Rig" to inspect the eye tracker inside the 5-cam cube</span>
    <span><a href="#presets-section">System Presets</a> · <a href="#integration-section">Optical &amp; Tether Integration</a> · <a href="#bom-section">Additive BOM</a> · <a href="javascript:window.print()">Print PDF</a></span>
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
        UNITS: {html.escape(data['units'].upper())} · PAGE 1 / 2
      </div>
    </div>

    <p class="lead">{inline_md(data['lead'])}</p>

    <div class="pdf-html-callout print-only">
      <strong>Interactive 3D HTML Guide Available:</strong> Open <code>{SLUG}.html</code> offline in any browser to explore the live Three.js PBR integrated system — swap between <strong>Mouse Monocular R19</strong>, <strong>Rat Binocular R43</strong>, and <strong>Rat Eye + World W06</strong> directly inside the 5-camera capture cube, visualize the overhead tether clearance zone, and fly between full-cube and head-rig close-up views.
    </div>

    <figure style="margin-bottom:10px;">
      <div class="workbench no-print">
        <div class="wb-main">
          <div class="wb-stage">
            <div class="wb-topbar">
              <span class="wb-title" id="combo-title">Mouse + Monocular R19 inside 0.50 m 5-Camera Cube</span>
              <span class="mono" style="font-size:11px;color:#0f766e;font-weight:700;" id="combo-scale-badge">1× True Scale</span>
            </div>
            <div class="canvas-wrap"><canvas id="combo-canvas"></canvas></div>
            <div class="hero-dock">
              <span class="dock-hint">Drag: orbit · Right-drag: pan · Scroll: zoom</span>
              <div class="seg-track">
                <button type="button" class="seg-btn on" data-focus="cube">Full Cube</button>
                <button type="button" class="seg-btn" data-focus="head">Focus Head Rig</button>
                <button type="button" class="seg-btn" data-focus="top">Top Roof</button>
                <button type="button" class="seg-btn" data-focus="side">Side</button>
              </div>
            </div>
          </div>

          <aside class="wb-inspector">
            <div class="insp-group">
              <span class="insp-label">Rodent &amp; Eye-Tracker Rig</span>
              <div class="rig-picker" id="combo-rig-picker">
                <button type="button" class="rig-btn active" data-rig="monocular_mouse_r19">
                  <div class="rb-name">Mouse · Monocular R19</div>
                  <div class="rb-sub">Selected · 1× Eye Cam + 5× Body Cams</div>
                </button>
                <button type="button" class="rig-btn" data-rig="binocular_rat_r43">
                  <div class="rb-name">Rat · Binocular Dual-Eye R43</div>
                  <div class="rb-sub">Review · 2× Eye Cams + 5× Body Cams</div>
                </button>
                <button type="button" class="rig-btn" data-rig="eye_world_rat_w06">
                  <div class="rb-name">Rat · Eye + World W06</div>
                  <div class="rb-sub">Review · Eye + World + 5× Body Cams</div>
                </button>
              </div>
            </div>

            <div class="insp-group">
              <span class="insp-label">Rig Display Scale</span>
              <div class="seg-track seg-full" id="rig-scale-mode">
                <button type="button" class="seg-btn on-teal" data-scale="1">1× True Scale</button>
                <button type="button" class="seg-btn" data-scale="2.8">2.8× Inspect</button>
              </div>
            </div>

            <div class="insp-group">
              <span class="insp-label">System Layers</span>
              <div class="tbtn-row">
                <button type="button" class="tbtn on" id="tog-cube">Enclosure Cube</button>
                <button type="button" class="tbtn on" id="tog-tether-zone">Tether Drop</button>
                <button type="button" class="tbtn on" id="tog-overlap">5-Cam Volume</button>
                <button type="button" class="tbtn on" id="tog-eye-axes">Eye Axes</button>
              </div>
            </div>

            <div class="insp-divider"></div>

            <div class="cov-summary">
              <div><div class="cov-stat-k">Body Cameras</div><div class="cov-stat-v">5× AR0234</div></div>
              <div><div class="cov-stat-k">Head Cameras</div><div class="cov-stat-v" id="hud-head-cams">1× Eye (R19)</div></div>
              <div><div class="cov-stat-k">Top Lens Z</div><div class="cov-stat-v">604 mm (X=167)</div></div>
              <div><div class="cov-stat-k">Roof Tether Drop</div><div class="cov-stat-v">Center Open</div></div>
            </div>
          </aside>
        </div>

        <div class="legend-strip">
          <span class="legend-item"><span class="dot" style="background:#b8c0c8;"></span>2020 Cube Frame (540 mm)</span>
          <span class="legend-item"><span class="dot" style="background:#d6761c;"></span>R061 Camera Saddles &amp; Midrails</span>
          <span class="legend-item"><span class="dot" style="background:#0f766e;"></span>5-Camera Overlap Zone</span>
          <span class="legend-item"><span class="dot" style="background:#7c3aed;"></span>Overhead Tether Drop Zone</span>
          <span class="legend-item"><span class="dot" style="background:#e0381a;"></span>Head-Mounted Eye / World Axes</span>
        </div>
      </div>

      <div class="print-only">
        <div class="print-hero-pair">
          <img src="{embed_image(f1.get('Image', 'images/enclosure-hero.png'))}" alt="5-camera capture cube enclosure">
          <img src="{embed_image(f1.get('Eye Image', 'images/eye-tracker-hero.png'))}" alt="Head-mounted rodent eye tracker">
        </div>
      </div>
      <figcaption><strong>Fig. 1</strong> — {inline_md(f1.get('Caption', ''))}</figcaption>
    </figure>

    <h2 id="presets-section">Integrated System Presets</h2>
    <table>
      <thead><tr><th>Preset</th><th>Subject &amp; Eye Rig</th><th>Capture Enclosure</th><th>Optical &amp; Tether Profile</th><th>Status</th></tr></thead>
      <tbody>
{preset_rows}
      </tbody>
    </table>

    <div class="no-print" style="margin-top:12px;">
      <h2>Sample Simultaneous Recording Views (Mouse R19)</h2>
      <div class="sample-grid">
        <div class="sample-card">
          <div class="sample-bar"><span>Head-Mounted Eye Camera</span><a href="https://shop.freemocap.org/sfn/animal-mouse-eye.mp4" target="_blank" rel="noopener">MP4 &#8599;</a></div>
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
    </div>

    <div class="page-footer print-only print-flex">
      <span>{html.escape(footer_brand)}</span>
      <span>ALL DIMENSIONS IN {html.escape(data['units'].upper())} · PAGE 1 / 2</span>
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
        UNITS: {html.escape(data['units'].upper())} · PAGE 2 / 2
      </div>
    </div>

    <h2 id="integration-section">Mechanical, Tether &amp; Optical Integration</h2>
    <table><tbody>
{spec_rows}
    </tbody></table>

    <h2 id="bom-section">Additive Bill of Materials (Self-Contained `stls/` Pack)</h2>
    <table>
      <thead><tr><th>Module</th><th>Included Printed Parts</th><th>Purchased / COTS Hardware</th><th>Companion Guide</th></tr></thead>
      <tbody>
{bom_rows}
      </tbody>
    </table>
    <p class="bom-note">{inline_md(data['bom_note'])}</p>

    <div class="grid-two" style="margin-top:12px;">
      <figure>
        <img class="fig2-img" src="{embed_image(f2.get('Image', 'images/enclosure-ortho.png'))}" alt="Enclosure multiview envelope">
        <figcaption><strong>Fig. 2</strong> — {inline_md(f2.get('Caption', ''))}</figcaption>
      </figure>
      <div>
        <h2 style="margin-top:0;">Assembly, Calibration &amp; Verification Notes</h2>
        <ul class="compact-list">
{notes_html}
        </ul>
      </div>
    </div>

    <div class="page-footer">
      <span>{html.escape(footer_brand)}</span>
      <span>{SLUG.upper()} (.HTML · .PDF · .MD) · STLS/ (ENCLOSURE + R19/R43/W06)</span>
    </div>
  </div>
</div>

<script>{three_js}</script>
<script id="combo-data" type="application/json">{combined_scene_json}</script>
<script>
(function() {{
  if (typeof THREE === "undefined") return;
  const DATA = JSON.parse(document.getElementById("combo-data").textContent);

  async function inflateB64(b64) {{
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const ds = new DecompressionStream("deflate");
    const writer = ds.writable.getWriter();
    writer.write(bytes);
    writer.close();
    return new Uint8Array(await new Response(ds.readable).arrayBuffer());
  }}

  async function buildSubmeshGeometry(sm) {{
    const raw = await inflateB64(sm.b64);
    const dv = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
    const n = sm.n;
    const pos = new Float32Array(n * 9);
    const [mx, my, mz] = sm.min;
    const s = sm.invScale;
    for (let i = 0; i < n; i++) {{
      const off = i * 18;
      for (let v = 0; v < 3; v++) {{
        const vo = off + v * 6;
        const po = i * 9 + v * 3;
        pos[po]     = mx + dv.getInt16(vo,     true) * s;
        pos[po + 1] = my + dv.getInt16(vo + 2, true) * s;
        pos[po + 2] = mz + dv.getInt16(vo + 4, true) * s;
      }}
    }}
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.computeVertexNormals();
    return geo;
  }}

  const canvas = document.getElementById("combo-canvas");
  const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  if (THREE.RoomEnvironment) scene.environment = pmrem.fromScene(new THREE.RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(36, 1, 1, 5000);
  camera.up.set(0, 0, 1);
  const controls = new THREE.OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  scene.add(new THREE.AmbientLight(0xffffff, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 1.1);
  key.position.set(550, -600, 820);
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xdce8f8, 0.5);
  fill.position.set(-500, 480, 400);
  scene.add(fill);

  // Arena floor plane + reticle at Z = 20 mm
  const floorGrid = new THREE.GridHelper(500, 10, 0x94a3b8, 0xcbd5e1);
  floorGrid.rotation.x = Math.PI / 2;
  floorGrid.position.set(0, 0, 20);
  scene.add(floorGrid);

  const enclosureGroup = new THREE.Group();
  const rigAnchor = new THREE.Group();
  const tetherZoneGroup = new THREE.Group();
  const overlapGroup = new THREE.Group();
  scene.add(enclosureGroup, rigAnchor, tetherZoneGroup, overlapGroup);

  // Translucent 5-camera overlap volume reference inside lower-200mm capture zone
  const ovGeo = new THREE.BoxGeometry(390, 390, 200);
  const ovMat = new THREE.MeshStandardMaterial({{ color: 0x0f766e, transparent: true, opacity: 0.12, roughness: 0.5, depthWrite: false }});
  const ovMesh = new THREE.Mesh(ovGeo, ovMat);
  ovMesh.position.set(0, 0, 120);
  const ovEdges = new THREE.LineSegments(new THREE.EdgesGeometry(ovGeo), new THREE.LineBasicMaterial({{ color: 0x0f766e, transparent: true, opacity: 0.45 }}));
  ovEdges.position.copy(ovMesh.position);
  overlapGroup.add(ovMesh, ovEdges);

  // Overhead tether drop cylinder + roof commutator ring (centered at X=0, Y=0, clearing X=167 crossbar)
  const tetherLineGeo = new THREE.CylinderGeometry(1.4, 1.4, 485, 16);
  tetherLineGeo.rotateX(Math.PI / 2);
  const tetherMat = new THREE.MeshStandardMaterial({{ color: 0x7c3aed, roughness: 0.35, emissive: 0x3b0764, emissiveIntensity: 0.25 }});
  const tetherDrop = new THREE.Mesh(tetherLineGeo, tetherMat);
  tetherDrop.position.set(0, 0, 305);
  const commRingGeo = new THREE.TorusGeometry(28, 3.0, 12, 36);
  const commRing = new THREE.Mesh(commRingGeo, new THREE.MeshStandardMaterial({{ color: 0x7c3aed, transparent: true, opacity: 0.72, roughness: 0.3 }}));
  commRing.position.set(0, 0, 540);
  tetherZoneGroup.add(tetherDrop, commRing);

  const rigCache = {{}};
  let activeRig = "monocular_mouse_r19";
  let rigScale = 1.0;
  let showAxes = true;

  const RIG_INFO = {{
    monocular_mouse_r19: {{ title: "Mouse + Monocular R19 inside 0.50 m 5-Camera Cube", cams: "1× Eye (R19)", zLift: 58 }},
    binocular_rat_r43: {{ title: "Rat + Binocular Dual-Eye R43 inside 0.50 m 5-Camera Cube", cams: "2× Eye (R43)", zLift: 68 }},
    eye_world_rat_w06: {{ title: "Rat + Eye + World W06 inside 0.50 m 5-Camera Cube", cams: "1× Eye + 1× World (W06)", zLift: 68 }},
  }};

  async function initEnclosure() {{
    for (const sm of DATA.enclosure_parts) {{
      const geo = await buildSubmeshGeometry(sm);
      const c = sm.color || [0.6, 0.65, 0.7];
      const mat = new THREE.MeshStandardMaterial({{
        color: new THREE.Color(c[0], c[1], c[2]),
        roughness: 0.44, metalness: 0.22,
        transparent: (sm.alpha !== undefined && sm.alpha < 1),
        opacity: sm.alpha !== undefined ? sm.alpha : 1,
      }});
      enclosureGroup.add(new THREE.Mesh(geo, mat));
    }}
  }}

  async function selectRig(rigId) {{
    activeRig = rigId;
    while (rigAnchor.children.length) rigAnchor.remove(rigAnchor.children[0]);
    if (!rigCache[rigId]) {{
      const grp = new THREE.Group();
      for (const sm of DATA.rigs[rigId]) {{
        const geo = await buildSubmeshGeometry(sm);
        const c = sm.color || [0.4, 0.45, 0.5];
        const isAxis = sm.role === "optical_axis" || sm.id === "optical_axis";
        const mat = new THREE.MeshStandardMaterial({{
          color: new THREE.Color(c[0], c[1], c[2]),
          roughness: isAxis ? 0.2 : 0.45,
          metalness: isAxis ? 0.1 : 0.12,
          emissive: isAxis ? new THREE.Color(c[0] * 0.4, c[1] * 0.4, c[2] * 0.4) : new THREE.Color(0x000000),
        }});
        const mesh = new THREE.Mesh(geo, mat);
        mesh.userData = {{ isAxis }};
        grp.add(mesh);
      }}
      rigCache[rigId] = grp;
    }}
    const grp = rigCache[rigId];
    grp.traverse(o => {{ if (o.isMesh && o.userData.isAxis) o.visible = showAxes; }});
    rigAnchor.add(grp);
    updateRigTransform();
    const info = RIG_INFO[rigId];
    document.getElementById("combo-title").textContent = info.title;
    document.getElementById("hud-head-cams").textContent = info.cams;
    document.querySelectorAll("#combo-rig-picker .rig-btn").forEach(b => b.classList.toggle("active", b.dataset.rig === rigId));
    document.querySelectorAll("tr.preset-row").forEach(tr => tr.classList.toggle("selected", tr.dataset.rig === rigId));
  }}

  function updateRigTransform() {{
    const info = RIG_INFO[activeRig];
    rigAnchor.scale.set(rigScale, rigScale, rigScale);
    rigAnchor.position.set(0, 0, 20 + info.zLift * rigScale * 0.65);
    document.getElementById("combo-scale-badge").textContent = rigScale === 1 ? "1× True Scale" : `${{rigScale}}× Inspection Scale`;
  }}

  function setCameraFocus(mode) {{
    document.querySelectorAll("[data-focus]").forEach(b => b.classList.toggle("on", b.dataset.focus === mode));
    if (mode === "cube") {{
      controls.target.set(0, 0, 270);
      camera.position.set(820, -860, 620);
    }} else if (mode === "head") {{
      const z = rigAnchor.position.z;
      controls.target.set(0, 0, z);
      const d = 140 * rigScale;
      camera.position.set(d * 0.85, -d * 0.95, z + d * 0.55);
    }} else if (mode === "top") {{
      controls.target.set(0, 0, 300);
      camera.position.set(40, -60, 1280);
    }} else if (mode === "side") {{
      controls.target.set(0, 0, 270);
      camera.position.set(0, -1120, 300);
    }}
    controls.update();
  }}

  document.querySelectorAll("#combo-rig-picker .rig-btn").forEach(b => b.addEventListener("click", () => selectRig(b.dataset.rig)));
  document.querySelectorAll("tr.preset-row").forEach(tr => tr.addEventListener("click", () => {{ selectRig(tr.dataset.rig); window.scrollTo({{ top: 0, behavior: "smooth" }}); }}));
  document.querySelectorAll("#rig-scale-mode .seg-btn").forEach(b => b.addEventListener("click", () => {{
    rigScale = Number(b.dataset.scale);
    document.querySelectorAll("#rig-scale-mode .seg-btn").forEach(x => x.classList.toggle("on-teal", x === b));
    updateRigTransform();
  }}));
  document.querySelectorAll("[data-focus]").forEach(b => b.addEventListener("click", () => setCameraFocus(b.dataset.focus)));
  document.getElementById("tog-cube").addEventListener("click", e => {{ enclosureGroup.visible = !enclosureGroup.visible; e.target.classList.toggle("on", enclosureGroup.visible); }});
  document.getElementById("tog-tether-zone").addEventListener("click", e => {{ tetherZoneGroup.visible = !tetherZoneGroup.visible; e.target.classList.toggle("on", tetherZoneGroup.visible); }});
  document.getElementById("tog-overlap").addEventListener("click", e => {{ overlapGroup.visible = !overlapGroup.visible; e.target.classList.toggle("on", overlapGroup.visible); }});
  document.getElementById("tog-eye-axes").addEventListener("click", e => {{
    showAxes = !showAxes;
    e.target.classList.toggle("on", showAxes);
    rigAnchor.traverse(o => {{ if (o.isMesh && o.userData.isAxis) o.visible = showAxes; }});
  }});

  function resize() {{
    const w = canvas.clientWidth || 800;
    const h = canvas.clientHeight || 540;
    if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) {{
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }}
  }}

  function animate() {{
    requestAnimationFrame(animate);
    resize();
    controls.update();
    renderer.render(scene, camera);
  }}

  (async function boot() {{
    await initEnclosure();
    await selectRig("monocular_mouse_r19");
    setCameraFocus("cube");
    requestAnimationFrame(animate);
  }})();
}})();
</script>
</body>
</html>
"""


def build_pdf() -> bool:
    return _build_pdf(HTML_PATH, PDF_PATH, prefix="fmc_integrated_pdf_", timeout=90)


def build_zip() -> None:
    _build_zip(ROOT, ZIP_PATH, SLUG, exclude_files={Path(__file__).name})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF generation")
    ap.add_argument("--no-zip", action="store_true", help="Skip ZIP packaging")
    args = ap.parse_args()

    md_text = README_PATH.read_text(encoding="utf-8")
    data = parse_readme(md_text)
    combined_json = build_combined_scene()
    three_js = load_three_bundle()
    html_out = render_html(data, combined_json, three_js)
    HTML_PATH.write_text(html_out, encoding="utf-8")
    print(
        f"Wrote {HTML_PATH.name} ({HTML_PATH.stat().st_size:,} bytes, "
        f"Three.js r170 PBR · 5-cam cube + 3 swappable rodent eye trackers)"
    )

    if not args.no_pdf:
        if not build_pdf():
            return 1
    if not args.no_zip:
        build_zip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
