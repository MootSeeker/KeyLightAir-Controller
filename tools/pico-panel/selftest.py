"""Self-test on the Pico itself, started from the PC. Nothing is installed on the Pico.

    python -m mpremote mount tools/pico-panel exec "import selftest; selftest.auto()"
    python -m mpremote mount tools/pico-panel exec "import selftest; selftest.lamp()"
    python -m mpremote mount tools/pico-panel exec "import selftest; selftest.hands()"

auto   logic tests on the Pico, display, inputs at rest, memory; needs nobody
lamp   joins the lamp, changes it for about 20 s and restores its state (not after Ctrl-C)
hands  asks for every button and knob
"""
import asyncio
import gc
import os
import random
import sys
import time

import main

results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print("%-4s %s  %s" % ("ok" if ok else "FAIL", name, info))
    return ok


def summary():
    print("RESULT: %d of %d ok%s" % (sum(results), len(results), "" if all(results) else ", FAILED"))
    results.clear()


# just enough of unittest to run test_control.py with the Pico's own 32 bit floats
class _Raises:
    def __init__(self, error):
        self.error = error

    def __enter__(self):
        pass

    def __exit__(self, kind, value, trace):
        assert kind and issubclass(kind, self.error), "did not raise"
        return True


class TestCase:
    def assertEqual(self, a, b, msg=None):
        assert a == b, "%r != %r" % (a, b)

    def assertLess(self, a, b):
        assert a < b, "%r >= %r" % (a, b)

    def assertTrue(self, a, msg=None):
        assert a, msg

    def assertFalse(self, a, msg=None):
        assert not a, msg

    def assertIsNone(self, a, msg=None):
        assert a is None, "%r is not None" % (a,)

    def assertIsNotNone(self, a, msg=None):
        assert a is not None, msg

    def assertRaises(self, error, msg=None):
        return _Raises(error)


class _Random:
    def __init__(self, seed):
        random.seed(seed)

    def randint(self, a, b):
        return random.randint(a, b)


class _Module:
    pass


def logic():
    fake, rng = _Module(), _Module()
    fake.TestCase, rng.Random = TestCase, _Random
    sys.modules["unittest"], real = fake, sys.modules.get("random")
    sys.modules["random"] = rng
    try:
        import test_control
    finally:
        sys.modules["random"] = real or random
        del sys.modules["unittest"]
    for cls in [v for v in test_control.__dict__.values() if isinstance(v, type) and issubclass(v, TestCase)]:
        for name in sorted(n for n in dir(cls) if n.startswith("test_")):
            try:
                getattr(cls(), name)()
                check(name, True)
            except Exception as e:
                check(name, False, repr(e))


def auto():
    logic()
    panel = main.Panel()
    fb = panel.oled.fb
    fb.fill(0)
    fb.rect(0, 0, 128, 64, 1)
    fb.text("Selbsttest", 24, 28)
    start = time.ticks_ms()
    check("display answers", panel.oled.show(), "%d ms per frame, a frame and 'Selbsttest' must be visible" % time.ticks_diff(time.ticks_ms(), start))
    pad = main.machine.mem32[0x4001C000 + 4 + 4 * main.PIN_POTS[0]]
    check("pull-down of the left knob", pad & 0x0C == 0x04, hex(pad))
    check("buttons released", all(p.value() for p in panel.levels), [p.value() for p in panel.levels])

    raw = [[] for _ in panel.adcs]
    for _ in range(300):
        for a, r in zip(panel.adcs, raw):
            r.append(main.read_pot(a))
    noise = []
    for r in raw:  # as smoothed by control.Pot
        x, low, high = r[0], None, None
        for k, v in enumerate(r):
            x += (v - x) / main.control.POT_SMOOTHING
            if k >= 50:
                low, high = min(x, low or x), max(x, high or x)
        noise.append(round(high - low))
    check("knobs quiet", max(noise) < main.control.POT_MOVE // 2, "spread %s, level %s" % (noise, [r[-1] for r in raw]))
    moved, start = 0, time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < 5000:
        now = time.ticks_ms()
        for a, p in zip(panel.adcs, panel.pots):
            moved += p.update(main.read_pot(a), now)
        time.sleep_ms(10)
    check("no ghost movement in 5 s", not moved, moved)

    main.PRESET_FILE = "/selftest.txt"  # on the Pico, not the real preset
    panel.ctl.polled((1, 42, 250), panel.ctl.revision)
    ok = panel.save_preset() == "Gespeichert" and panel.save_preset() == "Gespeichert"
    other = main.Panel()
    other.load_preset()
    check("preset file", ok and other.ctl.preset == (42, 250), other.ctl.preset)
    os.remove(main.PRESET_FILE)

    gc.collect()
    disk = os.statvfs("/")
    check("memory", gc.mem_free() > 50000 and disk[0] * disk[3] > 50000, "RAM %d, flash %d bytes free" % (gc.mem_free(), disk[0] * disk[3]))
    summary()


async def _settle(ctl, ms=8000):
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < ms:
        await asyncio.sleep_ms(50)
        if ctl.online and ctl._fade is None and ctl.next_request(time.ticks_ms()) is None:
            return time.ticks_diff(time.ticks_ms(), start)
    return None


async def _unreachable():
    """Attempts that get no answer must not use up the connections of the Pico."""
    host, limit = main.LAMP_HOST, main.HTTP_TIMEOUT_S
    main.LAMP_HOST, main.HTTP_TIMEOUT_S = "192.168.62.200", 0.5  # nobody there
    errors = set()
    try:
        for _ in range(12):
            try:
                await main.request("GET")
            except OSError as e:
                errors.add(str(e))
    finally:
        main.LAMP_HOST, main.HTTP_TIMEOUT_S = host, limit
    answers = []
    for _ in range(main.MAX_FAILURES):  # as in main.lamp(): one lost request is no failure
        try:
            answers.append(await main.request("GET"))
            break
        except (OSError, ValueError) as e:
            answers.append(repr(e))
    check("lamp answers after 12 dead connections", isinstance(answers[-1], tuple), "%s, %s" % (errors, answers))


async def _lamp():
    panel = main.Panel()
    ctl = panel.ctl
    main.network.WLAN(main.network.WLAN.IF_STA).disconnect()  # a soft reset keeps the connection
    await asyncio.sleep(1)
    start = time.ticks_ms()
    task = asyncio.create_task(main.lamp(panel))
    try:
        while not ctl.online and time.ticks_diff(time.ticks_ms(), start) < 40000:
            await asyncio.sleep_ms(50)
        if not check("lamp found and read", ctl.online, "%s, %d ms" % (panel.status, time.ticks_diff(time.ticks_ms(), start))):
            return
        before = ctl.lamp
        print("     state before", before)
        await asyncio.sleep(4)
        check("connecting changed nothing", ctl.lamp == before, ctl.lamp)
        try:
            if not ctl.on:
                ctl.toggle(time.ticks_ms())
                await _settle(ctl)
            for b in (3, 40):
                ctl.set_brightness(b)
                ms = await _settle(ctl)
                check("brightness %d" % b, ms is not None and ctl.lamp[:2] == (1, b), "%s ms" % ms)
            for t in (143, 344):
                ctl.set_mired(t)
                ms = await _settle(ctl)
                check("temperature %d" % t, ms is not None and ctl.lamp[2] == t, "%s ms" % ms)
            ctl.fade_ms = 2000
            for want in (0, 1):
                ctl.toggle(time.ticks_ms())
                ms = await _settle(ctl)
                check("fade to %s" % ("on" if want else "off"), ms is not None and ctl.lamp == (want, 40, 344), "%s ms" % ms)
            await asyncio.sleep(4)
            check("own reading agrees", ctl.lamp == (1, 40, 344), ctl.lamp)
        finally:
            ctl.fade_ms = 0
            for _ in range(400):  # the task reconnects by itself, wait up to 20 s
                if ctl.online:
                    break
                await asyncio.sleep_ms(50)
            if ctl.online:
                if ctl.on != before[0]:
                    ctl.toggle(time.ticks_ms())
                ctl.brightness, ctl.mired = before[1:]
                ctl.revision += 1  # a poll under way must not overrule this
                await _settle(ctl)
            check("state restored", ctl.lamp == before, ctl.lamp)
    finally:
        task.cancel()
    await asyncio.sleep_ms(100)
    await _unreachable()


def lamp():
    asyncio.run(_lamp())
    summary()


def hands(seconds=30):
    panel = main.Panel()

    def ask(text, done):
        print("->", text)
        fb = panel.oled.fb
        start = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), start) < seconds * 1000:
            now = time.ticks_ms()
            for a, p in zip(panel.adcs, panel.pots):
                p.update(main.read_pot(a), now)
            events = [b.update(p.value(), now) for b, p in zip(panel.buttons, panel.levels)]
            fb.fill(0)
            for k, line in enumerate(text.split("\n")):
                fb.text(line, 0, 4 + 12 * k)
            fb.text(" ".join("%3d" % round(p.position * 100) for p in panel.pots), 0, 54)
            panel.oled.show()
            if done(events):
                return check(text.replace("\n", " "), True)
        return check(text.replace("\n", " "), False, "nothing seen in %d s" % seconds)

    ask("Taste links\ndruecken", lambda e: e[0] == "press")
    ask("Taste rechts\nkurz druecken", lambda e: e[1] == "short")
    ask("Taste rechts\n1 s halten", lambda e: e[1] == "long")
    for k, name in enumerate(("links", "Mitte", "rechts")):
        ask("Regler %s\nganz nach links" % name, lambda e: panel.pots[k].position == 0)
        ask("Regler %s\nganz nach rechts" % name, lambda e: panel.pots[k].position == 1)
    summary()
