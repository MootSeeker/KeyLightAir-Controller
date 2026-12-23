# Fact register: Elgato Key Light Air

Every technical claim about the lamp, with its evidence level (definitions in `CLAUDE.md`). IDs are permanent: a wrong fact is marked `REFUTED` with a reference to the new one, not deleted.

**Applies to the original Key Light Air (20LAB9901).** Whether our lamp is this model is open (O-01 in `Vault/Offene Punkte.md`). The MK.2 is powered over USB-C and is a different design.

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

## Electronics: hypotheses from the full-size Key Light

All of this was found by a third party on the **full-size Key Light**, not the Air. It tells us where to look, nothing more.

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

LED string forward voltage and current, series/parallel arrangement, common anode or cathode, current regulation (linear or switching), PWM frequency, controller and driver chips of the Air, connector types, thermal limits.

## Sources (accessed 2026-12-23)

- [S1] <https://help.elgato.com/hc/en-us/articles/360038093012-Key-Light-Air-Technical-Specifications> (blocks automated access; open it in a browser to confirm)
- [S2] <https://www.guru3d.com/review/elgato-key-light-air-review/page-2/>
- [S3] <https://fccid.io/2AAFM-20LAB9901>; internal photos: <https://fccid.io/2AAFM-20LAB9901/Internal-Photos/Internal-Photos-4650408>
- [S4] <https://hackaday.com/2026/10/01/elgato-key-lights-get-matter-upgrade/>, <https://thiesen.dev/posts/elgato-key-light-matter/>
- [S5] <https://github.com/micthiesen/key-right/blob/main/docs/hardware.md> (no project licence found: use facts only, copy no code)
