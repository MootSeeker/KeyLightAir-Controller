---
name: bench-measurement
description: Write safe step-by-step measurement procedures for the lamp (supply, rails, LED strings, currents, temperature) and record the readings as evidence. Use when a value has to be measured or when the user reports readings.
---

# Bench measurement

Claude writes the procedure and evaluates. The user measures. A reading exists only when the user reported it.

## Procedure format
```
M-<nn> <what>            Fact it decides: <F-id or open item>
Setup:      powered / unpowered, brightness, what is connected
Instrument: mode, range, probe settings
Points:     <+> to <->, with photo reference
Expected:   value range and why
Stop if:    <condition>
Record:     value, unit, instrument
```
Give at most five steps at a time, then wait for the readings. Check which instruments exist (O-03) before planning.

## Order
1. **Unpowered:** ground reference, continuity of supply and connectors, short check supply to ground, diode test on LED strings (polarity, common anode or cathode).
2. **Powered from the original adapter:** input voltage and polarity at the connector, logic rail, voltage across each LED string at 3, 50 and 100 %.
3. **Current:** voltage across the existing sense resistor first. Opening the circuit for a series ammeter only with the user's OK.
4. **Oscilloscope:** PWM frequency and duty per channel at several settings, ripple, behaviour when switching on and off.
5. **Temperature:** LED carrier and driver after 30 minutes at 100 %, both channels.

## Safety
- A mains-earthed oscilloscope connects its ground clip to earth: clip only to a point verified as ground, never across a sense resistor on the high side.
- One hand for the probe, no sliding across IC pins; prefer test points and connectors.
- LED strings only from a current-limited supply; start at 1 mA.
- Do not stare into the open LED strip.
- Smell, heat or an unexpected voltage: unplug first, think second.

## Evaluate
- Log in `raw/YYYY-MM-DD_<topic>_<nn>.md`: setup, instrument, readings as reported, calculation, conclusion. Separate reading and conclusion.
- Plausibility: string power (V × I) summed over both channels must fit the adapter rating and F-002. If not, look for the error before recording a fact.
- An unexpected value is repeated once with a second method.
- Add the fact as `MEASURED` with the log file as source. `evidence-reviewer` checks before a design uses it.
