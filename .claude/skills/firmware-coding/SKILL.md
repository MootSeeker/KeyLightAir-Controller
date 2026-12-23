---
name: firmware-coding
description: Write or change the DeskLamp firmware (dimming, colour temperature, controls, optional local network interface) with host tests. Use from phase 6 or for small measurement helpers that run on a microcontroller.
---

# Firmware

The controller and framework are not chosen yet (phase 4). Do not pick one silently: propose, let the user decide, record it.

## Structure
- Pure logic (brightness and temperature to channel duty, gamma, fades, limits, button handling, settings) without hardware access, tested on the PC.
- Thin hardware layer: PWM or I2C, inputs, storage, radio.
- One header for pins, matching the schematic, and one for limits, each with its fact ID.

## Rules
- LED outputs are set to off as the first action after reset. Watchdog on. After a crash the lamp is off or at the last safe level, never at full power by accident.
- Clamp every input at the boundary: button, network, stored data. The sum limit of both channels is enforced in one function that every path uses.
- Controls at the lamp work without network. Network problems never block dimming.
- Settings have version and checksum; write rarely, to protect the flash.
- Network part, if there is one: local only, no cloud, no credentials in code or logs.
- Non-blocking, no unbounded allocation, no busy waiting.

## Tests
Write the test with the logic: 0 %, minimum, 100 %, both temperature ends, sum limit, invalid stored data, fade interrupted by a new command. Break the most important condition once to prove that its test fails.

## Done when
Build and tests ran and the output is reported, pins agree with the schematic, `firmware-reviewer` ran, vault updated. "Works on the lamp" is said only after the user tried it.
