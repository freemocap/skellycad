#!/usr/bin/env python3
"""Build freemocap-integrated-eye-body-system.html (100% standalone offline Three.js r170 PBR
combined Eye + Body system workbench composing the 5-camera 17-rail 2020 capture cube with
swappable Mouse Single-Eye, Rat Dual-Eye Binocular, and Rat Eye+World head-mounted trackers
at true 1:1 physical scale), freemocap-integrated-eye-body-system.pdf, and
../freemocap-integrated-eye-body-system.zip.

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
    """Compose the integrated 3D scene directly from the canonical Cube and Eye Tracker scenes."""
    cube = json.loads(CUBE_SCENE_PATH.read_text(encoding="utf-8"))
    eye = json.loads(EYE_SCENE_PATH.read_text(encoding="utf-8"))

    # Use the real 112-part 'assembly' scene from cube-scene.json (excluding tiny floor/cable dupes if any)
    cube_parts = [
        p for p in cube.get("parts", [])
        if "assembly" in (p.get("scenes") or [])
    ]

    # Strip orient-only helper meshes from Mouse R19
    rigs_clean: dict[str, list[dict]] = {}
    for rig_id, rig_data in eye.get("rigs", {}).items():
        rigs_clean[rig_id] = [
            p for p in rig_data.get("parts", [])
            if not (p.get("scenes") and len(p["scenes"]) == 1 and p["scenes"][0] == "orient")
        ]

    combined = {
        "enclosure_parts": cube_parts,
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
    width: 324px; flex: 0 0 324px; background: #f8fafc; border-left: 1px solid #cbd5e1;
    padding: 13px 14px; display: flex; flex-direction: column; gap: 12px; overflow-y: auto;
  }}
  .insp-group {{ display: flex; flex-direction: column; gap: 6px; }}
  .insp-label {{
    font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 10.5px;
    font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #475569;
  }}
  .insp-divider {{ height: 1px; background: #dbe3ee; }}

  .rig-picker {{ display: flex; flex-direction: column; gap: 6px; }}
  .rig-btn {{
    appearance: none; text-align: left; width: 100%; padding: 9px 11px;
    border: 1.5px solid #cbd5e1; border-radius: 6px; background: #ffffff; cursor: pointer; font-family: inherit;
    transition: all 0.12s ease;
  }}
  .rig-btn:hover {{ border-color: #64748b; background: #f8fafc; }}
  .rig-btn.active {{ border-color: #0f766e; background: #f0fdfa; box-shadow: 0 0 0 1px #0f766e; }}
  .rig-btn .rb-name {{ font-size: 12.5px; font-weight: 700; color: #0f172a; }}
  .rig-btn .rb-sub {{ font-size: 11px; color: #475569; margin-top: 2px; }}

  .seg-track {{ display: inline-flex; background: #e2e8f0; padding: 2px; border-radius: 6px; gap: 2px; }}
  .seg-btn {{
    appearance: none; border: none; background: transparent; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 700; padding: 5px 10px; border-radius: 4px; cursor: pointer;
    transition: all 0.12s ease;
  }}
  .seg-btn:hover {{ color: #0f172a; }}
  .seg-btn.on {{ background: #ffffff; color: #0f172a; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.14); }}
  .seg-btn.on-teal {{ background: #0f766e; color: #ffffff; }}

  .tbtn-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
  .tbtn {{
    appearance: none; border: 1px solid #cbd5e1; background: #ffffff; color: #334155;
    font-family: inherit; font-size: 11.5px; font-weight: 600; padding: 6px 8px; border-radius: 5px; cursor: pointer;
    transition: all 0.12s ease;
  }}
  .tbtn:hover {{ border-color: #64748b; color: #0f172a; }}
  .tbtn.on {{ background: #0f172a; border-color: #0f172a; color: #ffffff; }}

  .cov-summary {{
    margin-top: auto; padding: 11px 12px; background: #ffffff; border: 1px solid #bcc7d6;
    border-radius: 7px; display: grid; grid-template-columns: 1fr 1fr; gap: 9px 10px;
  }}
  .cov-stat-k {{ font-size: 10.5px; color: #64748b; font-weight: 600; }}
  .cov-stat-v {{ font-family: Consolas, "SFMono-Regular", Menlo, monospace; font-size: 11.5px; font-weight: 700; color: #0f172a; margin-top: 2px; }}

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
    <span>Drag: orbit · Right-drag: pan · Scroll: zoom · Use "Zoom to Animal" to inspect the eye tracker on the animal inside the cube</span>
    <span><a href="#presets-section">System Configurations</a> · <a href="#integration-section">Optical &amp; Tether Integration</a> · <a href="#bom-section">Parts List</a> · <a href="javascript:window.print()">Print PDF</a></span>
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
      <strong>Interactive 3D HTML Guide Available:</strong> Open <code>{SLUG}.html</code> offline in any browser to explore the live 3D integrated system — switch between <strong>Mouse Single-Eye</strong>, <strong>Rat Dual-Eye (Binocular)</strong>, and <strong>Rat Eye + World</strong> rigs inside the 5-camera capture cube, visualize the overhead tether path, and zoom directly onto the animal and head-mounted rig.
    </div>

    <figure style="margin-bottom:10px;">
      <div class="workbench no-print">
        <div class="wb-main">
          <div class="wb-stage">
            <div class="wb-topbar">
              <span class="wb-title" id="combo-title">Mouse · Single Eye inside 5-Camera Capture Cube</span>
              <span class="mono" style="font-size:11px;color:#0f766e;font-weight:700;">True 1:1 Scale (mm)</span>
            </div>
            <div class="canvas-wrap"><canvas id="combo-canvas"></canvas></div>
            <div class="hero-dock">
              <span class="dock-hint">Drag: orbit · Right-drag: pan · Scroll: zoom</span>
              <div class="seg-track" id="focus-presets">
                <button type="button" class="seg-btn on" data-focus="cube">Full Enclosure</button>
                <button type="button" class="seg-btn" data-focus="animal">Zoom to Animal</button>
                <button type="button" class="seg-btn" data-focus="top">Top View</button>
                <button type="button" class="seg-btn" data-focus="side">Side View</button>
              </div>
            </div>
          </div>

          <aside class="wb-inspector">
            <div class="insp-group">
              <span class="insp-label">Animal &amp; Eye Tracker</span>
              <div class="rig-picker" id="combo-rig-picker">
                <button type="button" class="rig-btn active" data-rig="monocular_mouse_r19">
                  <div class="rb-name">Mouse · Single Eye</div>
                  <div class="rb-sub">1 eye camera + 5 enclosure cameras</div>
                </button>
                <button type="button" class="rig-btn" data-rig="binocular_rat_r43">
                  <div class="rb-name">Rat · Dual Eye (Binocular)</div>
                  <div class="rb-sub">2 eye cameras + 5 enclosure cameras</div>
                </button>
                <button type="button" class="rig-btn" data-rig="eye_world_rat_w06">
                  <div class="rb-name">Rat · Eye + World</div>
                  <div class="rb-sub">1 eye + 1 world + 5 enclosure cameras</div>
                </button>
              </div>
            </div>

            <div class="insp-group">
              <span class="insp-label">Show / Hide</span>
              <div class="tbtn-row">
                <button type="button" class="tbtn on" id="tog-cube">Enclosure Frame</button>
                <button type="button" class="tbtn on" id="tog-overlap">Capture Volume</button>
                <button type="button" class="tbtn on" id="tog-tether-zone">Overhead Tether</button>
                <button type="button" class="tbtn on" id="tog-eye-axes">Sight Lines</button>
              </div>
            </div>

            <div class="insp-divider"></div>

            <div class="cov-summary">
              <div><div class="cov-stat-k">Body Cameras</div><div class="cov-stat-v">5× AR0234</div></div>
              <div><div class="cov-stat-k">Head Cameras</div><div class="cov-stat-v" id="hud-head-cams">1 Eye Camera</div></div>
              <div><div class="cov-stat-k">Clear Interior</div><div class="cov-stat-v">500 × 500 mm</div></div>
              <div><div class="cov-stat-k">Roof Opening</div><div class="cov-stat-v">Center Clear</div></div>
            </div>
          </aside>
        </div>

        <div class="legend-strip">
          <span class="legend-item"><span class="dot" style="background:#b8c0c8;"></span>2020 Cube Frame (540 mm)</span>
          <span class="legend-item"><span class="dot" style="background:#d6761c;"></span>Camera Saddles &amp; Midrails</span>
          <span class="legend-item"><span class="dot" style="background:#0f766e;"></span>5-Camera Capture Volume</span>
          <span class="legend-item"><span class="dot" style="background:#7c3aed;"></span>Overhead Tether Path</span>
          <span class="legend-item"><span class="dot" style="background:#e0381a;"></span>Eye &amp; World Sight Lines</span>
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

    <h2 id="presets-section">Integrated System Configurations</h2>
    <table>
      <thead><tr><th>Configuration</th><th>Subject &amp; Eye Tracker</th><th>Capture Enclosure</th><th>Optical &amp; Tether Profile</th><th>Cameras</th></tr></thead>
      <tbody>
{preset_rows}
      </tbody>
    </table>

    <div class="no-print" style="margin-top:12px;">
      <h2>Sample Simultaneous Recording Views (Mouse Single Eye)</h2>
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
      <span>{SLUG.upper()} (.HTML · .PDF · .MD) · STLS/</span>
    </div>
  </div>
</div>

<script>{three_js}</script>
<script id="combo-data" type="application/json">{combined_scene_json}</script>
<script>
(function() {{
  const THREE = window.THREE;
  const OrbitControls = window.OrbitControls;
  const RoomEnvironment = window.RoomEnvironment;
  if (!THREE || !OrbitControls) return;

  const DATA = JSON.parse(document.getElementById("combo-data").textContent);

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

  // Convert CAD Z-up [x, y, z] relative to centerCAD -> Three.js Y-up [x, z, -y]
  async function buildSubmeshGeometry(sm, centerCAD) {{
    const q = await decompressInt16(sm.b64);
    const n = sm.n;
    const glPos = new Float32Array(n * 9);
    const [ox, oy, oz] = sm.min;
    const [cx, cy, cz] = centerCAD;
    const s = sm.invScale;
    for (let i = 0; i < n * 9; i += 3) {{
      const x = ox + q[i] * s - cx;
      const y = oy + q[i + 1] * s - cy;
      const z = oz + q[i + 2] * s - cz;
      glPos[i]     =  x;
      glPos[i + 1] =  z;
      glPos[i + 2] = -y;
    }}
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(glPos, 3));
    geo.computeVertexNormals();
    return geo;
  }}

  function decodeRatBodyMesh(aRec) {{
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
    const mat = new THREE.MeshStandardMaterial({{
      color: new THREE.Color("#a89a88"),
      roughness: 0.72, metalness: 0.02,
    }});
    return new THREE.Mesh(geo, mat);
  }}

  const canvas = document.getElementById("combo-canvas");
  const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true }});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  if (RoomEnvironment) scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(36, 1, 1, 6000);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  scene.add(new THREE.AmbientLight(0xffffff, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 1.15);
  key.position.set(550, 820, 620);
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xdce8f8, 0.55);
  fill.position.set(-500, 420, -480);
  scene.add(fill);

  // Cube CAD center is [270, 270, 270] -> GL [0, 0, 0]; floor Z=20 -> GL Y=-250; roof Z=540 -> GL Y=+270
  const CUBE_CENTER = [270, 270, 270];
  const FLOOR_Y = -250;

  // Matte studio slate arena floor plate + calibration grid at Y = -250 mm (high contrast vs mouse/rat)
  const floorPlate = new THREE.Mesh(
    new THREE.PlaneGeometry(500, 500),
    new THREE.MeshStandardMaterial({{ color: 0xcbd5e1, roughness: 0.90, metalness: 0.02 }})
  );
  floorPlate.rotation.x = -Math.PI / 2;
  floorPlate.position.set(0, FLOOR_Y - 0.5, 0);
  scene.add(floorPlate);
  const floorGrid = new THREE.GridHelper(500, 10, 0x64748b, 0x94a3b8);
  floorGrid.position.set(0, FLOOR_Y, 0);
  scene.add(floorGrid);

  const enclosureGroup = new THREE.Group();
  const rigAnchor = new THREE.Group();
  const tetherZoneGroup = new THREE.Group();
  const overlapGroup = new THREE.Group();
  scene.add(enclosureGroup, rigAnchor, tetherZoneGroup, overlapGroup);

  // Translucent 5-camera capture volume in lower 200 mm above floor (Y = -250 .. -50)
  const ovGeo = new THREE.BoxGeometry(380, 200, 380);
  const ovMat = new THREE.MeshStandardMaterial({{ color: 0x0f766e, transparent: true, opacity: 0.11, roughness: 0.5, depthWrite: false }});
  const ovMesh = new THREE.Mesh(ovGeo, ovMat);
  ovMesh.position.set(0, FLOOR_Y + 100, 0);
  const ovEdges = new THREE.LineSegments(new THREE.EdgesGeometry(ovGeo), new THREE.LineBasicMaterial({{ color: 0x0f766e, transparent: true, opacity: 0.48 }}));
  ovEdges.position.copy(ovMesh.position);
  overlapGroup.add(ovMesh, ovEdges);

  // Overhead tether line from rig top up to open roof center (Y = +270), clearing X=167 crossbar
  const tetherMat = new THREE.MeshStandardMaterial({{ color: 0x6d28d9, roughness: 0.4, transparent: true, opacity: 0.78 }});
  const tetherDrop = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 1, 12), tetherMat);
  const commRing = new THREE.Mesh(
    new THREE.TorusGeometry(24, 2.2, 12, 36),
    new THREE.MeshStandardMaterial({{ color: 0x6d28d9, transparent: true, opacity: 0.65, roughness: 0.35 }})
  );
  commRing.rotation.x = Math.PI / 2;
  commRing.position.set(0, 270, 0);
  tetherZoneGroup.add(tetherDrop, commRing);

  function updateTetherLine(startX, startY) {{
    const topY = 270;
    const dx = -startX;
    const dy = topY - startY;
    const len = Math.hypot(dx, dy);
    tetherDrop.scale.set(1, len, 1);
    tetherDrop.position.set(startX * 0.5, (startY + topY) * 0.5, 0);
    tetherDrop.rotation.set(0, 0, Math.atan2(-dx, dy));
  }}

  const rigCache = {{}};
  let activeRig = "monocular_mouse_r19";
  let showAxes = true;

  const RIG_INFO = {{
    monocular_mouse_r19: {{ title: "Mouse · Single Eye inside 5-Camera Capture Cube", cams: "1 Eye Camera", headHeight: 45, zoomDist: 145, tetherStart: [24, FLOOR_Y + 76] }},
    binocular_rat_r43: {{ title: "Rat · Dual Eye (Binocular) inside 5-Camera Capture Cube", cams: "2 Eye Cameras", headHeight: 68, zoomDist: 215, tetherStart: [4, FLOOR_Y + 78] }},
    eye_world_rat_w06: {{ title: "Rat · Eye + World inside 5-Camera Capture Cube", cams: "1 Eye + 1 World", headHeight: 68, zoomDist: 215, tetherStart: [4, FLOOR_Y + 80] }},
  }};

  async function initEnclosure() {{
    for (const sm of DATA.enclosure_parts) {{
      const geo = await buildSubmeshGeometry(sm, CUBE_CENTER);
      const c = sm.color || [0.6, 0.65, 0.7];
      const isAlum = String(sm.id || "").startsWith("rail_");
      const mat = new THREE.MeshStandardMaterial({{
        color: new THREE.Color().setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace),
        roughness: isAlum ? 0.28 : 0.42,
        metalness: isAlum ? 0.72 : 0.18,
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
      if (rigId === "monocular_mouse_r19") {{
        // Mouse R19 already includes full mouse_body with feet at Z = -39.3 mm
        for (const sm of DATA.rigs[rigId]) {{
          // Skip skull-only meshes since mouse_body is shown in the arena
          if (["skull", "sclera", "cornea"].includes(sm.id)) continue;
          const geo = await buildSubmeshGeometry(sm, [0, 0, 0]);
          const c = sm.color || [0.4, 0.45, 0.5];
          const isAxis = sm.role === "optical_axis" || sm.id === "optical_axis";
          const isRibbon = (sm.mat === "ribbon") || String(sm.id || "").includes("ribbon");
          const isBody = sm.id === "mouse_body";
          const mat = new THREE.MeshStandardMaterial({{
            color: isBody ? new THREE.Color("#b5a795") : new THREE.Color().setRGB(isRibbon ? 0.92 : c[0], isRibbon ? 0.52 : c[1], isRibbon ? 0.14 : c[2], THREE.SRGBColorSpace),
            roughness: isAxis ? 0.2 : (isRibbon ? 0.32 : 0.48), metalness: isAxis ? 0.1 : (isBody ? 0.03 : 0.16),
            emissive: isAxis ? new THREE.Color(c[0] * 0.4, c[1] * 0.4, c[2] * 0.4) : new THREE.Color(0x000000),
            side: isRibbon ? THREE.DoubleSide : THREE.FrontSide,
          }});
          const mesh = new THREE.Mesh(geo, mat);
          mesh.userData = {{ isAxis }};
          grp.add(mesh);
        }}
        // Shift feet (Y = -39.3) flush onto FLOOR_Y = -250 and center mouse body around X = 0
        grp.position.set(18, FLOOR_Y + 39.3, 0);
      }} else {{
        // Rat rigs: place real full-body Rat mesh feet-flush on FLOOR_Y and mount head rig cleanly on head
        if (DATA.animals && DATA.animals.rat) {{
          const ratBody = decodeRatBodyMesh(DATA.animals.rat);
          ratBody.position.set(-42, FLOOR_Y, 0);
          grp.add(ratBody);
        }}
        const headGroup = new THREE.Group();
        for (const sm of DATA.rigs[rigId]) {{
          if (sm.role === "anatomy") continue;
          const geo = await buildSubmeshGeometry(sm, [0, 0, 0]);
          const c = sm.color || [0.4, 0.45, 0.5];
          const isAxis = sm.role === "optical_axis" || sm.id === "optical_axis";
          const isRibbon = (sm.mat === "ribbon") || String(sm.id || "").includes("ribbon");
          const isBody = sm.id === "mouse_body";
          const mat = new THREE.MeshStandardMaterial({{
            color: isBody ? new THREE.Color("#b5a795") : new THREE.Color().setRGB(isRibbon ? 0.92 : c[0], isRibbon ? 0.52 : c[1], isRibbon ? 0.14 : c[2], THREE.SRGBColorSpace),
            roughness: isAxis ? 0.2 : (isRibbon ? 0.32 : 0.48), metalness: isAxis ? 0.1 : (isBody ? 0.03 : 0.16),
            emissive: isAxis ? new THREE.Color(c[0] * 0.4, c[1] * 0.4, c[2] * 0.4) : new THREE.Color(0x000000),
            side: isRibbon ? THREE.DoubleSide : THREE.FrontSide,
          }});
          const mesh = new THREE.Mesh(geo, mat);
          mesh.userData = {{ isAxis }};
          headGroup.add(mesh);
        }}
        headGroup.position.set(4, FLOOR_Y + 57, 0);
        grp.add(headGroup);
      }}
      rigCache[rigId] = grp;
    }}
    const grp = rigCache[rigId];
    grp.traverse(o => {{ if (o.isMesh && o.userData.isAxis) o.visible = showAxes; }});
    rigAnchor.add(grp);
    const info = RIG_INFO[rigId];
    updateTetherLine(info.tetherStart[0], info.tetherStart[1]);
    document.getElementById("combo-title").textContent = info.title;
    document.getElementById("hud-head-cams").textContent = info.cams;
    document.querySelectorAll("#combo-rig-picker .rig-btn").forEach(b => b.classList.toggle("active", b.dataset.rig === rigId));
    document.querySelectorAll("tr.preset-row").forEach(tr => tr.classList.toggle("selected", tr.dataset.rig === rigId));
  }}

  function setCameraFocus(mode) {{
    document.querySelectorAll("#focus-presets .seg-btn").forEach(b => b.classList.toggle("on", b.dataset.focus === mode));
    const info = RIG_INFO[activeRig];
    if (mode === "cube") {{
      controls.target.set(0, 25, 0);
      camera.position.set(960, 520, 1040);
    }} else if (mode === "animal") {{
      const hy = FLOOR_Y + info.headHeight;
      const d = info.zoomDist;
      controls.target.set(0, hy, 0);
      camera.position.set(d * 0.85, hy + d * 0.55, d * 0.95);
    }} else if (mode === "top") {{
      controls.target.set(0, 0, 0);
      camera.position.set(20, 1240, 60);
    }} else if (mode === "side") {{
      controls.target.set(0, -10, 0);
      camera.position.set(0, 40, 1140);
    }}
    controls.update();
  }}

  document.querySelectorAll("#combo-rig-picker .rig-btn").forEach(b => b.addEventListener("click", () => selectRig(b.dataset.rig)));
  document.querySelectorAll("tr.preset-row").forEach(tr => tr.addEventListener("click", () => {{ selectRig(tr.dataset.rig); window.scrollTo({{ top: 0, behavior: "smooth" }}); }}));
  document.querySelectorAll("#focus-presets .seg-btn").forEach(b => b.addEventListener("click", () => setCameraFocus(b.dataset.focus)));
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
    const pw = Math.round(w * renderer.getPixelRatio());
    const ph = Math.round(h * renderer.getPixelRatio());
    if (canvas.width !== pw || canvas.height !== ph) {{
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
    window.__GUIDE_READY = true;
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
