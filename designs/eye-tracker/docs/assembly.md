# Eye Trackers — Assembly and Selection Guide

## Overview

Each species and variant maintains its own authoritative selection
(`active-model.json`) and candidate (`review-model.json`) records. Keep matched
parts together — especially captive print-in-place holders and matched PCB caps.

## Selected and candidate release guides

- **Mouse monocular (selected R19 + Product Guide):** See the complete
  illustrated build, attach/detach, and focus guide at
  [releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.md](../../../releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.md)
  and its [PDF packet](../../../releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.pdf).
- **Rat binocular dual-eye (R43 review):** See
  [rat/variants/binocular/README.md](../rat/variants/binocular/README.md) and the
  validated captive print-in-place pack at
  [releases/eye-tracker/freemocap-binocular-rodent-eye-tracker/freemocap-binocular-rodent-eye-tracker.md](../../../releases/eye-tracker/freemocap-binocular-rodent-eye-tracker/freemocap-binocular-rodent-eye-tracker.md).
- **Rat eye + world (W06 review):** See
  [rat/variants/eye-world/README.md](../rat/variants/eye-world/README.md) and the
  corrected captive print-in-place pack at
  [releases/eye-tracker/freemocap-eye-world-rodent-eye-tracker/freemocap-eye-world-rodent-eye-tracker.md](../../../releases/eye-tracker/freemocap-eye-world-rodent-eye-tracker/freemocap-eye-world-rodent-eye-tracker.md).
- **Marmoset and human:** Reference anatomy and placeholders only; no complete
  assembly selected.

## Engineering workflows

- Camera-to-eye targeting and ribbon clearance: [docs/eye-tracker-targeting.md](../../../docs/eye-tracker-targeting.md)
- Species anatomy registration and print derivatives: [docs/species-anatomy-workflow.md](../../../docs/species-anatomy-workflow.md)
- Validating the mouse selection and shared geometry: run `./tools/cad/cad.ps1 validate`

## Validation honesty

Geometry validity, watertight STL checks, and anatomical overlay alignment do
not establish physical fit or surgical/experimental readiness. Consult each
variant's README for its current fit-trial status.
