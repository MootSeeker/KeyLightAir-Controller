<div align="center">

# Key Light Air Controller

**Real knobs for the Elgato Key Light Air. A Raspberry Pi Pico W controls the unmodified lamp over its local Wi-Fi: no app, no cloud, no internet.**

[![Hardware: CERN-OHL-S-2.0](https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-blue)](LICENSE)
[![Software: GPL-3.0](https://img.shields.io/badge/software-GPL--3.0-blue)](LICENSES/GPL-3.0-or-later.txt)
[![Docs: CC BY-SA 4.0](https://img.shields.io/badge/docs-CC%20BY--SA%204.0-blue)](LICENSES/CC-BY-SA-4.0.txt)
[![MicroPython 1.29](https://img.shields.io/badge/MicroPython-1.29-2b2728)](https://micropython.org/)
[![Status: working prototype](https://img.shields.io/badge/status-working%20prototype-brightgreen)](#status)

<img src="Docs/images/console.jpg" alt="Console with three knobs, two buttons and a display on the foot of the lamp (render of the CAD model)" width="860">

</div>

## Features

- **Three knobs** for brightness, colour temperature and fade time, **two buttons** for on/off and a stored setting
- **Nothing changes by surprise:** connecting never alters the lamp, a knob takes over only when it is turned
- **Follows the lamp:** changes made elsewhere show up on the display within about 3 s
- **Recovers by itself** from a lost connection or a hanging program
- **The lamp stays original:** not opened, not rewired. The console slides around the pole on the 200 × 200 mm foot

## A closer look

| Top | Inside |
| :---: | :---: |
| <img src="Docs/images/top.jpg" alt="Console seen from above" width="400"> | <img src="Docs/images/open.jpg" alt="Lid lifted: main board with Pico W and three potentiometers" width="400"> |

<img src="Docs/images/display.png" alt="Display: light on, brightness 60 %, colour 4690 K, fade 1.5 s" width="320" align="right">

| Control | Function |
| --- | --- |
| Helligkeit | brightness, 3–100 % |
| Farbe | colour temperature, 2900–7000 K |
| Fade | fade time, 0–5 s |
| Ein/Aus | on/off |
| Speicher | short: recall the setting, 1 s: store it |

The labels and the display are in German.

<sub>The pictures of the console are renders of the CAD model. The display picture is drawn by the firmware's own code.</sub>

<br clear="right">

## How it works

```mermaid
flowchart LR
    K["3 knobs, 2 buttons"] --> P["Pico W<br>MicroPython"]
    P --> D["OLED display"]
    P <-- "Wi-Fi of the lamp<br>local HTTP API" --> L["Key Light Air<br>unmodified"]
```

Without a configured network the lamp opens its own access point. The Pico joins it and uses the [local HTTP API](Docs/stock-http-api.md).

> [!IMPORTANT]
> The panel finds only a lamp that is **not** joined to a home network. The lamp's own access point is open: anyone in range can control the lamp, with or without this panel.

## Build it

You need a Pico W, a 0.96" SSD1306 display (I²C), three potentiometers, two push buttons, two 10 kΩ resistors, stripboard and a 3D printer with room for 200 × 200 mm.

1. **Print** the parts in [`CAD/export/`](CAD/export): `gehaeuse-mit-schrift.3mf` (case), `bodenplatte.stl` (bottom plate) and `kleinteile.3mf` (button caps, display retainer). Settings: [CAD/README.md](CAD/README.md)
2. **Solder** the boards: [wiring](tools/pico-panel/README.md#wiring) and [stripboard layout](tools/pico-panel/README.md#stripboard)
3. **Install** MicroPython, then copy the firmware from the project folder:

   ```sh
   python -m pip install mpremote==1.29.0
   python -m mpremote fs cp tools/pico-panel/control.py tools/pico-panel/main.py : + reset
   ```

The [building guide](CAD/Bauanleitung.pdf) (PDF, German, 15 sheets) covers every step with drawings and 1:1 templates.

## Tests

```sh
python -m unittest discover -s tools/pico-panel
```

60 tests run on the PC against a simulated lamp. A [self-test](tools/pico-panel/README.md#tests) runs on the Pico and with the real lamp.

## Status

**The prototype is built and works.** The project is finished; no further development is planned (2026-12-30).

| Part | State |
| --- | --- |
| Console | printed, soldered and assembled |
| Firmware | runs on the console, calibrated to its knobs |
| Own electronics inside the lamp | not pursued: the lamp was never opened, the research stops there |

> [!NOTE]
> Two knobs of our prototype give a faulty signal. The firmware works around the left one; the middle one (colour) adjusts mostly in the last quarter of its travel. The firmware is set to the wiring of this prototype, which differs from the building guide. If you build your own, read [Wiring](tools/pico-panel/README.md#wiring) first.

## The research behind it

The project started as **DeskLamp**: understand the lamp, then build own electronics for it. Every claim about the lamp carries an evidence level, from measured to assumed.

- [Facts about the lamp](Docs/reverse-engineering/facts.md) and its [main board](Docs/reverse-engineering/board.md)
- [Local HTTP API](Docs/stock-http-api.md)
- [Measurement plan](Docs/reverse-engineering/measurement-plan.md)
- [Project notes](Vault/00%20Index.md) (German)

## Repository

| Path | Content |
| --- | --- |
| [`tools/pico-panel/`](tools/pico-panel) | firmware, tests, stripboard layout |
| [`CAD/`](CAD) | case, print files, building guide |
| [`Docs/`](Docs) | what is known about the lamp |
| [`Vault/`](Vault) | decisions and open items |
| [`.claude/`](.claude), [`CLAUDE.md`](CLAUDE.md) | rules and skills for [Claude Code](https://claude.com/claude-code), which wrote most of this project under human direction |

## Licence

Hardware [CERN-OHL-S-2.0](LICENSE), software [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt), documentation [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt). Which file belongs to which: [LICENSES/README.md](LICENSES/README.md).

"Elgato" and "Key Light" are trademarks of their owner. This project is not affiliated with or endorsed by Elgato or Corsair.
