---
name: protocol-analysis
description: Capture and decode how the original controller drives the LEDs (I2C, PWM, enable, UART boot log) and the lamp's local HTTP API. Use when signals between the radio module and the LED electronics have to be understood.
---

# Protocol analysis

Question to answer: which signals produce a given brightness and colour temperature, and what happens at power-on, power-off and in between?

## Method: known stimulus, one change at a time
1. Set the state over the stock API (`Docs/stock-http-api.md`), read it back.
2. Capture the bus. 3. Change exactly one value. 4. Capture again and compare.

Series: brightness 0, 3, 10, 25, 50, 75, 100 % at fixed temperature · temperature 143, 200, 250, 300, 344 at fixed brightness · on/off · power-on from cold · fade between two values. Repeat one point to prove it is reproducible.

## Connecting the logic analyser
- Measure the signal level first (`bench-measurement`). The analyser input must tolerate it.
- Ground first, then signals. The analyser connects lamp ground to the PC: check for a voltage between the two grounds before connecting.
- Listen only. Do not drive a bus that the original controller owns.
- Sample at 10 times the signal rate or more. PWM duty at low brightness needs far more.

## Decode
- I2C: address, register, data, order, timing, ACK. Compare with the datasheet of the chip that was **identified on our board**, not with the one from the full-size Key Light.
- Test hypotheses F-020 to F-025 explicitly: confirmed, refuted or not testable.
- UART: receive only. A boot log can contain Wi-Fi data: `private/`.
- Derive the mapping (brightness, temperature) → (warm, cool duty) as a table first, then as a formula. State the error of the formula.

## Boundaries
- Traffic captures only of the user's own lamp in the user's own network.
- Reading the flash is a last resort for understanding, needs the user's OK, and the dump stays in `private/`. We do not need the original firmware to build our own.

## Output
`Docs/reverse-engineering/signals.md`: signal table (name, level, direction, idle state), sequences at power-on and off, mapping table, open questions. Captures in `raw/` or `private/`. Facts in `facts.md`.
