---
name: component-selection
description: Choose and verify electronic parts (MPN, package, footprint, ratings, availability, cost) and keep the BOM. Use before a new part goes into a schematic, when a part is replaced, or when the BOM is prepared.
---

# Component selection

## Rules
- Never invent an MPN, pinout or value. Not checked against a datasheet in this session → "unverified".
- Store the datasheet in `Docs/datasheets/` (ask before downloading) and cite page or section.
- Prefer parts in stock at the assembler, solderable by hand (0603 or larger, no BGA), and present in the KiCad library.
- Few distinct values. Capacitor voltage at least twice the operating voltage; ceramic capacitors lose capacitance under DC bias, so check the curve.
- Ratings with margin for voltage, current **and** temperature inside a closed housing.

## Process
1. Function and limits, with the evidence level of every input.
2. Two or three candidates in a table: MPN, key values, package, price, stock with date, library.
3. Recommend one, one-line reason.
4. Schematic fields: `Value`, `Footprint`, `Manufacturer`, `MPN`, `LCSC` if used, `Datasheet`.
5. Compare the footprint with the datasheet drawing: pitch, pad size, pin 1, exposed pad.

Ordering is the user's action.
