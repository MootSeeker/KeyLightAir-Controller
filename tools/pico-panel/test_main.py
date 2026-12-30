"""Host tests of main.py with simulated hardware and a simulated lamp on localhost.

    python -m unittest discover -s tools/pico-panel
Time runs SPEED times faster than on the Pico.
"""
import asyncio
import json
import os
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

SPEED = 4
SSID = b"Elgato Key Light Air 1234"


class Hardware:
    """Everything the fake modules read or record."""

    def __init__(self):
        self.pins = {14: 1, 15: 1}
        self.adc = {28: 35535, 27: 35535, 26: 65235}  # left, middle, right knob; falls when turned right
        self.i2c = []
        self.i2c_ok = True
        self.networks = [(SSID, b"\x01")]
        self.accepts = True  # the access point lets us in
        self.connected = False
        self.joined = []
        self.fed = 0
        self.mem = {}
        self.texts = []


hw = Hardware()


class Pin:
    IN = 0

    def __init__(self, n, mode=None):
        self.n = n

    def value(self):
        return hw.pins[self.n]


class ADC:
    def __init__(self, n):
        self.n = n
        fakes["machine"].mem32.pop(0x4001E000 + 4 + 4 * n, None)  # the real one clears the pull-down

    def read_u16(self):
        return hw.adc[self.n]


class I2C:
    def __init__(self, *a, **k):
        pass

    def writeto(self, address, data):
        if not hw.i2c_ok:
            raise OSError(5)
        hw.i2c.append((address, bytes(data)))


class WDT:
    def __init__(self, timeout):
        assert timeout <= 8388

    def feed(self):
        hw.fed += 1


class FrameBuffer:
    def __init__(self, buf, *a):
        self.buf = buf

    def fill(self, c):
        hw.texts = []

    def text(self, s, x, y):
        assert x + 8 * len(s) <= 128, s
        hw.texts.append(s)

    def rect(self, *a):
        pass

    fill_rect = rect


class WLAN:
    IF_STA = 0
    PM_PERFORMANCE = 0

    def __init__(self, *a):
        pass

    def active(self, on):
        pass

    def config(self, **k):
        pass

    def scan(self):
        return [(s, b, 1, -50, 0, 0) for s, b in hw.networks]

    def connect(self, ssid, key, bssid=None):
        hw.joined.append((ssid, key, bssid))
        hw.connected = hw.accepts

    def isconnected(self):
        return hw.connected

    def disconnect(self):
        hw.connected = False


def module(name, **k):
    m = types.ModuleType(name)
    m.__dict__.update(k)
    return m


fakes = {
    "machine": module("machine", Pin=Pin, ADC=ADC, I2C=I2C, WDT=WDT, mem32={}, reset=None),
    "network": module("network", WLAN=WLAN),
    "framebuf": module("framebuf", FrameBuffer=FrameBuffer, MONO_VLSB=0),
}
with mock.patch.dict(sys.modules, fakes):
    sys.modules.pop("main", None)
    import main as m

TICKS = (1 << 30) - 1
m.time = types.SimpleNamespace(
    ticks_ms=lambda: int(time.monotonic() * 1000 * SPEED) & TICKS, ticks_diff=m.control.ticks_diff, sleep=mock.Mock())
m.asyncio = types.SimpleNamespace(
    sleep=lambda s: asyncio.sleep(s / SPEED), sleep_ms=lambda ms: asyncio.sleep(ms / 1000 / SPEED),
    wait_for=lambda c, s: asyncio.wait_for(c, s / SPEED), open_connection=asyncio.open_connection,
    gather=asyncio.gather, run=asyncio.run, TimeoutError=asyncio.TimeoutError)
m.LAMP_HOST = "127.0.0.1"


class Lamp:
    """Behaves like the lamp: partial bodies are accepted, values out of range ignored."""

    def __init__(self):
        self.state = {"on": 1, "brightness": 20, "temperature": 213}
        self.log = []
        self.raw = None  # fixed answer instead
        self.hang = False

    async def __aenter__(self):
        self.server = await asyncio.start_server(self.serve, "127.0.0.1", 0)
        m.LAMP_PORT = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *a):
        self.server.close()

    async def serve(self, reader, writer):
        try:
            head = (await reader.readuntil(b"\r\n\r\n")).decode()
            method, path = head.split()[:2]
            size = int(head.lower().split("content-length:")[1].split()[0])
            body = await reader.readexactly(size)
            assert path == "/elgato/lights"
            self.log.append((method, json.loads(body)["lights"][0] if body else None))
            if self.hang:
                await asyncio.sleep(3)
                return
            if method == "PUT":
                for k, v in self.log[-1][1].items():
                    low, high = {"on": (0, 1), "brightness": (0, 100), "temperature": (143, 344)}[k]
                    if low <= v <= high:
                        self.state[k] = v
            answer = json.dumps({"numberOfLights": 1, "lights": [self.state]}).encode()
            writer.write(self.raw if self.raw is not None else
                         b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(answer) + answer)
            await writer.drain()
        finally:
            writer.close()

    @property
    def puts(self):
        return [b for method, b in self.log if method == "PUT"]


class Base(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        hw.__init__()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        m.PRESET_FILE = os.path.join(folder.name, "preset.txt")
        m.os = types.SimpleNamespace(rename=os.replace)  # MicroPython's rename overwrites
        quiet = mock.patch("builtins.print")
        quiet.start()
        self.addCleanup(quiet.stop)


class Http(Base):
    async def test_get_and_put(self):
        async with Lamp() as lamp:
            self.assertEqual(await m.request("GET"), (1, 20, 213))
            self.assertEqual(await m.request("PUT", b'{"lights": [{"brightness": 60}]}'), (1, 60, 213))
            self.assertEqual(lamp.log, [("GET", None), ("PUT", {"brightness": 60})])

    async def test_bad_answers_are_errors(self):
        ok = b"HTTP/1.1 200 OK\r\n"
        async with Lamp() as lamp:
            for raw in (b"", b"\r\n", b"HTTP/1.1 500 X\r\n\r\n", ok + b"\r\n", ok + b"Content-Length: 0\r\n\r\n",
                        ok + b"Content-Length: -5\r\n\r\n", ok + b"Content-Length: x\r\n\r\n",
                        ok + b"Content-Length: 99999\r\n\r\n", ok + b"Content-Length: 50\r\n\r\n{}",
                        ok + b"Content-Length: 2\r\n\r\n{}", ok + b"Content-Length: 3\r\n\r\nabc"):
                lamp.raw = raw
                with self.assertRaises((OSError, ValueError), msg=raw):
                    await m.request("GET")

    async def test_failed_request_frees_its_connection(self):
        # only the call can be tested here; the effect is tested on the Pico by selftest.lamp()
        async with Lamp() as lamp:
            with mock.patch.object(m, "gc") as gc:
                await m.request("GET")
                gc.collect.assert_not_called()
                lamp.hang = True
                with self.assertRaises(OSError):
                    await m.request("GET")
                gc.collect.assert_called_once()

    async def test_hanging_lamp_times_out(self):
        async with Lamp() as lamp:
            lamp.hang = True
            start = time.monotonic()
            with self.assertRaises(OSError):
                await m.request("GET")
            self.assertLess(time.monotonic() - start, 1.5)


class Join(Base):
    async def join(self):
        panel = m.Panel()
        return await m.join(WLAN(), panel), panel.status

    async def test_one_lamp(self):
        hw.networks.append((b"Neighbour", b"\x09"))
        self.assertEqual(await self.join(), (True, "Verbinde"))
        self.assertEqual(hw.joined, [(SSID, None, b"\x01")])

    async def test_no_lamp(self):
        hw.networks = [(b"Neighbour", b"\x09")]
        self.assertEqual(await self.join(), (False, "Keine Lampe"))
        self.assertEqual(hw.joined, [])

    async def test_two_lamps_are_never_guessed(self):
        hw.networks.append((SSID, b"\x02"))
        self.assertEqual(await self.join(), (False, "Mehrere Lampen"))
        self.assertEqual(hw.joined, [])

    async def test_gives_up_when_refused(self):
        hw.accepts = False
        self.assertFalse((await self.join())[0])


class Display(Base):
    def test_frame(self):
        panel = m.Panel()
        self.assertTrue(panel.oled.show())
        self.assertEqual({a for a, _ in hw.i2c}, {0x3C})
        self.assertEqual(sum(len(d) - 1 for _, d in hw.i2c if d[0] == 0x40), 1024)
        self.assertEqual(hw.i2c[-1][1], b"\x00\xaf")  # on only after the picture

    def test_missing_display_is_retried(self):
        panel = m.Panel()
        hw.i2c_ok = False
        panel.draw(0)
        self.assertIsNone(panel.shown)
        hw.i2c_ok = True
        panel.draw(10)
        self.assertTrue(panel.oled.ready)

    def test_all_texts_fit(self):  # FrameBuffer.text checks the width
        panel = m.Panel()
        for text in ("Suche Lampe", "Mehrere Lampen", "Keine Antwort", "Speicherfehler"):
            panel.status = text
            panel.draw(0)
            self.assertIn(text, hw.texts)
        for b, t in ((0, 143), (100, 344)):
            panel.ctl.polled((1, b, t), panel.ctl.revision)
            panel.ctl.fade_ms = 5000
            panel.draw(0)
        self.assertEqual(hw.texts, ["Licht ein", "Hell    100 %", "Farbe  2910 K", "Fade    5.0 s"])


class Knobs(Base):
    def positions(self, left, middle, right):
        hw.adc = {28: left, 27: middle, 26: right}
        panel = m.Panel()
        for now in range(0, 1000, 10):
            panel.read_inputs(now)
        return [p.position for p in panel.pots]

    def test_measured_stops_give_the_full_range(self):
        self.assertEqual(self.positions(65534, 65533, 65532), [0, 0, 0])
        self.assertEqual(self.positions(65534, 63400, 65532)[1], 0)
        self.assertEqual(self.positions(19000, 6374, 229), [1, 1, 1])

    def test_open_left_wiper_stays_at_the_right_stop(self):
        self.assertEqual(self.positions(0, 30000, 30000)[0], 1)
        self.assertEqual(m.machine.mem32[0x4001E074], 4)  # pull-down of GP28


class PresetFile(Base):
    def test_survives_restart(self):
        panel = m.Panel()
        self.assertEqual(panel.save_preset(), "Keine Lampe")
        panel.ctl.polled((1, 42, 250), panel.ctl.revision)
        self.assertEqual(panel.save_preset(), "Gespeichert")
        other = m.Panel()
        other.load_preset()
        self.assertEqual(other.ctl.preset, (42, 250))

    def test_failed_write_keeps_the_old_one(self):
        panel = m.Panel()
        panel.ctl.polled((1, 42, 250), panel.ctl.revision)
        panel.save_preset()
        panel.ctl.set_brightness(90)
        m.os.rename = mock.Mock(side_effect=OSError)
        self.assertEqual(panel.save_preset(), "Speicherfehler")
        self.assertEqual(panel.ctl.preset, (42, 250))
        other = m.Panel()
        other.load_preset()
        self.assertEqual(other.ctl.preset, (42, 250))

    def test_missing_or_damaged_file(self):
        panel = m.Panel()
        panel.load_preset()
        self.assertIsNone(panel.ctl.preset)
        with open(m.PRESET_FILE, "wb") as f:
            f.write(b"\xff\x00garbage")
        panel.load_preset()
        self.assertIsNone(panel.ctl.preset)


class WholePanel(Base):
    """main() itself: inputs on the pins, requests at the lamp."""

    async def asyncSetUp(self):
        self.lamp = Lamp()
        await self.lamp.__aenter__()
        self.panels = []
        real = m.Panel

        def panel():
            self.panels.append(real())
            return self.panels[-1]

        patch = mock.patch.object(m, "Panel", panel)
        patch.start()
        self.addCleanup(patch.stop)
        self.task = asyncio.create_task(m.main(m.Watchdog()))
        await self.until(lambda: self.panel.ctl.online)
        await self.wait(700)  # potentiometers settle

    async def asyncTearDown(self):
        self.task.cancel()
        await asyncio.gather(self.task, return_exceptions=True)
        await self.lamp.__aexit__()

    @property
    def panel(self):
        return self.panels[0]

    async def wait(self, ms):
        await asyncio.sleep(ms / 1000 / SPEED)

    async def until(self, condition, ms=20000):
        for _ in range(ms // 40):
            if self.panels and condition():
                return
            if self.task.done():
                self.task.result()
            await self.wait(40)
        self.fail("not reached: %s %s" % (self.lamp.state, self.lamp.log[-3:]))

    async def press(self, pin, ms=300):
        hw.pins[pin] = 0
        await self.wait(ms)
        hw.pins[pin] = 1
        await self.wait(200)

    async def test_connecting_and_waiting_changes_nothing(self):
        await self.wait(7000)
        self.assertEqual(self.lamp.puts, [])
        self.assertGreaterEqual(len(self.lamp.log), 3)  # polls
        self.assertGreater(hw.fed, 10)
        self.assertEqual(hw.texts[0], "Licht ein")

    async def test_running_panel_keeps_feeding_the_watchdog(self):
        with mock.patch.object(m, "LAMP_TASK_MAX_MS", 1000):
            await self.wait(3000)
            fed = hw.fed
            await self.wait(1000)
            self.assertGreater(hw.fed, fed)

    async def test_buttons_and_knobs(self):
        await self.press(14)
        await self.until(lambda: self.lamp.state["on"] == 0)
        await self.press(14)
        await self.until(lambda: self.lamp.state["on"] == 1)
        hw.adc[28] = 235
        await self.until(lambda: self.lamp.state["brightness"] == 100)
        hw.adc[28] = 65235
        await self.until(lambda: self.lamp.state["brightness"] == 3)
        hw.adc[27] = 235
        await self.until(lambda: self.lamp.state["temperature"] == 143)
        hw.adc[27] = 65235
        await self.until(lambda: self.lamp.state["temperature"] == 344)

    async def test_store_and_recall(self):
        await self.press(15)
        self.assertEqual(self.panel.note, "Kein Speicher")
        await self.press(15, 1500)
        self.assertEqual(self.panel.note, "Gespeichert")
        hw.adc[28] = 235
        await self.until(lambda: self.lamp.state["brightness"] == 100)
        await self.press(14)
        await self.until(lambda: self.lamp.state["on"] == 0)
        await self.press(15)
        await self.until(lambda: self.lamp.state == {"on": 1, "brightness": 20, "temperature": 213})

    async def test_fade_uses_steps_and_ends_exactly(self):
        hw.adc[26] = 39035  # about 2 s
        await self.until(lambda: 1500 <= self.panel.ctl.fade_ms <= 2500)
        await self.press(14)
        await self.until(lambda: self.lamp.state["on"] == 0)
        values = [p["brightness"] for p in self.lamp.puts if p.get("on") != 0 and "brightness" in p]
        self.assertGreater(len(values), 2)
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertEqual(self.lamp.state["brightness"], 20)

    async def test_change_elsewhere_is_shown(self):
        self.lamp.state["brightness"] = 77
        await self.until(lambda: "Hell     77 %" in hw.texts)
        self.assertEqual(self.lamp.puts, [])

    async def test_lost_lamp_comes_back_without_surprise(self):
        self.lamp.hang = True
        await self.until(lambda: not self.panel.ctl.online, 30000)
        hw.networks = []
        await self.until(lambda: self.panel.status == "Keine Lampe")
        hw.adc[28] = 235
        await self.press(14)
        await self.press(15)
        self.assertEqual(self.panel.note, "Keine Lampe")
        await self.wait(4000)  # the knob comes to rest
        self.lamp.hang = False
        self.lamp.log.clear()
        hw.networks = [(SSID, b"\x01")]
        await self.until(lambda: self.panel.ctl.online)
        await self.wait(2000)
        self.assertEqual(self.lamp.puts, [])


class WatchdogTest(Base):
    async def feeds(self, alive):
        panel, dog = m.Panel(), m.Watchdog()
        if not alive:
            panel.lamp_alive_at = (m.time.ticks_ms() - m.LAMP_TASK_MAX_MS - 1) & TICKS
        task = asyncio.create_task(panel.ui(dog))
        await asyncio.sleep(.1)
        task.cancel()
        return hw.fed

    async def test_fed_while_the_network_task_lives(self):
        self.assertGreater(await self.feeds(True), 0)

    async def test_not_fed_when_the_network_task_hangs(self):
        self.assertEqual(await self.feeds(False), 0)


class Run(Base):
    def run_with(self, error):
        async def main(dog):
            raise error

        m.machine.mem32, m.machine.reset = hw.mem, mock.Mock()
        with mock.patch.object(m, "main", main), mock.patch.object(sys, "print_exception", mock.Mock(), create=True):
            m.run()

    def test_crash_restarts(self):
        self.run_with(RuntimeError())
        m.machine.reset.assert_called_once()
        self.assertEqual(hw.fed, 1)

    def test_ctrl_c_stops_the_watchdog(self):
        with self.assertRaises(KeyboardInterrupt):
            self.run_with(KeyboardInterrupt())
        self.assertEqual(hw.mem, {0x4005B000: 1 << 30})
        m.machine.reset.assert_not_called()


if __name__ == "__main__":
    unittest.main()
