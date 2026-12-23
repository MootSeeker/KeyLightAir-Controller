---
name: led-driver-design
description: Design the LED power stage and dimming for warm and cool strings - topology, current setting, PWM or analog dimming, flicker, thermal budget, fail-safe behaviour. Use in phase 4 and 5 when choosing or calculating the LED driver.
---

# LED driver design

## Inputs (stop if missing)
`MEASURED` string voltage at full and minimum current, string current per channel, common anode or cathode, supply voltage, temperature. Missing value → name the measurement, do not assume it.

## Decide the topology
| Situation | Candidate |
| --- | --- |
| String voltage clearly below supply | buck constant-current driver per channel |
| String voltage above supply | boost constant-current driver |
| String voltage close to supply (within dropout over tolerance and temperature) | buck-boost/SEPIC, or linear if the loss is acceptable |
| Original power stage works and is understood | keep it, replace only the control (variant A) |

Calculate worst cases: supply minimum and maximum, string voltage cold and hot, current tolerance, driver loss in watts, junction temperature. Show the numbers.

## Dimming
- Two channels, warm and cool. Limit the **sum** of both so that adapter and thermal limits hold in every setting.
- Used on camera: PWM well above audible range or analog dimming. State the frequency, the resulting resolution (`clock / frequency`) and the smallest usable step.
- Perceived brightness is not linear: apply a gamma curve in firmware, with enough PWM bits for smooth low levels.
- Check the minimum on-time of the driver against the smallest duty.

## Fail-safe
- Pull resistor on every dim or enable input so that LEDs are off while the controller is in reset or missing.
- Open and shorted string, over-temperature, supply too low: what happens, and who detects it?
- Leakage can make LEDs glow when off (F-028): plan a bleeder option.
- Current must be limited by hardware. A firmware error must not be able to exceed the string current.

## Output
Design note: inputs with evidence level, topology and reason, calculation, dimming numbers, failure table, parts for `component-selection`, open questions.
