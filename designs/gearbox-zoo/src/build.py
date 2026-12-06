"""Parametric 4-in-1 Print-in-Place Gearbox Zoo builder for FreeCAD 1.1.4.

Generates a single print-in-place sampler plate (and 4 standalone modules)
demonstrating four core 3D-printable robotics reduction mechanisms:
  1. Herringbone Planetary (4:1)     — Zs=9, Zp=9, Zr=27, m=2.0 mm
  2. Wolfrom Split-Ring (36:1)       — Zs=9, Zp1=9/Zr1=27 (m=2.0), Zp2=8/Zr2=27 (m=36/19)
  3. Cycloidal Drive (-10:1)         — N=11 pins, 10 lobes, e=1.5 mm, 4 output pins
  4. Strain-Wave / Harmonic (-20:1)  — Zc=42, Zf=40, m=1.25 mm, elliptical wave gen

Run with SkellyCAD's pinned FreeCAD Python:
  & '.cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin/python.exe' -B designs/gearbox-zoo/src/build.py
"""

from __future__ import annotations

import json
import math
import zipfile
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "generated" / "gearbox-zoo" / "r001"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Print-in-place tolerances (mm) tuned for 0.4 mm nozzle in PETG / PLA
BACKLASH = 0.22          # tangential / radial tooth flank clearance
PIP_RADIAL_GAP = 0.35    # radial clearance between concentric rotating parts
PIP_Z_GAP = 0.40         # vertical clearance between stacked rotating features

# Color palette (R, G, B) in 0..1 for FreeCAD ViewObjects & metadata export
COLORS = {
    "fixed": (0.29, 0.33, 0.41),   # Slate grey: tray, fixed rings, pins, circular spline
    "input": (0.90, 0.60, 0.14),   # Amber gold: thumb input knobs, sun, eccentric cam, wave gen
    "rolling": (0.16, 0.62, 0.56), # Teal: planets, compound planets, cycloidal disk, flexspline
    "output": (0.91, 0.44, 0.32),  # Coral: output rings, carriers, pointers
}

PART_METADATA: list[dict] = []


# ---------------------------------------------------------------------------
# Involute & cycloidal profile math
# ---------------------------------------------------------------------------

def _involute_point(rb: float, t: float) -> tuple[float, float]:
    """Point on an involute of a base circle of radius rb at parameter t."""
    x = rb * (math.cos(t) + t * math.sin(t))
    y = rb * (math.sin(t) - t * math.cos(t))
    return x, y


def involute_gear_wire(
    z: int,
    module: float,
    pressure_angle_deg: float = 20.0,
    internal: bool = False,
    clearance: float = 0.25,
    backlash: float = 0.0,
    phase_rad: float = 0.0,
    z_height: float = 0.0,
    pts_per_flank: int = 6,
    ellipse_dr: float = 0.0,
) -> Part.Wire:
    """Build a closed 2D involute gear wire at height z_height.

    For external gears, positive backlash thins the tooth slightly.
    For internal gears, positive backlash widens the tooth space slightly.
    If ellipse_dr > 0, applies a radial cos(2*theta) wave deformation of
    amplitude ellipse_dr (used to model the deflected flexspline).
    """
    alpha = math.radians(pressure_angle_deg)
    rp = 0.5 * module * z
    rb = rp * math.cos(alpha)

    if not internal:
        ra = rp + 0.90 * module          # slightly stubbed addendum for FDM strength
        rf = max(rp - (1.15 * module + clearance * 0.4), 0.3 * module)
    else:
        # Internal gear: tips point inward (ra_in), roots point outward (rf_out)
        ra = rp + (1.15 * module + clearance * 0.4)
        rf = rp - 0.85 * module

    # Half tooth angular thickness at pitch circle
    # External tooth: pi/(2z) - backlash/(2*rp)
    # Internal space (so tooth material is outside): pi/(2z) + backlash/(2*rp)
    if not internal:
        half_tooth = (math.pi / (2.0 * z)) - (backlash / (2.0 * rp))
    else:
        half_tooth = (math.pi / (2.0 * z)) + (backlash / (2.0 * rp))

    # Involute angle at pitch circle
    inv_alpha = math.tan(alpha) - alpha
    half_base_angle = half_tooth + inv_alpha

    r_start = max(rb, rf)
    r_end = ra

    def t_for_r(r: float) -> float:
        if r <= rb:
            return 0.0
        return math.sqrt(max((r / rb) ** 2 - 1.0, 0.0))

    t0 = t_for_r(r_start)
    t1 = t_for_r(r_end)

    # Precompute right flank polar (r, theta) from root to tip
    right_flank: list[tuple[float, float]] = []
    if rf < rb:
        # Radial fillet segment from rf to rb
        right_flank.append((rf, -half_base_angle))
    for i in range(pts_per_flank):
        t = t0 + (t1 - t0) * i / (pts_per_flank - 1)
        x, y = _involute_point(rb, t)
        r = math.hypot(x, y)
        ang = math.atan2(y, x)
        # Right flank sits at -(half_base_angle - ang)
        right_flank.append((r, -(half_base_angle - ang)))

    # Left flank is mirror of right flank, traversed tip -> root
    left_flank = [(r, -th) for (r, th) in reversed(right_flank)]

    pitch_step = 2.0 * math.pi / z
    verts: list[App.Vector] = []

    for k in range(z):
        base_th = k * pitch_step + phase_rad
        # Right flank (root -> tip)
        for r, dth in right_flank:
            th = base_th + dth
            rr = r + ellipse_dr * math.cos(2.0 * th)
            verts.append(App.Vector(rr * math.cos(th), rr * math.sin(th), z_height))
        # Left flank (tip -> root)
        for r, dth in left_flank:
            th = base_th + dth
            rr = r + ellipse_dr * math.cos(2.0 * th)
            verts.append(App.Vector(rr * math.cos(th), rr * math.sin(th), z_height))

    verts.append(verts[0])
    return Part.makePolygon(verts)


def extrude_spur_gear(
    z: int,
    module: float,
    height: float,
    z0: float = 0.0,
    backlash: float = BACKLASH,
    phase_rad: float = 0.0,
    bore_r: float = 0.0,
) -> Part.Shape:
    """Create a straight-cut external spur gear solid."""
    wire = involute_gear_wire(
        z=z, module=module, internal=False, backlash=backlash,
        phase_rad=phase_rad, z_height=z0,
    )
    face = Part.Face(wire)
    solid = face.extrude(App.Vector(0, 0, height))
    if bore_r > 0:
        bore = Part.makeCylinder(bore_r, height + 2.0, App.Vector(0, 0, z0 - 1.0))
        solid = solid.cut(bore)
    return solid


def extrude_internal_ring(
    z: int,
    module: float,
    outer_r: float,
    height: float,
    z0: float = 0.0,
    backlash: float = BACKLASH,
    phase_rad: float = 0.0,
) -> Part.Shape:
    """Create a straight-cut internal ring gear solid."""
    outer_circle = Part.makeCircle(outer_r, App.Vector(0, 0, z0))
    outer_face = Part.Face(Part.Wire([outer_circle]))
    inner_wire = involute_gear_wire(
        z=z, module=module, internal=True, backlash=backlash,
        phase_rad=phase_rad, z_height=z0,
    )
    inner_face = Part.Face(inner_wire)
    ring_face = outer_face.cut(inner_face)
    return ring_face.extrude(App.Vector(0, 0, height))


def make_herringbone_gear(
    z: int,
    module: float,
    height: float,
    helix_angle_deg: float = 20.0,
    internal: bool = False,
    outer_r: float = 0.0,
    z0: float = 0.0,
    backlash: float = BACKLASH,
    phase_rad: float = 0.0,
    bore_r: float = 0.0,
    slices_per_half: int = 4,
) -> Part.Shape:
    """Create a true double-helical (herringbone) external or internal gear.

    Twist direction reverses at mid-height so teeth form a self-centering V.
    For an internal ring meshing with external planets, pass the SAME sign of
    helix_angle_deg for ring and planets, and NEGATIVE for the sun.
    """
    rp = 0.5 * module * z
    half_h = 0.5 * height
    total_twist = (half_h * math.tan(math.radians(helix_angle_deg))) / rp

    def loft_half(z_start: float, z_end: float, twist_start: float, twist_end: float) -> Part.Shape:
        wires = []
        for i in range(slices_per_half + 1):
            frac = i / slices_per_half
            zz = z_start + (z_end - z_start) * frac
            tw = twist_start + (twist_end - twist_start) * frac
            w = involute_gear_wire(
                z=z, module=module, internal=internal, backlash=backlash,
                phase_rad=phase_rad + tw, z_height=zz, pts_per_flank=5,
            )
            wires.append(w)
        return Part.makeLoft(wires, True, True)

    bot_core = loft_half(z0, z0 + half_h, 0.0, total_twist)
    top_core = loft_half(z0 + half_h, z0 + height, total_twist, 0.0)
    core = bot_core.fuse(top_core)

    if not internal:
        solid = core
        if bore_r > 0:
            bore = Part.makeCylinder(bore_r, height + 2.0, App.Vector(0, 0, z0 - 1.0))
            solid = solid.cut(bore)
        return solid
    else:
        outer_cyl = Part.makeCylinder(outer_r, height, App.Vector(0, 0, z0))
        return outer_cyl.cut(core)


def make_knurled_knob(
    radius: float,
    height: float,
    z0: float,
    flutes: int = 12,
    flute_depth: float = 0.7,
    pointer: bool = True,
) -> Part.Shape:
    """Create a finger-friendly fluted thumb knob with an optional pointer rib."""
    pts = []
    n = flutes * 6
    for i in range(n):
        th = 2.0 * math.pi * i / n
        r = radius - flute_depth * 0.5 * (1.0 - math.cos(flutes * th))
        pts.append(App.Vector(r * math.cos(th), r * math.sin(th), z0))
    pts.append(pts[0])
    knob = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, height))
    if pointer:
        # Raised arrow/bar along +X on top face so rotation angle is obvious
        bar = Part.makeBox(
            radius * 0.95, 2.2, 1.4,
            App.Vector(0.0, -1.1, z0 + height),
        )
        knob = knob.fuse(bar)
    return knob


def make_cycloidal_disk_wire(
    n_pins: int,
    pin_circle_r: float,
    pin_r: float,
    ecc: float,
    z_height: float = 0.0,
    clearance: float = 0.25,
    n_pts: int = 240,
) -> Part.Wire:
    """Exact epitrochoid-offset profile for an (n_pins - 1)-lobed cycloidal disk."""
    R = pin_circle_r
    rr = pin_r + clearance
    N = n_pins
    verts = []
    for i in range(n_pts):
        phi = 2.0 * math.pi * i / n_pts
        psi = math.atan2(
            math.sin((1 - N) * phi),
            (R / (ecc * N)) - math.cos((1 - N) * phi),
        )
        x = R * math.cos(phi) - rr * math.cos(phi + psi) - ecc * math.cos(N * phi)
        y = -R * math.sin(phi) + rr * math.sin(phi + psi) + ecc * math.sin(N * phi)
        verts.append(App.Vector(x, y, z_height))
    verts.append(verts[0])
    return Part.makePolygon(verts)


# ---------------------------------------------------------------------------
# Document helper
# ---------------------------------------------------------------------------

def add_part(
    doc: App.Document,
    group: App.DocumentObjectGroup,
    name: str,
    shape: Part.Shape,
    role: str,
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> App.DocumentObject:
    """Add a positioned, color-tagged Part::Feature to a FreeCAD group."""
    placed = shape.copy()
    if offset != (0.0, 0.0, 0.0):
        placed.translate(App.Vector(*offset))
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = placed
    group.addObject(obj)
    if getattr(obj, "ViewObject", None) is not None:
        obj.ViewObject.ShapeColor = COLORS[role]
    PART_METADATA.append({
        "name": name,
        "group": group.Name,
        "role": role,
        "color": COLORS[role],
        "offset": list(offset),
        "volume_mm3": round(placed.Volume, 1),
    })
    return obj


# ---------------------------------------------------------------------------
# The 4 Mechanisms
# ---------------------------------------------------------------------------

def build_herringbone_planetary(
    doc: App.Document,
    center: tuple[float, float],
) -> tuple[App.DocumentObjectGroup, list[Part.Shape]]:
    """Bay 1: 4:1 Herringbone Planetary (Zs=9, Zp=9, Zr=27, m=2.0 mm)."""
    grp = doc.addObject("App::DocumentObjectGroup", "Bay1_Herringbone_Planetary_4to1")
    cx, cy = center
    off = (cx, cy, 0.0)

    m = 2.0
    zs, zp, zr = 9, 9, 27
    h = 12.0
    outer_r = 34.0
    orbit_r = 0.5 * m * (zs + zp)  # 18.0 mm

    # Fixed outer herringbone ring gear
    ring = make_herringbone_gear(
        z=zr, module=m, height=h, helix_angle_deg=20.0,
        internal=True, outer_r=outer_r, z0=0.0, backlash=BACKLASH,
    )
    add_part(doc, grp, "M1_Fixed_Ring_Z27", ring, "fixed", off)

    # Central sun gear (opposite helix sign to planets/ring) + thumb knob
    # Phase shift by half a tooth so sun tooth lands in planet valley at theta=0
    sun_gear = make_herringbone_gear(
        z=zs, module=m, height=h, helix_angle_deg=-20.0,
        internal=False, z0=0.0, backlash=BACKLASH,
        phase_rad=math.pi / zs,
    )
    sun_knob = make_knurled_knob(radius=7.5, height=7.0, z0=h, flutes=10, pointer=True)
    sun = sun_gear.fuse(sun_knob)
    add_part(doc, grp, "M1_Input_Sun_Z9", sun, "input", off)

    # 3 equally spaced herringbone planets at 0, 120, 240 deg
    # Planet 1 gets a raised coral output indicator dot on top so you can track orbit speed (1/4)
    shapes = [ring, sun]
    for i in range(3):
        ang = math.radians(120.0 * i)
        px = orbit_r * math.cos(ang)
        py = orbit_r * math.sin(ang)
        planet = make_herringbone_gear(
            z=zp, module=m, height=h, helix_angle_deg=20.0,
            internal=False, z0=0.0, backlash=BACKLASH,
            phase_rad=0.0, bore_r=2.5,
        )
        if i == 0:
            # Add a small pointer lug on top of Planet 1 to visually mark 4:1 carrier orbit
            lug = Part.makeCylinder(2.2, 2.2, App.Vector(4.5, 0.0, h))
            planet = planet.fuse(lug)
        planet.translate(App.Vector(px, py, 0.0))
        role = "output" if i == 0 else "rolling"
        add_part(doc, grp, f"M1_Planet_{i+1}_Z9", planet, role, off)
        shapes.append(planet)

    return grp, shapes


def build_wolfrom_split_ring(
    doc: App.Document,
    center: tuple[float, float],
) -> tuple[App.DocumentObjectGroup, list[Part.Shape]]:
    """Bay 2: 36:1 Wolfrom Split-Ring Planetary.

    Bottom stage (m1=2.0): Zs=9, Zp1=9, Zr1=27 (fixed) -> orbit_r = 18.0 mm.
    Top stage (m2=36/19): Zp2=8, Zr2=27 (rotating output) -> orbit_r = 18.0 mm.
    Output ring wraps down as an outer concentric skirt to Z=0 so every part
    prints directly on the build plate with zero supports!
    """
    grp = doc.addObject("App::DocumentObjectGroup", "Bay2_Wolfrom_SplitRing_36to1")
    cx, cy = center
    off = (cx, cy, 0.0)

    m1 = 2.0
    m2 = 36.0 / 19.0  # 1.8947368 mm -> exact 18.0 mm planet center distance
    zs, zp1, zr1 = 9, 9, 27
    zp2, zr2 = 8, 27
    h_bot = 6.8
    h_top = 6.8
    z_top = h_bot + PIP_Z_GAP  # 7.2 mm
    h_total = z_top + h_top    # 14.0 mm
    orbit_r = 18.0

    # 1. Fixed bottom ring gear (inner fixed stator, OD 31.2 mm)
    fixed_ring_od = 31.2
    fixed_ring = extrude_internal_ring(
        z=zr1, module=m1, outer_r=fixed_ring_od, height=h_bot,
        z0=0.0, backlash=BACKLASH,
    )
    add_part(doc, grp, "M2_Fixed_BottomRing_Z27", fixed_ring, "fixed", off)

    # 2. Rotating top output ring gear (Z27 @ m2) fused to a concentric outer skirt
    #    extending down to Z=0 (ID = fixed_ring_od + PIP_RADIAL_GAP, OD = 34.8 mm)
    #    so it rests directly on the build plate with zero overhang!
    out_ring_od = 34.8
    top_geared = extrude_internal_ring(
        z=zr2, module=m2, outer_r=out_ring_od, height=h_top,
        z0=z_top, backlash=BACKLASH,
    )
    skirt_outer = Part.makeCylinder(out_ring_od, z_top + 0.5, App.Vector(0, 0, 0.0))
    skirt_inner = Part.makeCylinder(fixed_ring_od + PIP_RADIAL_GAP, z_top + 1.0, App.Vector(0, 0, -0.5))
    skirt = skirt_outer.cut(skirt_inner)
    # Add a clear pointer notch/tab on top of the output ring along +X
    pointer_tab = Part.makeBox(5.0, 3.0, 2.2, App.Vector(out_ring_od - 5.5, -1.5, h_total))
    output_ring = top_geared.fuse(skirt).fuse(pointer_tab)
    add_part(doc, grp, "M2_Output_TopRing_Z27", output_ring, "output", off)

    # 3. Central input sun gear (meshes with bottom half of planets) + tall thumb knob
    sun_gear = extrude_spur_gear(
        z=zs, module=m1, height=h_bot, z0=0.0, backlash=BACKLASH,
        phase_rad=math.pi / zs,
    )
    sun_shaft = Part.makeCylinder(5.8, h_total - h_bot + 0.5, App.Vector(0, 0, h_bot - 0.2))
    sun_knob = make_knurled_knob(radius=7.5, height=6.5, z0=h_total, flutes=10, pointer=True)
    sun = sun_gear.fuse(sun_shaft).fuse(sun_knob)
    add_part(doc, grp, "M2_Input_Sun_Z9", sun, "input", off)

    # 4. 3 compound planets (bottom Z9 @ m1 + top Z8 @ m2 fused coaxially)
    shapes = [fixed_ring, output_ring, sun]
    for i in range(3):
        ang = math.radians(120.0 * i)
        px = orbit_r * math.cos(ang)
        py = orbit_r * math.sin(ang)
        p_bot = extrude_spur_gear(
            z=zp1, module=m1, height=h_bot + PIP_Z_GAP * 0.5,
            z0=0.0, backlash=BACKLASH, phase_rad=0.0, bore_r=2.2,
        )
        p_top = extrude_spur_gear(
            z=zp2, module=m2, height=h_top + PIP_Z_GAP * 0.5,
            z0=h_bot + PIP_Z_GAP * 0.5 - 0.1, backlash=BACKLASH,
            phase_rad=0.0, bore_r=2.2,
        )
        compound = p_bot.fuse(p_top)
        # Rotate each compound planet by its orbital angle so Zp2=8 aligns identically
        # with the Z=27 rings at 0, 120, and 240 deg (since 27/3 = 9 is exact).
        compound.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 120.0 * i)
        compound.translate(App.Vector(px, py, 0.0))
        add_part(doc, grp, f"M2_CompoundPlanet_{i+1}_Z9_Z8", compound, "rolling", off)
        shapes.append(compound)

    return grp, shapes


def build_cycloidal_drive(
    doc: App.Document,
    center: tuple[float, float],
) -> tuple[App.DocumentObjectGroup, list[Part.Shape]]:
    """Bay 3: -10:1 Cycloidal Drive (N=11 fixed pins, 10-lobe disk, e=1.5 mm)."""
    grp = doc.addObject("App::DocumentObjectGroup", "Bay3_Cycloidal_Drive_10to1")
    cx, cy = center
    off = (cx, cy, 0.0)

    n_pins = 11
    pin_circle_r = 25.0
    pin_r = 2.6
    ecc = 1.5
    h_disk = 11.0
    outer_r = 34.0

    # 1. Fixed outer ring housing with 11 integrated cycloidal pins
    ring_outer = Part.makeCylinder(outer_r, h_disk + 1.0, App.Vector(0, 0, 0.0))
    ring_inner = Part.makeCylinder(pin_circle_r + 1.2, h_disk + 3.0, App.Vector(0, 0, -1.0))
    housing = ring_outer.cut(ring_inner)
    for k in range(n_pins):
        ang = 2.0 * math.pi * k / n_pins
        pin = Part.makeCylinder(
            pin_r, h_disk + 1.0,
            App.Vector(pin_circle_r * math.cos(ang), pin_circle_r * math.sin(ang), 0.0),
        )
        housing = housing.fuse(pin)
    add_part(doc, grp, "M3_Fixed_PinRing_N11", housing, "fixed", off)

    # 2. 10-lobe cycloidal disk (shifted by +ecc along +X to match eccentric cam at theta=0)
    disk_wire = make_cycloidal_disk_wire(
        n_pins=n_pins, pin_circle_r=pin_circle_r, pin_r=pin_r,
        ecc=ecc, z_height=0.0, clearance=0.28, n_pts=240,
    )
    disk = Part.Face(disk_wire).extrude(App.Vector(0, 0, h_disk))
    # Eccentric bore (cam OD = 13.0 -> r = 6.5, bore r = 6.85)
    cam_r = 6.5
    ecc_bore = Part.makeCylinder(cam_r + PIP_RADIAL_GAP, h_disk + 2.0, App.Vector(0, 0, -1.0))
    disk = disk.cut(ecc_bore)
    # 4 output pin holes (hole r = 4.2 mm on r_out = 13.5 mm)
    r_out = 13.5
    hole_r = 4.2
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        hole = Part.makeCylinder(
            hole_r, h_disk + 2.0,
            App.Vector(r_out * math.cos(ang), r_out * math.sin(ang), -1.0),
        )
        disk = disk.cut(hole)
    # Place disk at eccentric offset (+ecc, 0)
    disk.translate(App.Vector(ecc, 0.0, 0.0))
    add_part(doc, grp, "M3_Cycloidal_Disk_10Lobes", disk, "rolling", off)

    # 3. Eccentric input cam (centered at (+ecc, 0) inside disk bore, with centered thumb knob on top)
    cam_body = Part.makeCylinder(cam_r, h_disk, App.Vector(ecc, 0.0, 0.0))
    cam_neck = Part.makeCylinder(4.8, 3.8, App.Vector(0.0, 0.0, h_disk - 0.5))
    cam_knob = make_knurled_knob(radius=7.0, height=6.5, z0=h_disk + 3.3, flutes=10, pointer=True)
    cam = cam_body.fuse(cam_neck).fuse(cam_knob)
    add_part(doc, grp, "M3_Input_EccentricCam", cam, "input", off)

    # 4. Output pin carrier (4 pins at r_out=13.5 starting at Z=0, joined by an open top ring at Z=h_disk+0.45)
    out_pin_r = hole_r - ecc - 0.45  # 4.2 - 1.5 - 0.45 = 2.25 mm (4.5 mm dia)
    z_ring = h_disk + 0.45
    ring_h = 2.6
    out_ring_outer = Part.makeCylinder(r_out + 2.8, ring_h, App.Vector(0, 0, z_ring))
    out_ring_inner = Part.makeCylinder(r_out - 2.8, ring_h + 1.0, App.Vector(0, 0, z_ring - 0.5))
    out_carrier = out_ring_outer.cut(out_ring_inner)
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        px = r_out * math.cos(ang)
        py = r_out * math.sin(ang)
        pin = Part.makeCylinder(out_pin_r, z_ring + ring_h, App.Vector(px, py, 0.0))
        out_carrier = out_carrier.fuse(pin)
    # Pointer tab on output ring along +X
    out_ptr = Part.makeBox(4.5, 2.6, 1.8, App.Vector(r_out + 2.0, -1.3, z_ring + ring_h))
    out_carrier = out_carrier.fuse(out_ptr)
    add_part(doc, grp, "M3_Output_PinCarrier", out_carrier, "output", off)

    return grp, [housing, disk, cam, out_carrier]


def build_strain_wave_harmonic(
    doc: App.Document,
    center: tuple[float, float],
) -> tuple[App.DocumentObjectGroup, list[Part.Shape]]:
    """Bay 4: -20:1 Strain-Wave / Harmonic Drive (Zc=42, Zf=40, m=1.25 mm).

    Modeled in its elliptically deflected working state so the 2-lobe engagement
    (teeth meshed at 0 & 180 deg, completely clear at 90 & 270 deg) is visually
    obvious in FreeCAD AND prints in-place with radial clearance to the wave cam!
    """
    grp = doc.addObject("App::DocumentObjectGroup", "Bay4_StrainWave_Harmonic_20to1")
    cx, cy = center
    off = (cx, cy, 0.0)

    m = 1.25
    zc = 42   # pitch radius = 26.25 mm
    zf = 40   # pitch radius = 25.00 mm
    dr = 0.5 * m * (zc - zf)  # 1.25 mm elliptical radial deflection
    h = 13.0
    outer_r = 34.0

    # 1. Fixed Circular Spline (internal gear Z=42)
    circ_spline = extrude_internal_ring(
        z=zc, module=m, outer_r=outer_r, height=h,
        z0=0.0, backlash=BACKLASH * 0.9,
    )
    add_part(doc, grp, "M4_Fixed_CircularSpline_Z42", circ_spline, "fixed", off)

    # 2. Flexspline (thin 1.1 mm compliant external gear Z=40, elliptically deflected by dr)
    flex_outer_wire = involute_gear_wire(
        z=zf, module=m, internal=False, backlash=BACKLASH * 0.9,
        phase_rad=0.0, z_height=0.0, pts_per_flank=4, ellipse_dr=dr,
    )
    # Inner elliptical bore of flexspline: root radius (~23.5 mm) - 1.15 mm wall = 22.35 mm +/- dr
    rf_flex = 0.5 * m * zf - 1.25 * m  # 23.4375 mm
    r_inner_base = rf_flex - 1.15      # ~22.29 mm
    inner_pts = []
    n_ell = 120
    for i in range(n_ell):
        th = 2.0 * math.pi * i / n_ell
        rr = r_inner_base + dr * math.cos(2.0 * th)
        inner_pts.append(App.Vector(rr * math.cos(th), rr * math.sin(th), 0.0))
    inner_pts.append(inner_pts[0])
    flex_inner_wire = Part.makePolygon(inner_pts)
    flex_face = Part.Face(flex_outer_wire).cut(Part.Face(flex_inner_wire))
    flexspline = flex_face.extrude(App.Vector(0, 0, h))
    # Small coral pointer notch on top of flexspline at +Y (90 deg) so slow -20:1 rotation is visible
    flex_ptr = Part.makeBox(2.4, 3.2, 2.0, App.Vector(-1.2, (r_inner_base - dr) - 0.3, h))
    flexspline = flexspline.fuse(flex_ptr)
    add_part(doc, grp, "M4_Flexspline_Output_Z40", flexspline, "rolling", off)

    # 3. Elliptical Wave Generator (input cam inside flexspline with PIP_RADIAL_GAP)
    r_cam_base = r_inner_base - PIP_RADIAL_GAP
    cam_pts = []
    for i in range(n_ell):
        th = 2.0 * math.pi * i / n_ell
        rr = r_cam_base + dr * math.cos(2.0 * th)
        cam_pts.append(App.Vector(rr * math.cos(th), rr * math.sin(th), 0.0))
    cam_pts.append(cam_pts[0])
    cam_outer = Part.Face(Part.makePolygon(cam_pts))
    # Skeletonize wave generator with 4 large weight-saving / see-through windows so you see the ellipse clearly
    cam_solid = cam_outer.extrude(App.Vector(0, 0, h - 1.0))
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        win = Part.makeCylinder(
            4.8, h + 2.0,
            App.Vector(12.2 * math.cos(ang), 12.2 * math.sin(ang), -1.0),
        )
        cam_solid = cam_solid.cut(win)
    # Raised elliptical axis bar + thumb knob
    axis_bar = Part.makeBox(36.0, 2.4, 1.5, App.Vector(-18.0, -1.2, h - 1.0))
    knob = make_knurled_knob(radius=7.5, height=6.5, z0=h - 1.0, flutes=10, pointer=True)
    wave_gen = cam_solid.fuse(axis_bar).fuse(knob)
    add_part(doc, grp, "M4_Input_WaveGenerator", wave_gen, "input", off)

    return grp, [circ_spline, flexspline, wave_gen]


# ---------------------------------------------------------------------------
# Base Tray connecting the 4 bays
# ---------------------------------------------------------------------------

def build_connecting_tray(
    doc: App.Document,
    centers: list[tuple[float, float]],
) -> Part.Shape:
    """Create a sleek 3.0 mm skeletal base frame linking the 4 fixed outer rings."""
    grp = doc.addObject("App::DocumentObjectGroup", "Base_Frame")
    tray_h = 3.0
    # Rounded square perimeter frame: 162 x 162 mm centered at origin
    half = 81.0
    frame = Part.makeBox(2 * half, 2 * half, tray_h, App.Vector(-half, -half, 0.0))
    # Cut out the 4 bay interiors (r=33.2 mm so it fuses cleanly into the 34 mm fixed rings,
    # except Bay 2 Wolfrom where the outer rotating skirt is OD 34.8 mm — leave 35.6 mm clearance
    # and anchor Bay 2 via 4 slim bottom bridges? Better: anchor Bay 2's inner fixed ring via a
    # 2.0 mm bottom spider? Wait: if Bay 2's skirt reaches Z=0, a bridge at Z=0 would hit the skirt!
    # Solution: Cut Bay 2's opening to r=35.4 mm and let Bay 2 be a captive drop-in / free bay
    # framed by the tray, OR add 3 tiny snap-in tabs! Even cleaner: leave a 0.5 mm radial gap
    # around Bay 2's rotating skirt so the skirt spins freely inside the tray!)
    for idx, (cx, cy) in enumerate(centers):
        if idx == 1:
            # Wolfrom: outer ring IS the rotating output skirt (OD 34.8), so give 0.6 mm radial clearance!
            cut_r = 35.4
        else:
            # Bays 1, 3, 4: outer ring is FIXED (OD 34.0), so fuse into it by 0.8 mm!
            cut_r = 33.2
        hole = Part.makeCylinder(cut_r, tray_h + 2.0, App.Vector(cx, cy, -1.0))
        frame = frame.cut(hole)

    # Cut a central diamond window to save filament and look sharp
    center_win = Part.makeCylinder(14.0, tray_h + 2.0, App.Vector(0, 0, -1.0))
    frame = frame.cut(center_win)

    add_part(doc, grp, "Tray_Connecting_Frame", frame, "fixed", (0.0, 0.0, 0.0))
    return frame


# ---------------------------------------------------------------------------
# Main build + exports + ZIP verification
# ---------------------------------------------------------------------------

def export_stl(shapes: list[Part.Shape], path: Path, linear_deflection: float = 0.08) -> None:
    compound = Part.makeCompound(shapes)
    mesh = MeshPart.meshFromShape(
        Shape=compound,
        LinearDeflection=linear_deflection,
        AngularDeflection=0.25,
        Relative=False,
    )
    mesh.write(str(path))


def verify_fcstd(path: Path) -> dict:
    with zipfile.ZipFile(path, "r") as zf:
        bad = zf.testzip()
        names = zf.namelist()
    return {
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "has_document_xml": "Document.xml" in names,
        "zip_integrity_ok": bad is None,
        "bad_member": bad,
    }


def main() -> None:
    doc = App.newDocument("GearboxZoo")

    # 2x2 layout, 88 mm center-to-center (fits easily on 180x180+ bed)
    centers = [
        (-44.0, +44.0),  # Top-Left:     Bay 1 - Herringbone Planetary (4:1)
        (+44.0, +44.0),  # Top-Right:    Bay 2 - Wolfrom Split-Ring (36:1)
        (-44.0, -44.0),  # Bottom-Left:  Bay 3 - Cycloidal Drive (-10:1)
        (+44.0, -44.0),  # Bottom-Right: Bay 4 - Strain-Wave Harmonic (-20:1)
    ]

    print("Building Bay 1: Herringbone Planetary (4:1)...")
    _, s1 = build_herringbone_planetary(doc, centers[0])

    print("Building Bay 2: Wolfrom Split-Ring (36:1)...")
    _, s2 = build_wolfrom_split_ring(doc, centers[1])

    print("Building Bay 3: Cycloidal Drive (-10:1)...")
    _, s3 = build_cycloidal_drive(doc, centers[2])

    print("Building Bay 4: Strain-Wave Harmonic (-20:1)...")
    _, s4 = build_strain_wave_harmonic(doc, centers[3])

    print("Building Connecting Base Frame...")
    tray = build_connecting_tray(doc, centers)

    doc.recompute()

    # Save native FreeCAD document
    fcstd_path = OUT_DIR / "gearbox-zoo.FCStd"
    doc.saveAs(str(fcstd_path))

    # Export standalone printable STLs (centered at origin for single-unit printing)
    print("Exporting individual and combined STLs...")
    export_stl(s1, OUT_DIR / "01-herringbone-planetary-4to1.stl")
    export_stl(s2, OUT_DIR / "02-wolfrom-split-ring-36to1.stl")
    export_stl(s3, OUT_DIR / "03-cycloidal-drive-10to1.stl")
    export_stl(s4, OUT_DIR / "04-strain-wave-harmonic-20to1.stl")

    # Export combined all-in-one print-in-place plate
    all_placed = [tray]
    for shapes, (cx, cy) in zip([s1, s2, s3, s4], centers):
        for sh in shapes:
            c = sh.copy()
            c.translate(App.Vector(cx, cy, 0.0))
            all_placed.append(c)
    export_stl(all_placed, OUT_DIR / "gearbox-zoo-all-in-one.stl")

    # Also export per-object STLs for color-coded preview rendering
    parts_dir = OUT_DIR / "parts_stl"
    parts_dir.mkdir(exist_ok=True)
    for meta in PART_METADATA:
        obj = doc.getObject(meta["name"])
        stl_file = parts_dir / f"{meta['name']}.stl"
        export_stl([obj.Shape], stl_file, linear_deflection=0.10)
        meta["stl"] = str(stl_file.relative_to(OUT_DIR))

    # Close document cleanly per SkellyCAD save-and-close policy
    App.closeDocument(doc.Name)

    # Verify saved FCStd
    fcstd_check = verify_fcstd(fcstd_path)
    manifest = {
        "fcstd": fcstd_check,
        "centers": {
            "Bay1_Herringbone_Planetary_4to1": list(centers[0]),
            "Bay2_Wolfrom_SplitRing_36to1": list(centers[1]),
            "Bay3_Cycloidal_Drive_10to1": list(centers[2]),
            "Bay4_StrainWave_Harmonic_20to1": list(centers[3]),
        },
        "parts": PART_METADATA,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("FCStd verification:", json.dumps(fcstd_check, indent=2))
    assert fcstd_check["has_document_xml"] and fcstd_check["zip_integrity_ok"], "FCStd check failed!"
    print("Done! Outputs in:", OUT_DIR)


if __name__ == "__main__":
    main()
