---
name: pcb-review
description: Check a DeskLamp KiCad board for DRC, manufacturability, LED current paths, heat, EMC rules and fit in the lamp housing. Use before a board is accepted or ordered; the pcb-reviewer agent follows this skill.
---

# PCB review

Read-only.

1. DRC with all severities and schematic parity. Unconnected items and parity errors are blockers. Separate old from new.
2. Render both sides and view them.
3. Query facts with `pcbnew`: widths per net class, vias, copper-to-edge, courtyard overlaps.

## Checklist
- **Current:** width and via count for input and LED paths against the real current; temperature rise calculated.
- **Switching stage:** loop area, ground of input capacitor, sense traces separate and away from the switching node, feedback not crossing splits.
- **Heat:** copper under drivers, thermal vias, distance to electrolytics and to the LED carrier.
- **Radio:** antenna keep-out on all layers, metal of the housing.
- **Manufacturing:** fab limits, annular ring, mask slivers, silk on pads, polarity marks, hand-solder pads with thermal relief.
- **Fit:** outline, holes, connector position and orientation, heights against measured housing dimensions. Dimensions that are not `MEASURED` are a blocker for ordering.
- **Service:** test points reachable, programming possible in the lamp.

## Report
```
Verdict: PASS | PASS WITH NOTES | FAIL
DRC: <new> (old: <n>)   Unconnected: <n>   Parity: <n>
Blockers / Majors / Minors: <location> - <problem> - <evidence> - <fix>
Verified: <what, how>    Not verified: <what, why>
```
