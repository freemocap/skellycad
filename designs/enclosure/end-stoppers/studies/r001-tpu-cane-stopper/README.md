# R001 TPU Cane-Tip End Stopper for 2020 Extrusion

- **Parent:** None (initial study in `designs/enclosure/end-stoppers`)
- **Status:** Review candidate (geometry passed; physical TPU fit untested)
- **Mating stock:** 80/20 Inc. `20-2020` 20 × 20 mm four-slot aluminum extrusion (`5.26 mm` slot mouth, `Ø4.19 mm` center bore) [@eightyTwentyProfile2020Enclosure]

![TPU cane-tip end stopper and 14 mm fit-check ring](../../../docs/images/r001-tpu-end-stopper-hero.png)

## Goal

Provide a chunky, support-free TPU slip-on bumper boot (shaped like a rubber
cane tip / ferrule) that pushes firmly onto each cut end of a 2020 aluminum
extrusion and stays seated by elastic friction without fasteners.

## Geometry and retention design

![Computed CAD cross-sections at Z=25 mm and Y=0 mm](../../../docs/images/r001-tpu-end-stopper-sections.png)

| Parameter | Value | Purpose |
| --- | --- | --- |
| Total height | `44.0 mm` (`1.73 in`) | ~1.7 in of cushioned rubber-like bumper coverage per rail end |
| Base cushion pad | `12.0 mm` (`0.47 in`) | Thick impact-absorbing base below the cut aluminum end |
| Socket engagement depth | `32.0 mm` (`1.26 in`) | Resists lateral knock-off while remaining hand-installable |
| Flared bumper foot | `34.0 × 34.0 mm` (`R8.0` corners) | Wide cane-tip stance with `1.5 mm × 45°` print bevel and `0.6 mm` waffle tread |
| Upper sleeve | `28.4 × 28.4 mm` (`R5.2` corners) | `4.1 mm` flat wall thickness (`3.29 mm` min corner wall) + two `0.8 mm` grip rings |
| Nominal pocket | `20.20 × 20.20 mm` | `+0.10 mm/side` baseline flat clearance + `2.0 mm` top entry funnel |
| Corner relief flutes (4×) | `R0.85 mm` at `(±9.75, ±9.75)` | `≥0.50 mm` radial clearance even for sharp or burred aluminum cut corners |
| Vertical grip beads (8×) | `R0.90 mm`, `0.20 mm/side` interference | Localized TPU compression on flat aluminum wings for firm hand-push retention |
| Tapered T-slot ribs (4×) | `4.90 mm` entry → `5.36 mm` seat, `2.1 mm` deep | Self-aligns and gently wedges inside the `5.26 mm` slots; leaves `4.24 mm` open channel behind each rib so trapped air vents freely during insertion |

![Assembled pair of TPU end stoppers on both ends of a 2020 rail](../../../docs/images/r001-tpu-end-stopper-assembled.png)

![Half cutaway showing seated 2020 extrusion and 12 mm base cushion](../../../docs/images/r001-tpu-end-stopper-cutaway.png)

## Promoted deliverables

- Full end stopper (print 2 for both ends of a rail):
  - [r001-enclosure-tpu-end-stopper.stl](../../../exports/r001-enclosure-tpu-end-stopper.stl) (`26.5 cm³`; ~`20 g` at 20% infill, `32 g` solid)
  - [r001-enclosure-tpu-end-stopper.step](../../../exports/r001-enclosure-tpu-end-stopper.step)
  - [r001-enclosure-tpu-end-stopper.FCStd](../../../exports/r001-enclosure-tpu-end-stopper.FCStd)
- Quick 14 mm fit-check collar (~10–12 min print, ~`4 g` TPU):
  - [r001-enclosure-tpu-fit-ring.stl](../../../exports/r001-enclosure-tpu-fit-ring.stl)

## Recommended print settings (90A–95A TPU)

- **Orientation:** Base-down (`Z = 0` waffle tread flat on build plate), **no supports** (all external slopes ≤ 45°; bottom tread bridges ≤ 1.6 mm).
- **Material:** 95A (or 90A+) TPU.
- **Nozzle / layers:** 0.4 mm nozzle, 0.2 mm layer height.
- **Perimeters / infill:** 4 walls (`~1.6 mm` shell), 5–6 top/bottom layers, **15–20% gyroid infill** (gives realistic cushioned cane-tip squish inside the 12 mm base while keeping sleeve hoop stiffness firm).
- **Fit test first:** Print `r001-enclosure-tpu-fit-ring.stl` first and test shove-on force on your 2020 rail. To tune grip for a specific TPU roll or printer flow rate, adjust `GRIP_INTERFERENCE_MM` (default `0.20 mm`) or `RIB_WIDTH_BOTTOM` (`5.36 mm`) in [build.py](build.py) and rebuild.

## Verification status

- **Geometry (passed):** Solid validity, STEP volume round-trip, closed watertight STL verification (FreeCAD `MeshPart.isSolid()` and independent `trimesh` audit: `1` shell, watertight), zero sharp-corner interference, verified `0.20 mm/side` bead compression, `4.1 mm` flat wall / `3.29 mm` min corner wall, `4.24 mm` air-vent clearance, and ZIP + `Document.xml` native `.FCStd` reopen check.
- **Physical fit (untested):** Print `r001-enclosure-tpu-fit-ring.stl` and verify hand-push installation and pull-off resistance on physical 20-2020 stock before batch printing.

## Rebuilding

```powershell
& '.cad-tools\FreeCAD_1.1.4-Windows-x86_64-py311\bin\python.exe' -B designs\enclosure\end-stoppers\studies\r001-tpu-cane-stopper\build.py
& 'tools\cad\.venv\Scripts\python.exe' -B designs\enclosure\end-stoppers\studies\r001-tpu-cane-stopper\plot_sections.py
```
