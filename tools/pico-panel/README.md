# Pico W panel for the stock Key Light Air

Controls the unmodified lamp over the lamp's own Wi-Fi and its local HTTP API (`Docs/stock-http-api.md`). **Not wired to the lamp**, no internet, no cloud. This is a bench helper; the controller for our own electronics is still open.

| Control | Function |
| --- | --- |
| Left knob | brightness, 3–100 % |
| Middle knob | colour temperature, left warm (2900 K), right cold (7000 K) |
| Right knob | fade time 0–5 s for on/off and recall |
| Left button | on/off |
| Right button, short | recall the stored setting, switches the lamp on |
| Right button, 1 s | store brightness and colour temperature |

Connecting never changes the lamp: a knob takes over only when it is turned. Changes made elsewhere show up within about 3 s.

## Wiring

| Part | Pico pin | GPIO |
| --- | --- | --- |
| Supply + (3V3 OUT) | 36 | |
| Supply − (GND) | 38 | |
| Display SDA / SCL, address 0x3C | 6 / 7 | GP4 / GP5 |
| Button left / right, 10 kΩ pull-up, pressed = 0 | 19 / 20 | GP14 / GP15 |
| Knob left / middle / right, wiper | 34 / 32 / 31 | GP28 / GP27 / GP26 |

The knobs are listed as measured on the built panel (2026-12-30): the voltage falls when a knob is turned right. `main.py` turns the readings around (`PIN_POTS`, `read_pot`) and `POT_RANGES` holds the reading at each stop. Two knobs give a faulty signal, the cause is open (O-21 in the vault): the left one reaches 100 % after about 70 % of its travel, the middle one acts mostly in its last quarter. If the left wiper loses contact anywhere else, the lamp goes to 100 % as well. After a repair set the ranges back to `(0, 65535)`, remove `pull_down` and adapt the `Knobs` tests and the self-test. The building guide in `CAD/` and the stripboard plan show the opposite: left knob on GP26, right knob on GP28, voltage rising to the right. A panel wired exactly like that needs `PIN_POTS = (26, 27, 28)`, full ranges and `read_pot` without the inversion.

Pin 33 between the wipers is AGND: a wiper there can short the supply. Never use VBUS or VSYS for the + rail, both carry about 5 V.

## Files

- `control.py` logic without hardware
- `main.py` display, inputs, Wi-Fi, HTTP, watchdog
- `test_control.py`, `test_main.py` tests on the PC, the second one with simulated hardware and a simulated lamp
- `selftest.py` tests on the Pico, see below
- `wiring_test.py` shows raw knob positions (they fall when turned right) and button counts: `python -m mpremote run tools/pico-panel/wiring_test.py`

## Setup (Windows)

1. `python -m pip install mpremote==1.29.0`
2. Hold BOOTSEL while plugging in, copy `RPI_PICO_W-20260824-v1.29.0.uf2` from <https://micropython.org/download/RPI_PICO_W/> to the `RPI-RP2` drive.
   SHA-256 of the file used: `f918c0a082c6daf53e27998b7f990ba5f065db2e298b21a34024532a20786794`
3. `python -m mpremote fs cp tools/pico-panel/control.py tools/pico-panel/main.py : + reset`

## Tests

On the PC, nothing connected (about 20 s): `python -m unittest discover -s tools/pico-panel`

On the Pico, started from the PC, nothing is installed. Afterwards restart the panel with `python -m mpremote reset`.

```powershell
python -m mpremote mount tools/pico-panel exec "import selftest; selftest.auto()"
```

```powershell
python -m mpremote mount tools/pico-panel exec "import selftest; selftest.lamp()"
```

```powershell
python -m mpremote mount tools/pico-panel exec "import selftest; selftest.hands()"
```

- `auto`: logic with the Pico's own floats, display, inputs at rest, preset file, memory. Do not touch the knobs.
- `lamp`: joins the lamp, changes it for about 20 s and restores its state (not after Ctrl-C), then checks that dead connections do not block new ones
- `hands`: asks for every button and knob; run it after soldering

The watchdog restarts the Pico after 8 s if the program hangs, or if the network task is silent for 30 s. The lamp keeps its state. Ctrl-C from the PC switches the watchdog off until the next reset, so files can be copied.

## Stripboard

`stripboard/stripboard.py` holds the layout for the 32 × 42 hole board (printed strips 3–34, columns 1–42), checks it (left and right knob swapped against the table above, see Wiring) and draws `copper-cuts.png`, `parts.png` and `button-board.png`. Planned and checked by script. The housing is in `CAD/`.

- 26 cuts: column 22 on strips 15–34, column 17 on strips 20, 27, 29, 30, column 27 on strips 33, 34
- 5 links: D1 (30,28)–(11,28), D2 (11,15)–(29,15), D3 (32,16)–(30,16), D4 (29,18)–(27,16), D5 (20,16)–(16,16)
- For the housing: saw off strips 3–7 and everything left of column 11, drill four 2.9 mm holes at (33,12), (33,41), (9,12), (9,41)
- Display, buttons and pots sit in the lid and are connected with wires. The wire points of T1, T2, R2 and P1 moved for this, the cuts did not.
- Button board: 7 strips × 27 holes from the 19-strip board, 8 cuts, three 2.9 mm holes
- Solder the Pico directly to the board with its pin headers, no sockets (the housing is too low for them). Test it before, it is hard to remove. Trim the solder side to 2.5 mm.

## Limits

- Works only while the lamp opens its own access point (F-040). A lamp that has joined a home network is not found.
- That access point is open: anyone in range can control the lamp too.
- With more than one Key Light Air in range the panel does not connect ("Mehrere Lampen").
- The lamp slows down bursts of requests to about 0.2 s each, so fades run in steps of 0.25 s.
