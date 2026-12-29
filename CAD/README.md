# Console for the lamp foot

Housing for the Pico W panel (`tools/pico-panel/`). It stands on the foot of the unmodified lamp; a slot, open to the back, takes the pole, so the finished console slides on from the front. **Case and bottom plate printed, caps and display retainer not yet; the fit is not confirmed.**

The master is the parametric Fusion design "DeskLamp Schaltpult" in the Fusion project "DeskLamp". All sizes are user parameters (Modify > Change Parameters).

![outside](views/outside.png)
![inside](views/inside.png)
![side](views/side.png)

## Files

- `Bauanleitung.pdf` printable building guide (German, 15 sheets A4 landscape): parts list, drawings, board work, 1:1 templates, wiring, tests, assembly. Print at 100 %
- `src/console_fusion.py` builds the whole design from scratch in a new Fusion document
- `src/console_check.py` lists bodies, collisions and loose sketches, and tries six parameter changes
- `src/console_export.py` writes `export/` (path at the top of the file)
- `src/two_colour.py` joins case and lettering to `export/gehaeuse-mit-schrift.3mf`, caps and symbols to `export/tasten-mit-symbol.3mf`, and puts caps and display retainer on one plate, `export/kleinteile.3mf` (after the export; numpy)
- `export/` each printed part, the lettering and the symbols as STL and STEP, plus `schaltpult.step` with everything including the electronics
- `src/console_dump.py` (in Fusion) writes the geometry to `build/cad.json`; then `python CAD/src/guide.py` (numpy, matplotlib; helper `src/drawing.py`) draws the guide. Run both again after a change of the design or the stripboard
- `src/render.py` renders the pictures of the main README from `build/cad.json` (Blender 5.3)

## Dimensions

The console is as low as the parts allow while the top stays tilted: 18 mm in front, 28 mm at the back. The pots set the height: at most 11 mm for the body with its terminals (measured by the user). About 1.7 mm of air is left under them, in pockets of the bottom plate; keep the solder joints there flat.

Measured or stated by the user (2026-12-29): foot 200 x 200 mm, pole 22.75 mm, pole centre about 46 mm from the rear edge, corner radius about 60-70 mm, pot shaft 5.96 mm and 10 mm long, thread 6.75 mm and 5.75 mm long, locating pin 9 mm from the pot centre and 2 mm wide, button 5.44 mm high, display board 27.17 x 28.5 mm, glass 26.65 x 15.19 x 1.2 mm, display 3.75 mm thick in total, outer knobs 27 mm wide and 15 mm high, middle knob 22.8 mm wide and 12.5 mm high.

Still open:

| Parameter | Value | Basis |
| --- | --- | --- |
| `knob_top` | 3 mm | guess: how much of a knob is above its bore. It sets the gap below the knobs (0.8 mm outside, 3.3 mm in the middle); no printed part depends on it |
| `pot_d` | 19 mm | photo; the pockets in the bottom plate take up to about 22 mm |
| `shaft_l` | 10 mm | read as the length above the thread |
| `glass_off`, `win_off` | 3.9 / 3.6 mm | glass and picture sit off centre, read from a photo |
| `solder_t` | 1.3 mm | room in the lid for the solder joints of the display header, in addition to the 1.2 mm glass |
| `lug_t` | 3 mm | slot for the pin, its thickness is unknown |

Each pot has four slots for the locating pin, but mount them with the terminals to the back: only there are the pockets in the bottom plate long enough. The knobs hide them from above; seen at an angle, two slots show a little under the small middle knob. If the foot differs a little, the slot for the pole forgives it: the console then only stands slightly forward or back.

Also check that the USB plug housing is smaller than 13 x 9 mm.

## Print and assembly

- Lettering and symbols in a second colour: they are flush with the top and `label_t` = 0.6 mm thick, three layers of 0.2 mm. Open `export/gehaeuse-mit-schrift.3mf` (lies top face down already, one object with two parts) and give the second part white or black filament; needs an AMS. Alternatively load `gehaeuse.stl` and `beschriftung.stl` together as one object. With `gehaeuse.stl` alone the letters stay 0.6 mm deep pockets. The symbols on the caps work the same way: `export/tasten-mit-symbol.3mf`, collar down, second colour in layers 28 to 30.
- 0.2 mm layers, PLA for the first fit, then PETG. The case needs 200 x 200 mm.
- Case: top face down (tilted by the slope, `atan(10/200)`); the floor of the knob trough then hangs 3 mm above the bed and needs support, as does the USB opening. The edges around the top, the window and the buttons are chamfers, 49 to 53 degrees to the bed: sliced in Bambu Studio with a support threshold of 30, 40 and 45 degrees they get no support (the earlier 2 mm rounding got a ring of support from 40 degrees up). Bottom plate: flat side down. Caps: flange down.
- 16 screws M2.5x6 pan head straight into the plastic: 7 bottom, 4 main board, 3 button board, 2 display. Four adhesive feet of about 10 mm.
- Order: caps, button board, display with its retainer, pots, wires, main board on the bottom plate, bottom plate.
- Solder the Pico W directly to the board with its pin headers, no sockets. Trim everything on the solder side to 2.5 mm; the standoffs are 3 mm high.
- Boards: `tools/pico-panel/stripboard/`.

## Checked

In the model: no collision, one body per printed part, all sketches defined except the lettering, no failed feature in six parameter changes (heights, pole, corner radius, positions, part sizes). The button board touches the wall of the pole slot when `btn_s` grows by about 7 mm (collision found at 130 mm). STL: closed meshes, volume as in the model. Not checked: strength, wire routing, feel of the caps.
