# Board of the Key Light Air, read from the FCC photos

Source: FCC internal and external photos of 2AAFM-20LAB9901 [S6], evaluated 2026-12-23. The PDFs are in `private/` and are not republished.
**Limits:** test sample from before March 2020, board V1.0, 200 dpi. Our lamp may have another revision. Nothing here was measured. "Read" means visible in the photo; "inferred" is a conclusion.

## Housing

- Eight screws around the edge of the back cover (five visible in the enlarged half, eight in the overview); screw head type not readable.
- In the back cover: rocker switch (I/O), threaded DC jack, a small hole next to it (inferred: access to push button SW2), brass thread.
- Jack and switch are wired to the board with **soldered** leads: two red wires at SW1/J11 (switch), red and black at J12/J10 (input, marked + and −). The cover stays tied to the board by these wires.
- Board roughly 97 × 100 mm (scaled from the ruler, ± 3 mm), four mounting holes, one cut-out on each side.

## Parts

| Ref | Read | Package | Candidate / function | Confidence |
| --- | --- | --- | --- | --- |
| Board | `DEXATEK Technology SA-7707 V1.0` | 2 layers visible | main board, designed by Dexatek | read |
| U3 | `DEXATEK Technology DK-9169 V1.0`, `E156181`, `94V-0` | module, castellated edge, chip antenna | Wi-Fi module DK-9169 | read |
| on U3 | Realtek logo, `RTL871?AM` (one digit unclear) | QFN | RTL8711AM; named as the SoC of the DK9169 by its manual [S7] | high |
| on U3 | unreadable | SO-8 | serial flash (inferred) | medium |
| U2 | marking unreadable, 2 × 14 pins | TSSOP28 shape | PCA9635, see below | high, not proven |
| Q2, Q5 | unreadable | SOT-23 shape | one switching transistor per LED channel (inferred) | medium |
| Q1, Q4 | transistor footprint, apparently empty, with a small two-terminal part between two pads | | bypassed driver stage? | unclear |
| 4 × | `5W 3ΩJ` | ceramic power resistor | 3 Ω, 5 W, ± 5 %, two next to each LED connector | read |
| U1, L1 | unreadable | 6-pin SOT, inductor | step-down converter for the logic rail (inferred) | medium |
| SW2 | push button on the back side, wired to R37/C12, U3 and J6 | | reset or pairing button (inferred) | medium |
| J6, J7 | empty, 2 × 5 and 3 pins, wired to U3 | | debug and UART (inferred) | medium |
| ZD1, EC4 and one more capacitor | empty | | | read |

## LED connectors

One **3-pin** and one **2-pin** white plug connector, each next to two power resistors and one electrolytic capacitor. Pin functions unknown.

## Why U2 is probably a PCA9635

Package and pin count match, and the visible traces fit the pin table of the NXP datasheet [S8]:

| U2 pins | Datasheet | Photo |
| --- | --- | --- |
| 6 to 10 | LED0 to LED4 | exactly these five pins have traces; the outer two run towards the transistors, the inner three only to TP2, TP3, TP4 |
| 23 | OE | leads to R11 |
| 26, 27 | SCL, SDA | lead to R12, R13, R16, R18 and on to U3 |
| 28 | VDD | capacitors C8, C9 next to it |

On the full-size Key Light LED0 and LED4 drive the two channels (F-022), which fits. Proof still needed: marking or continuity on our board.

## LED power stage (inferred)

Supply → LED string → 3 Ω power resistors → transistor (PWM) → ground, or the same parts in another order. There is no inductor or driver IC in the LED path, so the current is **limited by resistors, not regulated**.

Consequences if this is confirmed:
- LED current follows the supply voltage. An adapter with a higher voltage would overload the LEDs. The 13 V are part of the design.
- The current can be measured easily: voltage across one resistor, divided by 3 Ω.
- The resistors turn surplus power into heat and can be hot enough to burn skin.
- Whether the two resistors of a channel are in series (6 Ω) or parallel (1.5 Ω) is not visible.
