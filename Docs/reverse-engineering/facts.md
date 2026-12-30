# Fact register: Elgato Key Light Air

Every technical claim about the lamp, with its evidence level (see the table). IDs are permanent: a wrong fact is marked `REFUTED` with a reference to the new one, not deleted.

| Level | Meaning |
| --- | --- |
| `MEASURED` | measured or read off our lamp; raw evidence is linked |
| `DOCUMENTED` | stated by a named source about the Key Light Air; not checked on our lamp |
| `RELATED` | known for a different model; a hypothesis for ours |
| `ASSUMPTION` | our inference or guess |

**Applies to the original Key Light Air (20LAB9901).** Our lamp is this model (F-009). The MK.2 is powered over USB-C and is a different design.

## Product

| ID | Fact | Level | Source |
| --- | --- | --- | --- |
| F-001 | Adapter output 13 V DC, 2 A; input 100–240 V, 0.8 A | DOCUMENTED | [S1], seen only as a search excerpt |
| F-002 | Power consumption up to 25 W | DOCUMENTED | [S2] |
| F-003 | 80 OSRAM LEDs: 40 warm, 40 cold; edge-lit | DOCUMENTED | [S2] |
| F-004 | 1400 lm, 2900–7000 K, CRI > 92 | DOCUMENTED | [S2]; marketing text there also says 2500 lm |
| F-005 | Panel 205 × 205 × 35 mm, 550 g | DOCUMENTED | [S2] |
| F-006 | Wi-Fi 802.11 b/g/n, 2412–2462 MHz | DOCUMENTED | [S2], [S3] |
| F-007 | FCC ID 2AAFM-20LAB9901. Internal photos are public; block diagram, schematics (main, module) and operational description are confidential | DOCUMENTED | [S3] |
| F-008 | Our lamp has its own adapter, not USB-C, so it is the original and not the MK.2 | MEASURED | Stated by the user, 2026-12-23 |
| F-009 | Model number of our lamp: 20LAB9901, the same as in the FCC filing (F-007) | MEASURED | M-02, label read by the user, 2026-12-23 |
| F-010 | Adapter without load: 12.3–13.7 V DC, centre contact positive | MEASURED | M-03, user reported "as expected" for this range, 2026-12-23; exact reading not given |

## Firmware and local API of our lamp

Queries over the lamp's own access point, 2026-12-29; F-045 also wrote the brightness. Raw responses: `private/2026-12-29-http-api/` (contains the serial number).

| ID | Fact | Level | Source |
| --- | --- | --- | --- |
| F-040 | The lamp opens an unencrypted access point `Elgato Key Light Air <suffix>`, 2.4 GHz, 802.11n, seen on channel 1; it hands out addresses in 192.168.62.0/24 and is itself 192.168.62.1 | MEASURED | Wi-Fi scan and DHCP lease, 2026-12-29 |
| F-041 | Firmware 1.0.3, build 199, `hardwareBoardType` 200 | MEASURED | `GET /elgato/accessory-info`, 2026-12-29 |
| F-042 | The HTTP API on port 9123 answers in access point mode without authentication | MEASURED | three GET requests, HTTP 200, 2026-12-29 |
| F-043 | Reported state: on, brightness 20, temperature 213; the power-on settings hold the same values | MEASURED | `GET /elgato/lights`, `/elgato/lights/settings`, 2026-12-29; reported by the firmware, light output not measured |
| F-044 | Reported transition times: switch on 100 ms, switch off 300 ms, colour change 100 ms | MEASURED | `GET /elgato/lights/settings`, 2026-12-29; reported by the firmware, not timed |
| F-045 | `PUT /elgato/lights` sets the brightness: 10 to 100 % in steps of 10, then 50 %, each HTTP 200 and read back unchanged. Temperature (not sent) and the power-on settings stayed the same | MEASURED | `private/2026-12-29-http-api/brightness-sweep.csv`; reported by the firmware, light output not measured |
| F-046 | `PUT /elgato/lights` sets the temperature: 143, 200, 280, 344 and 213, each HTTP 200 and read back unchanged | MEASURED | `private/2026-12-29-http-api/temperature-onoff.log`; reported by the firmware, colour not measured |
| F-047 | `PUT /elgato/lights` sets `on` to 0 and 1. While off, brightness and temperature can be changed and `on` stays 0. The answer to a PUT contains the new state | MEASURED | same log; reported by the firmware |
| F-048 | A PUT takes about 40–55 ms; in a burst the lamp slows down to about 210 ms per request after four requests | MEASURED | same log, one burst of 20, timed on a Pico W |

## Electronics of the Air, from the FCC photos

Details, limits and reasoning: `board.md`. Test sample with board V1.0, not our lamp.

| ID | Fact | Level | Source |
| --- | --- | --- | --- |
| F-030 | Main board Dexatek SA-7707 V1.0 with Wi-Fi module Dexatek DK-9169 V1.0 | DOCUMENTED | [S6] |
| F-031 | The module contains a Realtek RTL8711AM | DOCUMENTED | [S6] marking with one unclear digit; [S7], seen only as a search excerpt |
| F-032 | U2 is a PCA9635 | ASSUMPTION | package, pin count and traces fit [S6], [S8]; marking unreadable |
| F-033 | Four power resistors 3 Ω, 5 W, 5 %, two per LED connector | DOCUMENTED | [S6] |
| F-034 | LED current is limited by these resistors and switched by one transistor per channel; no current regulation | ASSUMPTION | no inductor or driver IC in the LED path [S6] |
| F-035 | LED connectors: one 3-pin, one 2-pin | DOCUMENTED | [S6] |
| F-036 | DC jack and power switch are soldered to the board with wires | DOCUMENTED | [S6] |
| F-037 | Eight screws hold the back cover | DOCUMENTED | [S6] |
| F-038 | The PCA9635 has a fixed PWM frequency of 97 kHz per output, 256 steps, supply 2.3–5.5 V | DOCUMENTED | [S8]; applies to our lamp only if F-032 is true |

## Electronics: hypotheses from the full-size Key Light

All of this was found by a third party on the **full-size Key Light**, not the Air. It tells us where to look, nothing more. For the Air: F-020 is confirmed by F-030/F-031, F-021 to F-023 fit the photos (F-032), F-026 is wrong (see F-035).

| ID | Fact | Level | Source |
| --- | --- | --- | --- |
| F-020 | A Realtek Wi-Fi module controls the lamp (part number not given) | RELATED | [S4], [S5] |
| F-021 | A PCA9635 I2C LED controller generates the PWM; address 0x15 (7 bit), 100 kHz | RELATED | [S5] |
| F-022 | PCA9635 LED0 drives the warm channel, LED4 the cool channel; colours not observed on the panel | RELATED | [S5] |
| F-023 | OE (active low) is controlled by the module; about 10 kΩ pull-ups on SDA, SCL, OE | RELATED | [S5] |
| F-024 | MODE2 = 0x14 (inverted, push-pull) | RELATED | [S5] |
| F-025 | Logic rail about 3.35 V, supply 13 V / 4 A | RELATED | [S5] |
| F-026 | Four two-pin LED connectors: two warm, two cool | RELATED | [S5] |
| F-027 | A separate LED power and current-limiting stage exists; its topology is not described | RELATED | [S5] |
| F-028 | LEDs glow faintly when off after the controller swap; cause unknown | RELATED | [S5] |

## Unknown, decides the design

LED string forward voltage and current, series/parallel arrangement of LEDs and resistors, common anode or cathode, pinout of the LED connectors, proof of F-032 and F-034, thermal limits, board revision of our lamp.

## Sources (accessed 2026-12-23)

- [S1] <https://help.elgato.com/hc/en-us/articles/360038093012-Key-Light-Air-Technical-Specifications> (blocks automated access; open it in a browser to confirm)
- [S2] <https://www.guru3d.com/review/elgato-key-light-air-review/page-2/>
- [S3] <https://fccid.io/2AAFM-20LAB9901>; internal photos: <https://fccid.io/2AAFM-20LAB9901/Internal-Photos/Internal-Photos-4650408>
- [S4] <https://hackaday.com/2026/10/01/elgato-key-lights-get-matter-upgrade/>, <https://thiesen.dev/posts/elgato-key-light-matter/>
- [S5] <https://github.com/micthiesen/key-right/blob/main/docs/hardware.md> (no project licence found: use facts only, copy no code)
- [S6] FCC exhibits "Internal Photos" and "External Photos" from [S3], PDFs in `private/`
- [S7] <https://manualshive.com/en/manual/dexatek/dk9169/2490073?page=3> (search excerpt; the page blocks automated access)
- [S8] <https://www.nxp.com/docs/en/data-sheet/PCA9635.pdf>, Rev. 7.1, table 3
