"""Wiring test for the Pico W control panel: OLED, two buttons, three potentiometers.

Bench helper only. It drives nothing but the display and is not connected to the lamp.
Runs on MicroPython 1.29.0. Start it from the PC:
    mpremote run wiring_test.py
"""
import time

import framebuf
from machine import ADC, I2C, Pin

# Pin assignment, see README.md
PIN_SDA, PIN_SCL = 4, 5
PIN_BUTTONS = (14, 15)  # external pull-ups, pressed = 0
PIN_POTS = (28, 27, 26)  # left, middle, right knob

OLED_ADDR = 0x3C
WIDTH, HEIGHT = 128, 64
# 0 for SSD1306, 2 for SH1106
COLUMN_OFFSET = 0

SAMPLES = 32
DEBOUNCE_MS = 30


class Oled:
    """Page addressing only, which SSD1306 and SH1106 have in common."""

    INIT = bytes((
        0xAE, 0xD5, 0x80, 0xA8, HEIGHT - 1, 0xD3, 0x00, 0x40, 0x8D, 0x14,
        0x20, 0x02, 0xA1, 0xC8, 0xDA, 0x12, 0x81, 0x7F, 0xD9, 0xF1,
        0xDB, 0x40, 0xA4, 0xA6,
    ))

    def __init__(self, i2c):
        self.i2c = i2c
        self.buf = bytearray(WIDTH * HEIGHT // 8)
        self.fb = framebuf.FrameBuffer(self.buf, WIDTH, HEIGHT, framebuf.MONO_VLSB)
        self.ready = False

    def _commands(self, data):
        self.i2c.writeto(OLED_ADDR, b"\x00" + data)

    def show(self):
        """Send the frame. A missing display is retried and never stops the program."""
        try:
            if not self.ready:
                self._commands(self.INIT)
            for page in range(HEIGHT // 8):
                self._commands(bytes((0xB0 | page, COLUMN_OFFSET & 0x0F, 0x10 | COLUMN_OFFSET >> 4)))
                start = page * WIDTH
                self.i2c.writeto(OLED_ADDR, b"\x40" + self.buf[start:start + WIDTH])
            if not self.ready:
                self._commands(b"\xAF")  # on only after the RAM holds a valid frame
                self.ready = True
        except OSError:
            self.ready = False


i2c = I2C(0, sda=Pin(PIN_SDA), scl=Pin(PIN_SCL), freq=400_000)
oled = Oled(i2c)
buttons = [Pin(n, Pin.IN) for n in PIN_BUTTONS]
pots = [ADC(n) for n in PIN_POTS]

lo = [65535] * len(pots)
hi = [0] * len(pots)
presses = [0] * len(buttons)
stable = [b.value() for b in buttons]
changed = [None] * len(buttons)  # time of a not yet confirmed change


def read_buttons(now):
    for i, button in enumerate(buttons):
        if button.value() == stable[i]:
            changed[i] = None
        elif changed[i] is None:
            changed[i] = now
        elif time.ticks_diff(now, changed[i]) >= DEBOUNCE_MS:
            stable[i] ^= 1
            changed[i] = None
            if stable[i] == 0:
                presses[i] += 1


def draw(values):
    fb = oled.fb
    fb.fill(0)
    fb.rect(0, 0, WIDTH, HEIGHT, 1)  # frame shows a wrong size or column offset
    for i, value in enumerate(values):
        y = 6 + i * 13
        fb.text("P%d %3d%%" % (i + 1, (value * 100 + 32767) // 65535), 5, y)
        fb.rect(66, y, 56, 8, 1)
        fb.fill_rect(66, y, value * 56 // 65535, 8, 1)
    for i, state in enumerate(stable):
        x = 5 + i * 62
        fb.text("T%d:%d%s" % (i + 1, presses[i], "" if state else "*"), x, 49)
    oled.show()


while True:
    values = []
    for i, pot in enumerate(pots):
        value = sum(pot.read_u16() for _ in range(SAMPLES)) // SAMPLES
        values.append(value)
        lo[i] = min(lo[i], value)
        hi[i] = max(hi[i], value)
    read_buttons(time.ticks_ms())
    draw(values)
