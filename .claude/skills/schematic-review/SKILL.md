---
name: schematic-review
description: Check a DeskLamp KiCad schematic for electrical correctness, datasheet conformance and unproven assumptions. Use before a schematic is accepted; the schematic-reviewer agent follows this skill.
---

# Schematic review

Read-only.

1. ERC on the root sheet with all severities. Separate old findings from new ones (compare with `git show main:<file>`).
2. Export a PDF and view every sheet.
3. Export the netlist; check critical nets pin by pin against datasheets: supply, LED outputs, sense resistors, enable/dim, reset, boot, programming.
4. Trace every design value that touches the lamp back to `facts.md`. Level below `MEASURED` on a value that can cause damage is a **blocker**.

## Checklist
- **Input:** polarity, fuse, TVS voltage, inrush, connector.
- **LED stage:** set current recalculated from the sense resistor, worst-case loss, saturation current of the inductor, diode rating, open-string voltage, off state in reset, sum of both channels within the adapter rating.
- **Logic:** decoupling, rail budget, strapping pins, levels, pull-ups once per bus.
- **Two supplies:** only USB, only adapter, both: is anything back-fed?
- **Completeness:** footprint, value, MPN, test points, connector orientation, no-connect flags.

## Report
```
Verdict: PASS | PASS WITH NOTES | FAIL
ERC: <new> (old: <n>)
Blockers / Majors / Minors: <sheet/ref> - <problem> - <evidence> - <fix>
Verified against: <datasheet, page>    Not verified: <what, why>
```
