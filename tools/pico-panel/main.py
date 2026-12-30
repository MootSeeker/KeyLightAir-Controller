"""Pico W panel that controls the unmodified Key Light Air over the lamp's own Wi-Fi.

Not wired to the lamp. Pins and operation: README.md. Runs on MicroPython 1.29.0.
"""
import asyncio
import gc
import json
import os
import sys
import time

import framebuf
import machine
import network
from machine import ADC, I2C, Pin

import control

PIN_SDA, PIN_SCL = 4, 5
PIN_BUTTONS = (14, 15)  # external pull-ups, pressed = 0
PIN_POTS = (28, 27, 26)  # left, middle, right knob; measured on the built panel
# read_pot() at the left and right stop, measured 2026-12-30. Two knobs give a faulty signal (O-21 in the vault):
# the left wiper opens after about 70 % of the travel, so its range ends before that point;
# the middle one stops short of both ends, on the left not always at the same reading.
POT_RANGES = ((0, 46900), (2500, 59000), (0, 65535))

SSID_PREFIX = b"Elgato Key Light Air"
LAMP_HOST, LAMP_PORT = "192.168.62.1", 9123
HTTP_TIMEOUT_S = 2
MAX_BODY = 1024
WRITE_INTERVAL_MS = 250  # faster bursts are slowed down by the lamp
POLL_INTERVAL_MS = 3000
MAX_FAILURES = 2  # a pending change is dropped after about 5 s

PRESET_FILE = "preset.txt"

OLED_ADDR = 0x3C
WIDTH, HEIGHT = 128, 64
NOTE_MS = 1500
REFRESH_MS = 5000  # a display that lost power briefly comes back by itself

WATCHDOG_MS = 8000  # the RP2040 allows 8388 at most
LAMP_TASK_MAX_MS = 30000  # longest silence of the network task; joining and a timeout take less


class Watchdog:
    """Resets the Pico when the program hangs. The lamp keeps its state meanwhile."""

    # RP2040 datasheet: WATCHDOG_CTRL, alias that clears bits; bit 30 is ENABLE
    CTRL_CLEAR, ENABLE = 0x40058000 + 0x3000, 1 << 30

    def __init__(self):
        self.wdt = machine.WDT(timeout=WATCHDOG_MS)

    def feed(self):
        self.wdt.feed()

    def stop(self):
        """Only for Ctrl-C: otherwise it would cut off the PC while files are copied."""
        machine.mem32[self.CTRL_CLEAR] = self.ENABLE


class Oled:
    """SSD1306 in page addressing mode."""

    INIT = bytes((
        0xD5, 0x80, 0xA8, HEIGHT - 1, 0xD3, 0x00, 0x40, 0x8D, 0x14,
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
        """Send the frame, after init if ready is False. Return False if the display did not answer."""
        try:
            if not self.ready:
                self._commands(self.INIT)
            for page in range(HEIGHT // 8):
                self._commands(bytes((0xB0 | page, 0x00, 0x10)))
                start = page * WIDTH
                self.i2c.writeto(OLED_ADDR, b"\x40" + self.buf[start:start + WIDTH])
            if not self.ready:
                self._commands(b"\xAF")
                self.ready = True
        except OSError:
            self.ready = False
        return self.ready


def read_pot(adc):
    """Mean of 32 readings. The outer pins are wired so that the voltage falls when turned right."""
    return control.RAW_MAX - sum(adc.read_u16() for _ in range(32)) // 32


def pull_down(pin):
    """An open wiper then reads as the right stop instead of picking up mains hum. Call it after ADC()."""
    # RP2040 datasheet: PADS_BANK0, alias that sets bits; bit 2 is PDE. ADC() clears it.
    # A wiper that loses contact anywhere else reads as the right stop too.
    machine.mem32[0x4001C000 + 0x2000 + 4 + 4 * pin] = 1 << 2


class Panel:
    def __init__(self):
        self.ctl = control.Controller()
        self.oled = Oled(I2C(0, sda=Pin(PIN_SDA), scl=Pin(PIN_SCL), freq=400_000))
        self.levels = [Pin(n, Pin.IN) for n in PIN_BUTTONS]
        self.buttons = [control.Button() for _ in PIN_BUTTONS]
        self.adcs = [ADC(n) for n in PIN_POTS]
        pull_down(PIN_POTS[0])
        self.pots = [control.Pot(*r) for r in POT_RANGES]
        self.status = "Start"
        self.note = None
        self.note_at = 0
        self.shown = None
        self.refreshed_at = time.ticks_ms()
        self.lamp_alive_at = time.ticks_ms()

    def load_preset(self):
        try:
            with open(PRESET_FILE) as f:
                self.ctl.preset = control.unpack_preset(f.read(64))
        except (OSError, ValueError):
            pass

    def save_preset(self):
        previous = self.ctl.preset
        if not self.ctl.store():
            return "Keine Lampe"
        text = control.pack_preset(*self.ctl.preset)
        try:
            # write to a second file first: a power loss must not destroy the old preset
            with open(PRESET_FILE + ".new", "w") as f:
                f.write(text)
            os.rename(PRESET_FILE + ".new", PRESET_FILE)
        except OSError:
            self.ctl.preset = previous
            return "Speicherfehler"
        return "Gespeichert"

    def say(self, text):
        self.note, self.note_at = text, time.ticks_ms()

    def read_inputs(self, now):
        moved = []
        for adc, pot in zip(self.adcs, self.pots):
            moved.append(pot.update(read_pot(adc), now))
        ctl = self.ctl
        if moved[0]:
            ctl.set_brightness(control.brightness_from(self.pots[0].position))
        if moved[1]:
            ctl.set_mired(control.mired_from(self.pots[1].position))
        ctl.fade_ms = control.fade_from(self.pots[2].position)

        left, right = [b.update(p.value(), now) for b, p in zip(self.buttons, self.levels)]
        if left == "press":
            ctl.toggle(now)
        if right == "short":
            if ctl.recall(now):
                self.say("Abgerufen")
            else:
                self.say("Kein Speicher" if ctl.online else "Keine Lampe")
        elif right == "long":
            self.say(self.save_preset())

    def draw(self, now):
        ctl = self.ctl
        if self.note and time.ticks_diff(now, self.note_at) > NOTE_MS:
            self.note = None
        if ctl.online:
            head = self.note or ("Licht ein" if ctl.on else "Licht aus")
            view = (head, ctl.brightness, control.kelvin(ctl.mired), ctl.fade_ms)
        else:
            view = (self.note or self.status, None, None, ctl.fade_ms)
        if time.ticks_diff(now, self.refreshed_at) > REFRESH_MS:
            self.refreshed_at = now
            self.oled.ready = False
        if view == self.shown and self.oled.ready:
            return
        fb = self.oled.fb
        fb.fill(0)
        fb.text(view[0][:16], 0, 4)
        if ctl.online:
            fb.text("Hell    %3d %%" % view[1], 0, 20)
            fb.rect(0, 30, WIDTH, 6, 1)
            fb.fill_rect(0, 30, view[1] * WIDTH // 100, 6, 1)
            fb.text("Farbe  %4d K" % view[2], 0, 41)
        fb.text("Fade    %d.%d s" % (view[3] // 1000, view[3] % 1000 // 100), 0, 55)
        self.shown = view if self.oled.show() else None

    def alive(self):
        """Called by the network task."""
        self.lamp_alive_at = time.ticks_ms()

    async def ui(self, dog):
        while True:
            now = time.ticks_ms()
            self.read_inputs(now)
            self.draw(now)
            if time.ticks_diff(now, self.lamp_alive_at) < LAMP_TASK_MAX_MS:
                dog.feed()  # both tasks are running
            await asyncio.sleep_ms(10)


async def http(method, body=b""):
    """One request to /elgato/lights. Return the parsed state; raise OSError or ValueError."""
    writer = None
    try:
        reader, writer = await asyncio.open_connection(LAMP_HOST, LAMP_PORT)
        writer.write((
            "%s /elgato/lights HTTP/1.1\r\nHost: %s:%d\r\nContent-Type: application/json\r\n"
            "Content-Length: %d\r\nConnection: close\r\n\r\n" % (method, LAMP_HOST, LAMP_PORT, len(body))
        ).encode() + body)
        await writer.drain()
        status = (await reader.readline()).split()
        if len(status) < 2 or status[1] != b"200":
            raise ValueError("HTTP status")
        length = 0
        for _ in range(20):
            line = await reader.readline()
            if line in (b"\r\n", b""):
                break
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1])
        if not 0 < length <= MAX_BODY:
            raise ValueError("content length")
        try:
            data = await reader.readexactly(length)
        except EOFError:
            raise ValueError("short body")
        return control.parse_lights(data)
    finally:
        if writer:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass


async def request(method, body=b""):
    failed = True
    try:
        state = await asyncio.wait_for(http(method, body), HTTP_TIMEOUT_S)
        failed = False
        return state
    except asyncio.TimeoutError:
        raise OSError("timeout")
    finally:
        if failed:
            # A connection cancelled while it is being set up is closed only by the garbage
            # collector. Without this no new one is possible after five of them (measured).
            gc.collect()


async def join(wlan, panel):
    """Join the lamp's access point. Return True on success."""
    panel.status = "Suche Lampe"
    await asyncio.sleep_ms(50)  # show it before the blocking scan
    found = {s[1]: s[0] for s in wlan.scan() if s[0].startswith(SSID_PREFIX)}
    if len(found) != 1:
        # never guess: a second one may belong to a neighbour
        panel.status = "Mehrere Lampen" if found else "Keine Lampe"
        return False
    bssid, ssid = list(found.items())[0]
    panel.status = "Verbinde"
    wlan.connect(ssid, None, bssid=bssid)
    start = time.ticks_ms()
    while not wlan.isconnected():
        if time.ticks_diff(time.ticks_ms(), start) > 10000:
            wlan.disconnect()
            return False
        await asyncio.sleep_ms(100)
    return True


async def lamp(panel):
    ctl = panel.ctl
    wlan = network.WLAN(network.WLAN.IF_STA)
    wlan.active(True)
    wlan.config(pm=network.WLAN.PM_PERFORMANCE)
    failures = 0
    last_poll = None
    while True:
        panel.alive()
        change = None
        try:
            if not wlan.isconnected():
                ctl.offline()
                last_poll = None
                if not await join(wlan, panel):
                    await asyncio.sleep(3)
                    continue
                failures = 0
            now = time.ticks_ms()
            change = ctl.next_request(now)
            if change:
                state = await request("PUT", json.dumps({"lights": [change]}).encode())
                ctl.written(change, state)
                last_poll = time.ticks_ms()
            elif last_poll is None or time.ticks_diff(now, last_poll) >= POLL_INTERVAL_MS:
                revision = ctl.revision
                state = await request("GET")
                ctl.polled(state, revision)
                last_poll = time.ticks_ms()
            else:
                await asyncio.sleep_ms(20)
                continue
            failures = 0
            rest = WRITE_INTERVAL_MS - time.ticks_diff(time.ticks_ms(), now)
            if change and rest > 0:
                await asyncio.sleep_ms(rest)
        except (OSError, ValueError) as e:
            print("lamp:", repr(e))
            failures += 1
            if change and ctl.online:
                ctl.failed(change)
            if failures >= MAX_FAILURES:
                failures = 0
                ctl.offline()
                panel.status = "Keine Antwort"
                wlan.disconnect()
            await asyncio.sleep(1)


async def main(dog):
    panel = Panel()
    panel.load_preset()
    await asyncio.gather(panel.ui(dog), lamp(panel))


def run():
    dog = Watchdog()
    try:
        try:
            asyncio.run(main(dog))
        except Exception as e:
            sys.print_exception(e)
            dog.feed()
            time.sleep(5)
            machine.reset()
    except KeyboardInterrupt:  # mpremote
        dog.stop()
        raise


if __name__ == "__main__":
    run()
