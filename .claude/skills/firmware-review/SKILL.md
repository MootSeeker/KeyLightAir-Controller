---
name: firmware-review
description: Check DeskLamp firmware, scripts and hooks for correctness, LED safety, robustness and security. Use before a code PR; the firmware-reviewer agent follows this skill.
---

# Firmware review

Read-only. Start with `git diff main...HEAD --stat`, then read every changed implementation file completely.

## Checklist
- **LED safety:** any path (boot, reset, brownout, crash, bad input, race) that gives more than the allowed current or an unintended full level? Does every path use the common limit?
- **Values:** duty calculation, rounding at low levels, overflow, division by zero, mired and kelvin mixed up, inverted PWM.
- **Concurrency:** shared state between interrupt, tasks and network; blocking calls; watchdog fed at the right place.
- **Errors:** return values checked, I2C error leaves a safe state, invalid stored data handled.
- **Security:** input length checked, no credentials in repo or log, no outgoing connection that was not asked for, updates authenticated.
- **Consistency:** pins against schematic, constants against `facts.md`.
- **Tests:** would they fail if the behaviour broke?

## Report
```
Verdict: APPROVE | CHANGES REQUESTED
Blockers / Majors / Minors: <file:line> - <problem> - <failure scenario> - <fix>
Verified: <read, ran>    Not verified: <what, why>
```
No style remarks without a technical consequence.
