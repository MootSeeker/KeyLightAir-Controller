---
name: circuit-reconstruction
description: Rebuild the original lamp circuit from photos, part identification and continuity measurements into a net list and a partial schematic. Use after the teardown to find out how supply, LED power stage and controller are connected.
---

# Circuit reconstruction

Only as deep as the project needs: supply path, LED power stage, control signals, connectors. Not a full copy of the board.

## Method
1. Start from known points: input connector, ground, LED connectors, identified ICs.
2. For each IC take the datasheet pinout and write the expected net per pin.
3. Turn the expectation into a continuity list for the user (from pin, to point, expected yes/no). Unpowered. Include checks that would **disprove** the idea.
4. Record nets in `Docs/reverse-engineering/netlist.md`: net, members, how known (`continuity`, `visible trace`, `datasheet inference`). Only the first two are evidence.
5. Resistor values from marking or measurement; in-circuit readings can be too low because of parallel paths, so mark them.
6. Recognise the LED stage: inductor and diode nearby → switching regulator; transistor and sense resistor without inductor → linear or switched. Confirm with the waveform before naming it.

## Output
- Net list and a block diagram first; a KiCad drawing of the partial circuit when it helps.
- The **interface sheet** for our electronics: per connector the pin, function, voltage, current, polarity, evidence level. This is the deliverable of phases 1 to 3.
- Remaining gaps in `Vault/Offene Punkte.md`.

A net that was not measured is never drawn as if it were known: mark it with `?`.
