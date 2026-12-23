---
name: pcb-design
description: Lay out the DeskLamp PCB in KiCad - outline from the original housing, placement, LED power stage, thermal copper, routing and verification. Use from phase 5 for any .kicad_pcb change.
---

# PCB design

## Gate
Schematic reviewed without blockers, outline and mounting holes measured on the original board or housing, part heights known.

## Order
1. Rules first: net classes with widths from the current, values the fab can build, copper-to-edge distance.
2. Outline, holes, connectors in the position of the original; keep-out for a radio antenna (no copper on any layer, away from metal parts of the lamp).
3. Placement: input protection at the connector, LED drivers next to their connector, small switching loop (input capacitor, switch, diode), sense resistor with separate sense traces, controller away from the switching nodes.
4. Heat: copper area and thermal vias from the calculated loss. The housing is closed and the LEDs heat it as well.
5. Route by hand: switching loops, sense lines, LED current paths, USB pair. The remaining signals may be autorouted.
6. Continuous ground plane, stitching vias, silkscreen with name, revision, pin 1, polarity and test point labels.

The author's Freerouting pipeline in `../BekantX/tools/pcb/` (`autoroute.py`, notes in its `Vault/Toolchain.md`) can be adapted. Copy what is needed into `tools/pcb/`; never change it over there.

## Verify
Refill zones, then DRC with schematic parity: zero errors, zero unconnected. View renders of both sides. Compare the outline with the original board. `pcb-reviewer` before the PR.
Not provable here: EMC, real temperatures, signal integrity. Say so.
