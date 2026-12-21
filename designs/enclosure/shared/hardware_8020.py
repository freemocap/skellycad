"""Shared 80/20 Inc. COTS hardware loader for SkellyCAD enclosure studies.

Loads the official vendor STEP reference files stored under
``designs/enclosure/references/8020-cots/`` and normalizes them into clean
canonical coordinate frames for mating fit and interference verification:

- ``load_rail_2020(length_mm=500.0)``:
    80/20 Part No. 20-2020 (20 x 20 mm, 5.26 mm slot mouth, 1.50 mm lip,
    11.99 mm inner cavity, 6.34 mm slot depth, 4.19 mm center bore).
    Normalized to X in [-10, 10], Y in [-10, 10], Z in [0, length_mm].

- ``load_fastener_75_3581(seat_mm=2.5, lip_mm=1.5)``:
    80/20 Part No. 75-3581 (M5 x 8.00 mm BHSCS + 3.00 mm slide-in economy T-nut).
    Normalized with rail contact face at Z = 0, screw axis along +Z (into rail):
      - Screw head underside at Z = -seat_mm (head extends to Z = -(seat_mm + 2.75))
      - Screw shaft extends from Z = -seat_mm to Z = 8.0 - seat_mm (into slot)
      - T-nut seated against the underside of the 1.50 mm slot lip:
        Z in [lip_mm, lip_mm + 3.0], oriented square with the X/Y rail axes.
"""
from __future__ import annotations

from pathlib import Path
import FreeCAD as App
import Part

V = App.Vector

ENCLOSURE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = ENCLOSURE_DIR / "references/8020-cots"
RAIL_STEP = REF_DIR / "8020-20-2020-x-500mm.step"
FASTENER_STEP = REF_DIR / "75-3581/8020-75-3581.STEP"

# Exact drawing constants from 8020.net/20-2020.html (mm)
RAIL_WIDTH = 20.0
RAIL_SLOT_MOUTH = 5.26
RAIL_SLOT_LIP = 1.50
RAIL_SLOT_CAVITY_WIDTH = 11.99
RAIL_SLOT_DEPTH = 6.34
RAIL_CORE_WIDTH = 7.32
RAIL_CENTER_BORE = 4.19

# Exact constants from 8020-75-3581.STEP (mm)
SCREW_LENGTH = 8.0
SCREW_HEAD_DIA = 9.5
SCREW_HEAD_HEIGHT = 2.75
TNUT_THICKNESS = 3.0

_CACHED_RAIL: Part.Shape | None = None
_CACHED_FASTENER: tuple[Part.Shape, Part.Shape] | None = None


def load_rail_2020(length_mm: float = 500.0) -> Part.Shape:
    """Return a copy of the exact 80/20 20-2020 extrusion in [-10,10]^2 x [0, length_mm]."""
    global _CACHED_RAIL
    if _CACHED_RAIL is None:
        raw = Part.Shape()
        raw.read(RAIL_STEP.as_posix())
        # Native STEP is centered at Z in [-250, 250]; shift to Z in [0, 500].
        shifted = raw.copy()
        shifted.translate(V(0, 0, -shifted.BoundBox.ZMin))
        _CACHED_RAIL = shifted
    rail = _CACHED_RAIL.copy()
    if abs(length_mm - 500.0) > 1e-4:
        if length_mm < 500.0:
            rail = rail.common(Part.makeBox(22.0, 22.0, length_mm, V(-11.0, -11.0, 0.0)))
        else:
            raise ValueError(f"Requested rail length {length_mm} exceeds 500 mm STEP stock")
    return rail


def load_fastener_75_3581(seat_mm: float = 2.5, lip_mm: float = RAIL_SLOT_LIP) -> tuple[Part.Shape, Part.Shape]:
    """Return (screw_shape, tnut_shape) aligned to Z=0 rail contact face, +Z into rail slot."""
    global _CACHED_FASTENER
    if _CACHED_FASTENER is None:
        raw = Part.Shape()
        raw.read(FASTENER_STEP.as_posix())
        screw_raw, tnut_raw = raw.Solids[0].copy(), raw.Solids[1].copy()
        # Native STEP centerline is (Y=26.950, Z=-17.102), screw axis +X,
        # under-head plane at X=-4.913, T-nut top face at X=+0.087, T-nut rotated 30 deg in YZ.
        cy, cz = 26.950, -17.102
        head_x = -4.913
        tnut_x = 0.0867962

        def _norm(shape: Part.Shape, ref_x: float, unrotate_deg: float = 0.0) -> Part.Shape:
            s = shape.copy()
            s.translate(V(-ref_x, -cy, -cz))
            if unrotate_deg:
                s.rotate(V(0, 0, 0), V(1, 0, 0), unrotate_deg)
            # Rotate +X axis to +Z axis (rotate -90 deg about Y)
            s.rotate(V(0, 0, 0), V(0, 1, 0), -90.0)
            return s

        screw_norm = _norm(screw_raw, head_x, 0.0)
        # Unrotate 30 deg so the T-nut flats (and 45-deg bottom bevels) align with X/Y.
        tnut_norm = _norm(tnut_raw, tnut_x, 30.0)
        _CACHED_FASTENER = (screw_norm, tnut_norm)

    screw = _CACHED_FASTENER[0].copy()
    screw.translate(V(0, 0, -seat_mm))
    tnut = _CACHED_FASTENER[1].copy()
    tnut.translate(V(0, 0, lip_mm))
    return screw, tnut


def place_fastener(
    contact_point: App.Vector,
    inward_into_bracket: App.Vector,
    rail_axis: App.Vector,
    seat_mm: float = 2.5,
    lip_mm: float = RAIL_SLOT_LIP,
) -> tuple[Part.Shape, Part.Shape]:
    """Place the 80/20 75-3581 screw & T-nut at a bracket bore.

    ``contact_point`` lies on the rail outer face (Z=0 of the fastener).
    ``inward_into_bracket`` points from the rail face into the bracket (opposite of screw tip).
    ``rail_axis`` points along the 2020 rail length (aligns the T-nut flats with the slot).
    """
    screw, tnut = load_fastener_75_3581(seat_mm=seat_mm, lip_mm=lip_mm)
    z_dir = (-inward_into_bracket).normalize()  # +Z points into the rail slot
    x_dir = rail_axis.normalize()
    y_dir = z_dir.cross(x_dir).normalize()
    x_dir = y_dir.cross(z_dir).normalize()
    mat = App.Matrix(
        x_dir.x, y_dir.x, z_dir.x, contact_point.x,
        x_dir.y, y_dir.y, z_dir.y, contact_point.y,
        x_dir.z, y_dir.z, z_dir.z, contact_point.z,
        0.0, 0.0, 0.0, 1.0,
    )
    screw = screw.transformGeometry(mat) if False else screw.transformed(mat)
    tnut = tnut.transformed(mat)
    return screw, tnut
