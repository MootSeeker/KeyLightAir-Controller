"""Host tests: python -m unittest discover -s tools/pico-panel"""
import random
import unittest

import control as c


def online(on=1, b=50, m=213, fade=0):
    x = c.Controller()
    x.polled((on, b, m), x.revision)
    x.fade_ms = fade
    return x


def send(x, now):
    r = x.next_request(now)
    if r:
        s = dict(zip(("on", "brightness", "temperature"), x.lamp))
        s.update(r)
        x.written(r, (s["on"], s["brightness"], s["temperature"]))
    return r


class Mapping(unittest.TestCase):
    def test_ends(self):
        self.assertEqual((c.brightness_from(0), c.brightness_from(1)), (3, 100))
        self.assertEqual((c.mired_from(0), c.mired_from(1)), (344, 143))
        self.assertEqual((c.fade_from(0), c.fade_from(1)), (0, 5000))
        self.assertEqual((c.kelvin(143), c.kelvin(344)), (6990, 2910))

    def test_ticks_wrap(self):
        self.assertEqual(c.ticks_diff(5, (1 << 30) - 5), 10)
        self.assertEqual(c.ticks_diff((1 << 30) - 5, 5), -10)


class PotTest(unittest.TestCase):
    def settled(self, raw):
        """A pot that has rested at raw for 1 s; the next call is at 1000 ms."""
        p = c.Pot()
        for now in range(0, 1000, 20):
            self.assertFalse(p.update(raw, now))
        return p

    def hold(self, p, raw, start, ms):
        return [p.update(raw, now) for now in range(start, start + ms, 20)]

    def test_noise_at_rest_is_no_movement(self):
        rng = random.Random(1)
        p = c.Pot()
        self.assertFalse(any(p.update(30000 + rng.randint(-460, 460), i * 14) for i in range(50000)))

    def test_noise_after_turning_is_no_movement(self):
        rng = random.Random(2)
        p = self.settled(30000)
        for i in range(200):
            p.update(40000 + rng.randint(-460, 460), 1000 + i * 14)
        self.assertFalse(any(p.update(40000 + rng.randint(-460, 460), 4000 + i * 14) for i in range(20000)))

    def test_quiet_signal_ends_the_movement(self):
        # rounding must not keep the knob "turning": it would overrule changes made elsewhere
        for raw in range(1000, 65000, 3777):
            p = self.settled(30000)
            for now in range(1000, 5000, 20):
                p.update(raw, now)
            self.assertFalse(any(p.update(raw, now) for now in range(5000, 6000, 20)), raw)

    def test_outlier_at_start(self):
        p = c.Pot()
        self.assertFalse(p.update(31500, 0))
        self.assertFalse(any(self.hold(p, 30000, 20, 3000)))

    def test_reaches_both_ends(self):
        for end, want in ((65300, 1.0), (330, 0.0)):
            p = self.settled(30000)
            self.assertTrue(any(self.hold(p, end, 1000, 1000)))
            self.assertEqual(p.position, want)

    def test_starts_at_ends(self):
        for raw, want in ((330, 0.0), (65300, 1.0)):
            self.assertEqual(self.settled(raw).position, want)

    def test_own_range(self):
        for raw, want in ((10300, 0.0), (49700, 1.0), (60000, 1.0)):
            p = c.Pot(10000, 50000)
            p.update(raw, 0)
            self.assertEqual(p.position, want)

    def test_beyond_the_range_is_no_movement(self):
        p = c.Pot(0, 40000)
        for now in range(0, 1000, 20):
            p.update(45000, now)
        self.assertFalse(any(p.update(raw, 1000 + i * 20) for i, raw in enumerate((65535, 41000) * 100)))
        self.assertEqual(p.position, 1.0)

    def test_movement_ends_when_the_stop_is_reached(self):
        p = self.settled(30000)
        for now in range(1000, 3000, 20):
            at_stop = p.position == 1.0
            moved = p.update(c.RAW_MAX, now)
            self.assertFalse(at_stop and moved)
        self.assertEqual(p.position, 1.0)

    def test_fine_while_turning_coarse_after_rest(self):
        p = self.settled(30000)
        self.assertFalse(any(self.hold(p, 30700, 1000, 1000)))
        self.assertTrue(any(self.hold(p, 32000, 2000, 1000)))
        self.assertTrue(any(self.hold(p, 32700, 3000, 1000)))
        self.assertFalse(any(self.hold(p, 33400, 7000, 1000)))


class ButtonTest(unittest.TestCase):
    def run_levels(self, spans):
        b, now, out = c.Button(), 0, []
        for level, ms in spans:
            for _ in range(ms // 10):
                now += 10
                e = b.update(level, now)
                if e:
                    out.append(e)
        return out

    def test_short(self):
        self.assertEqual(self.run_levels([(1, 50), (0, 200), (1, 200)]), ["press", "short"])

    def test_long_has_no_short(self):
        self.assertEqual(self.run_levels([(0, 1500), (1, 200)]), ["press", "long"])

    def test_bounce(self):
        self.assertEqual(self.run_levels([(0, 10), (1, 10), (0, 10), (1, 100)]), [])
        self.assertEqual(self.run_levels([(0, 20), (1, 20), (0, 20), (1, 100)]), [])
        self.assertEqual(self.run_levels([(0, 200), (1, 20), (0, 20), (1, 100)]), ["press", "short"])


class Parse(unittest.TestCase):
    def body(self, **k):
        import json
        light = dict(on=1, brightness=20, temperature=213)
        light.update(k)
        return json.dumps({"numberOfLights": 1, "lights": [light]})

    def test_valid(self):
        self.assertEqual(c.parse_lights(self.body()), (1, 20, 213))

    def test_invalid(self):
        bad = ["", "[]", "{}", '{"lights":[]}', "null", self.body(brightness=101), self.body(temperature=0),
               self.body(on=2), self.body(brightness="5"), self.body(on=None)]
        for b in bad:
            with self.assertRaises(ValueError, msg=b):
                c.parse_lights(b)


class Preset(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(c.unpack_preset(c.pack_preset(40, 250)), (40, 250))

    def test_damaged(self):
        good = c.pack_preset(40, 250)
        for t in ("", "x", good[:-1], good.replace("40", "90"), c.pack_preset(101, 250), c.pack_preset(40, 10)):
            self.assertIsNone(c.unpack_preset(t), t)


class ControllerTest(unittest.TestCase):
    def test_connecting_changes_nothing(self):
        self.assertIsNone(online().next_request(0))

    def test_offline_ignores_input(self):
        x = c.Controller()
        x.preset = (40, 250)
        x.toggle(0), x.set_brightness(90), x.set_mired(150)
        self.assertFalse(x.recall(0) or x.store())
        x.polled((0, 10, 200), x.revision)
        self.assertIsNone(x.next_request(0))

    def test_pending_change_dropped_on_disconnect(self):
        x = online()
        x.set_brightness(100)
        x.offline()
        x.polled((1, 50, 213), x.revision)
        self.assertIsNone(x.next_request(0))

    def test_knobs_send_only_the_changed_field_and_clamp(self):
        x = online()
        x.set_brightness(250)
        self.assertEqual(send(x, 0), {"brightness": 100})
        x.set_mired(-5)
        self.assertEqual(send(x, 0), {"temperature": 143})
        self.assertIsNone(send(x, 0))

    def test_knob_does_not_switch_on(self):
        x = online(on=0)
        x.set_brightness(80)
        self.assertEqual(send(x, 0), {"brightness": 80})

    def test_toggle_without_fade(self):
        x = online()
        x.toggle(0)
        self.assertEqual(send(x, 0), {"on": 0})
        x.toggle(0)
        self.assertEqual(send(x, 0), {"on": 1})

    def test_fade_off_and_on_keep_brightness(self):
        x = online(b=50, fade=1000)
        x.toggle(0)
        seen = []
        for now in range(0, 1001, 250):
            send(x, now)
            seen.append(x.lamp[:2])
        self.assertEqual(seen, [(1, 50), (1, 38), (1, 26), (1, 15), (0, 50)])
        x.toggle(2000)
        self.assertEqual(send(x, 2000), {"on": 1, "brightness": 3})
        send(x, 3000)
        self.assertEqual(x.lamp, (1, 50, 213))

    def test_fade_never_brighter_than_its_ends(self):
        for b in (0, 1, 3, 50, 100):
            x = online(b=b, fade=1000)
            x.toggle(0)
            self.assertTrue(all(x.output(t)[1] <= b for t in range(0, 1200, 10)))

    def test_toggle_during_fade_reverses_from_here(self):
        x = online(b=100, fade=1000)
        x.toggle(0)
        send(x, 500)
        x.toggle(500)
        self.assertEqual(x.output(500)[:2], x.lamp[:2])
        self.assertEqual(x.output(1500)[:2], (1, 100))

    def test_knob_interrupts_fade_in_but_not_fade_out(self):
        x = online(on=0, fade=1000)
        x.toggle(0)
        x.set_brightness(70)
        self.assertEqual(x.output(100)[:2], (1, 70))
        x.toggle(200)
        x.set_brightness(90)
        self.assertLess(x.output(700)[1], 70)
        self.assertEqual(x.output(1300)[:2], (0, 90))

    def test_recall_fades_and_switches_on(self):
        x = online(on=0, fade=1000)
        self.assertFalse(x.recall(0))
        x.preset = (80, 300)
        self.assertTrue(x.recall(0))
        self.assertEqual(x.output(0), (1, 3, 300))
        self.assertEqual(x.output(1000), (1, 80, 300))

    def test_external_change_is_followed(self):
        x = online()
        x.polled((0, 10, 300), x.revision)
        self.assertIsNone(x.next_request(0))
        self.assertEqual(x.on, 0)

    def test_poll_does_not_overwrite_operator(self):
        x = online()
        revision = x.revision
        x.set_brightness(80)
        x.polled((1, 50, 213), revision)
        self.assertEqual(x.next_request(0), {"brightness": 80})

    def test_poll_does_not_cancel_a_fade(self):
        x = online(b=50, fade=1000)
        x.toggle(0)
        send(x, 500)
        x.polled(x.lamp, x.revision)
        self.assertEqual(x.output(1000), (0, 50, 213))

    def test_second_press_after_lost_answer_is_sent(self):
        x = online()
        x.toggle(0)
        x.failed(x.next_request(0))  # the lamp may be off now
        x.toggle(10)
        self.assertEqual(x.next_request(10), {"on": 1})
        x.written({"on": 1}, (1, 50, 213))
        self.assertIsNone(x.next_request(10))

    def test_refused_value_is_not_repeated_forever(self):
        x = online()
        x.set_brightness(80)
        for _ in range(3):
            r = x.next_request(0)
            self.assertIsNotNone(r)
            x.written(r, (1, 50, 213))
        self.assertIsNone(x.next_request(0))


if __name__ == "__main__":
    unittest.main()
