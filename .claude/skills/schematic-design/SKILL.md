---
name: schematic-design
description: Create or change KiCad schematics for the DeskLamp electronics (power input, LED drivers, controller, connectors, controls). Use from phase 5 for any .kicad_sch change.
---

# Schematic design

## Gate
Interface sheet exists (`circuit-reconstruction`), values that can damage something are `MEASURED`, architecture is decided. Otherwise stop and name what is missing.

## Before drawing
Block diagram with power tree and currents, pin budget of the controller, connector list. Show it to the user.

## Rules
- Input: fuse or current limit, reverse-polarity protection, TVS suited to the supply, bulk capacitance. Same connector and polarity as the original adapter, verified.
- Every IC: decoupling per supply pin, reference circuit from the datasheet cited on the sheet.
- LED outputs: hardware current limit, defined off state in reset (`led-driver-design`), test points for string voltage and current sense.
- Controller: reset and boot circuits, programming header, UART test pads. USB must not feed the lamp supply and the supply must not feed USB.
- Every external pin has ESD protection. Connector pin 1 and mating part are noted.
- Meaningful net names; every unused pin has a no-connect flag; every symbol has value, footprint and MPN.
- A value that rests on something other than a measurement gets the text `ASSUMPTION` on the sheet and an open item.

## Editing
Work with scripts or KiCad itself, one change at a time. Re-open the file afterwards to prove that it loads. Never remove the user's own work without saying so.

## Done when
ERC on the root sheet reported with the difference to before, PDF viewed, `schematic-reviewer` ran, vault updated.
