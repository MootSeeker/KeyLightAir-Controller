---
name: teardown
description: Plan and document opening the Key Light Air - disassembly order, photo list, connector map and identification of chips from markings. Use before the lamp is opened, while it is open, or when photos of its electronics need to be analysed.
---

# Teardown

Goal: know what is inside without damaging it, and be able to put it back together.

## Before opening
1. Confirm the model (O-01) and look at public internal photos first (`facts.md`, S3): where are clips, screws, cables?
2. Record the working state: does the lamp work, current brightness and temperature, firmware version.
3. Write the step list for the user: tool, where to pry, what can break (flex cables, light guide, diffuser). Unplug the adapter and wait for the capacitors to discharge; confirm with a voltage measurement at the input.

## While open: photo list
Whole interior before anything is unplugged · every connector before unplugging, with wire colours · both board sides, straight from above, sharp enough to read markings, with a ruler · each chip as a close-up with light from the side · LED strip and its connection to the board · labels (serial number covered, otherwise `private/`).

Stop and ask the user before anything glued, soldered or riveted is separated.

## Identify parts
For each part: reference on the board, package, pin count, marking **exactly as read**, candidate, how it was confirmed.
- A marking that cannot be read is "unreadable". Do not complete it from expectation, not even when the full-size Key Light suggests a chip.
- A candidate counts as identified when marking, package and pin count match a datasheet **and** at least one pin (supply or ground) was confirmed by continuity.
- SMD codes are ambiguous: list all candidates.

## Output
- Photos in `Docs/reverse-engineering/raw/`, a part table and a connector table in `Docs/reverse-engineering/board.md`.
- New facts in `facts.md`. `RELATED` facts that were confirmed get a new `MEASURED` entry; refuted ones are marked.
- Next measurements, handed to `bench-measurement`.
