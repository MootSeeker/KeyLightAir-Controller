# Measurement plan (multimeter only)

Available instrument: one multimeter; model, ranges and frequency function are still unknown. Work through one block, report the readings, then continue. Blocks B and C use the names from the FCC photos and must be compared with our board first.

**Before every step:** red lead in the V/Ω socket, not in the A socket. A lead left in the A socket shorts whatever is measured as a voltage.
**Stop and unplug:** smell, heat, a voltage outside the expected range, a slipped probe.

## Block A: lamp closed

| ID | What | How | Expected | Stop if | Decides |
| --- | --- | --- | --- | --- | --- |
| M-01 | Adapter label | read output voltage, current, polarity symbol | 13 V DC, 2 A | | F-001 |
| M-02 | Lamp label | read the model number, not the serial number | 20LAB9901 | | F-009 |
| M-03 | Adapter output, no load | adapter in the mains, **not** connected to the lamp. DC volts, range 20 V or auto. Red inside the plug, black on the outer sleeve; do not bridge the two | 12.3–13.7 V (13 V ± 5 %, our assumption). A minus sign means the sleeve is positive | above 15 V | F-001, input polarity |
| M-04 | Function | lamp on; warm, cold, 3 % and 100 %. Note flicker, noise, faults | works | | condition before opening |
| M-05 | Stock API | `GET /accessory-info` and `GET /lights` (`Docs/stock-http-api.md`) | product name, firmware version | | API facts; stimulus for block C |

## Opening the lamp

Preconditions: block A done, adapter unplugged, lamp off for at least 30 minutes (hot resistors, F-034). Lay the lamp on its front on a soft cloth. Remove the eight edge screws and photograph their positions. Lift the cover slowly: **the DC jack and the switch are soldered to the board** (F-036). Photograph before unplugging anything. If the cover does not come off without force, stop: there may be hidden clips or glue.

First photos: whole interior, board top and bottom straight from above, board name (is it SA-7707 V1.0?), U2, Q2, Q5, both LED connectors with wire colours.

## Block B: lamp open, adapter unplugged

Reference names come from the FCC photos (`board.md`). If our board looks different, stop and send photos. First check: DC volts at the input pads (+ and −) below 1 V.

| ID | What | How | Expected | Decides |
| --- | --- | --- | --- | --- |
| M-10 | Resistor wiring | resistance across each of the four 3 Ω resistors, minus the reading with the probes touching | about 3 Ω: not directly in parallel; about 1.5 Ω: in parallel | F-034, factor for M-22 |
| M-11 | Short check | resistance between input + and −, switch on, wait until it settles | not near 0 Ω | safe to power |
| M-12 | LED connector pinout | continuity from every connector pin to input +, input −, and both ends of the nearest resistors; plugs disconnected | one pin per connector at input + or at a resistor | common side, F-034 |
| M-13 | Transistors | continuity from the pins of Q2 and Q5 to input − and to the resistors | one pin at −, one towards the resistors | low-side switch |
| M-14 | U2 | read the marking in raking light; continuity pin 14 to input − | PCA9635 (exact marking may differ) | F-032 |

A multimeter diode test drives only about 2–3 V. A string of several LEDs shows "open" in **both** directions, so this neither proves a defect nor the polarity. Polarity comes from M-20.

## Block C: lamp open, powered from the original adapter

Board on an insulating surface, nothing conductive below it. The 3 Ω resistors get hot: do not touch, also not after switching off. One channel at a time: temperature 344 for warm, 143 for cold; check that the other channel is really off. Use 100 %: below that the LEDs are probably switched at 97 kHz (F-038) and a multimeter reading is unreliable.

| ID | What | How | Expected | Decides |
| --- | --- | --- | --- | --- |
| M-20 | String voltage and polarity | DC volts across each LED connector at 100 %, both channels | below the supply voltage | LED data for any design |
| M-21 | Logic rail | DC volts across C8, next to U2 | about 3.3 V | supply of our controller |
| M-22 | String current | DC volts across **each** 3 Ω resistor at 100 %; I = U / 3 Ω. Parallel resistors: add both currents; series: equal currents | total below 2 A | LED current per channel, resistor heat |
| M-23 | Supply under load | DC volts at the input pads at 100 % | close to M-03 | power balance |
| M-24 | Off state | string voltage and resistor voltage with the lamp off by software | about 0 V at the resistor | leakage, F-028 |
| M-25 | Temperature | after 30 min at 100 %, only if the multimeter has a thermocouple | | thermal budget |

Cross-check: supply voltage = string voltage + voltage across the resistors + a small drop at the transistor. If that does not add up, F-034 is wrong.

## Not possible with a multimeter

PWM frequency and waveform, I2C traffic, ripple, start-up pulses.

- **Variant A** (keep the LED stage, own controller) looks more feasible than first thought: if U2 is a PCA9635, its registers are documented and the original traffic need not be recorded. Mode settings and address of the other model (F-021, F-024) would be the starting point, to be tested with our own controller.
- **Variant B** (own board including LED drivers) needs only the results of blocks B and C. Commissioning a switching LED driver without an oscilloscope remains hard to verify.
