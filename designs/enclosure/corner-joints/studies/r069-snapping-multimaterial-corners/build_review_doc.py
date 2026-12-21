"""Create a clean, grouped, color-ready FreeCAD review showcase for R069."""
from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile
import FreeCAD as App

ROOT = Path(__file__).resolve().parents[5]
GEN = ROOT / "generated/enclosure/r069-snapping-multimaterial-corners"
ASM_FCSTD = GEN / "r069-snapping-corners-assembly.FCStd"
PARTS_FCSTD = GEN / "r069-snapping-corners.FCStd"
SHOWCASE_FCSTD = GEN / "r069-review-showcase.FCStd"

V = App.Vector


def _add_part(doc, group, name: str, shape, shift: App.Vector | None = None):
    obj = doc.addObject("Part::Feature", name)
    s = shape.copy()
    if shift is not None:
        s.translate(shift)
    obj.Shape = s
    group.addObject(obj)
    return obj


def build_showcase():
    asm_doc = App.openDocument(str(ASM_FCSTD))
    parts_doc = App.openDocument(str(PARTS_FCSTD))

    out_p = asm_doc.getObject("Outer_PETG").Shape.copy()
    out_t = asm_doc.getObject("Outer_TPU95A").Shape.copy()
    in_p = asm_doc.getObject("Inner_PETG").Shape.copy()
    in_t = asm_doc.getObject("Inner_TPU95A").Shape.copy()
    rails = [o.Shape.copy() for o in asm_doc.Objects if o.Name.startswith("Rail_8020_2020_")]
    screws = [(o.Name, o.Shape.copy()) for o in asm_doc.Objects if o.Name.startswith("Screw_")]
    tnuts = [(o.Name, o.Shape.copy()) for o in asm_doc.Objects if o.Name.startswith("TNut_")]

    out_p_bed = parts_doc.getObject("Outer_PETG").Shape.copy()
    out_t_bed = parts_doc.getObject("Outer_TPU95A").Shape.copy()
    in_p_bed = parts_doc.getObject("Inner_PETG").Shape.copy()
    in_t_bed = parts_doc.getObject("Inner_TPU95A").Shape.copy()

    App.closeDocument(asm_doc.Name)
    App.closeDocument(parts_doc.Name)

    doc = App.newDocument("R069_Review_Showcase")

    # 1. Full assembled corner + 3 official 80/20 20-2020 rails + 12 official 75-3581 fasteners
    g_asm = doc.addObject("App::DocumentObjectGroup", "01_Assembled_With_8020")
    g_asm.Label = "01 Assembled + 80/20 Rails & Fasteners"
    _add_part(doc, g_asm, "Asm_Outer_PETG", out_p)
    _add_part(doc, g_asm, "Asm_Outer_TPU95A", out_t)
    _add_part(doc, g_asm, "Asm_Inner_PETG", in_p)
    _add_part(doc, g_asm, "Asm_Inner_TPU95A", in_t)

    g_rails = doc.addObject("App::DocumentObjectGroup", "01b_Rails_8020_2020")
    g_rails.Label = "80/20 20-2020 Rails (Spacebar to toggle)"
    g_asm.addObject(g_rails)
    for i, r in enumerate(rails, 1):
        _add_part(doc, g_rails, f"Rail_8020_2020_{i}", r)

    g_fast = doc.addObject("App::DocumentObjectGroup", "01c_Fasteners_75_3581")
    g_fast.Label = "80/20 75-3581 M5x8 + T-Nuts (Spacebar to toggle)"
    g_asm.addObject(g_fast)
    for name, sc in screws:
        _add_part(doc, g_fast, name, sc)
    for name, tn in tnuts:
        _add_part(doc, g_fast, name, tn)

    # 2. Exploded snap-together view (Inner shifted +22,+22,+22 along snap axis, zero rails in the way)
    g_exp = doc.addObject("App::DocumentObjectGroup", "02_Exploded_Snap_Interface")
    g_exp.Label = "02 Exploded Snap-Together View"
    exp_origin = V(135.0, 0.0, 0.0)
    _add_part(doc, g_exp, "Exp_Outer_PETG", out_p, exp_origin)
    _add_part(doc, g_exp, "Exp_Outer_TPU95A", out_t, exp_origin)
    _add_part(doc, g_exp, "Exp_Inner_PETG", in_p, exp_origin + V(22.0, 22.0, 22.0))
    _add_part(doc, g_exp, "Exp_Inner_TPU95A", in_t, exp_origin + V(22.0, 22.0, 22.0))

    # 3. Standalone Outer Corner on print bed (Z = 0)
    g_out = doc.addObject("App::DocumentObjectGroup", "03_Outer_Corner_PrintBed")
    g_out.Label = "03 Outer Corner Standalone (Print Orientation)"
    _add_part(doc, g_out, "Print_Outer_PETG", out_p_bed, V(265.0, 0.0, 0.0))
    _add_part(doc, g_out, "Print_Outer_TPU95A", out_t_bed, V(265.0, 0.0, 0.0))

    # 4. Standalone Inner Corner on print bed (Z = 0, central triangle flat)
    g_in = doc.addObject("App::DocumentObjectGroup", "04_Inner_Corner_PrintBed")
    g_in.Label = "04 Inner Corner Standalone (Print Orientation)"
    _add_part(doc, g_in, "Print_Inner_PETG", in_p_bed, V(385.0, 30.0, 0.0))
    _add_part(doc, g_in, "Print_Inner_TPU95A", in_t_bed, V(385.0, 30.0, 0.0))

    doc.recompute()
    doc.saveAs(SHOWCASE_FCSTD.as_posix())
    App.closeDocument(doc.Name)

    with ZipFile(SHOWCASE_FCSTD) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None
    print(f"Saved verified review showcase: {SHOWCASE_FCSTD}")


if __name__ == "__main__":
    build_showcase()
