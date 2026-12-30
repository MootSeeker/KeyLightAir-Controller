"""Control logic of the panel. No hardware access, runs on MicroPython and on the PC."""
import binascii
import json

BRIGHTNESS_MIN, BRIGHTNESS_MAX = 3, 100  # range of the original app
MIRED_COLD, MIRED_WARM = 143, 344
FADE_MAX_MS = 5000

RAW_MAX = 65535
POT_MOVE = 900  # a resting potentiometer must move this far to take over
POT_FOLLOW = 250  # hysteresis while it is being turned; smoothed noise is about +-150
POT_SMOOTHING = 8  # measured on the panel: +-450 before, +-150 after
POT_SETTLE_MS = 500  # the first readings after power-on are off
POT_END = 400  # margin so that both ends are reached
POT_REST_MS = 2000

DEBOUNCE_MS = 30
LONG_PRESS_MS = 1000

PRESET_VERSION = 1

_TICKS_HALF = 1 << 29


def ticks_diff(a, b):
    """Same as time.ticks_diff on the RP2040 (30 bit counter)."""
    return ((a - b + _TICKS_HALF) & (2 * _TICKS_HALF - 1)) - _TICKS_HALF


def clamp(value, low, high):
    return max(low, min(high, value))


def brightness_from(position):
    return round(BRIGHTNESS_MIN + position * (BRIGHTNESS_MAX - BRIGHTNESS_MIN))


def mired_from(position):
    """Left is warm, right is cold."""
    return round(MIRED_WARM + position * (MIRED_COLD - MIRED_WARM))


def fade_from(position):
    return round(position * FADE_MAX_MS / 100) * 100


def kelvin(mired):
    return round(100000 / mired) * 10


class Pot:
    """Turns noisy readings into a position 0..1 and tells real movement from noise."""

    def __init__(self, low=0, high=RAW_MAX):
        self.low, self.high = low, high  # readings at the left and right stop
        self.ref = None
        self.smooth = None
        self.started = 0
        self.moved_at = None

    @property
    def position(self):
        margin = POT_FOLLOW + POT_END
        low, high = self.low + margin, self.high - margin
        return clamp(((self.ref or 0) - low) / (high - low), 0.0, 1.0)

    def update(self, raw, now):
        """Return True if the knob was turned. The first readings are never a movement."""
        raw = clamp(raw, self.low, self.high)
        if self.smooth is None:
            self.smooth = self.ref = raw
            self.started = now
            return False
        self.smooth += (raw - self.smooth) / POT_SMOOTHING
        if self.started is not None:
            self.ref = self.smooth
            if ticks_diff(now, self.started) > POT_SETTLE_MS:
                self.started = None
            return False
        if self.moved_at is not None and ticks_diff(now, self.moved_at) > POT_REST_MS:
            self.moved_at = None
            self.ref = self.smooth  # same distance to the threshold in both directions
        delta = self.smooth - self.ref
        # + 1: ref is set exactly POT_FOLLOW away, rounding alone must not count as movement
        if abs(delta) <= (POT_MOVE if self.moved_at is None else POT_FOLLOW + 1):
            return False
        before = self.position
        self.ref = self.smooth - POT_FOLLOW if delta > 0 else self.smooth + POT_FOLLOW
        self.moved_at = now
        return self.position != before  # at a stop nothing changes any more


class Button:
    """Debounced active-low button. Returns "press", "short" (release) or "long"."""

    def __init__(self):
        self.down = False
        self.changed = None
        self.since = 0
        self.long_sent = False

    def update(self, level, now):
        down = level == 0
        if down == self.down:
            self.changed = None
        elif self.changed is None:
            self.changed = now
        elif ticks_diff(now, self.changed) >= DEBOUNCE_MS:
            self.down = down
            self.changed = None
            if down:
                self.since = now
                self.long_sent = False
                return "press"
            if not self.long_sent:
                return "short"
        if self.down and not self.long_sent and ticks_diff(now, self.since) >= LONG_PRESS_MS:
            self.long_sent = True
            return "long"
        return None


def parse_lights(body):
    """Return (on, brightness, mired) of a /lights response, or raise ValueError."""
    try:
        light = json.loads(body)["lights"][0]
        state = (light["on"], light["brightness"], light["temperature"])
    except (KeyError, IndexError, TypeError):
        raise ValueError("unexpected response")
    if not all(type(v) is int for v in state):
        raise ValueError("unexpected type")
    if state[0] not in (0, 1) or not 0 <= state[1] <= 100 or not MIRED_COLD <= state[2] <= MIRED_WARM:
        raise ValueError("value out of range")
    return state


def pack_preset(brightness, mired):
    payload = "%d,%d,%d" % (PRESET_VERSION, brightness, mired)
    return "%s,%d" % (payload, binascii.crc32(payload.encode()))


def unpack_preset(text):
    """Return (brightness, mired), or None if the stored data is not valid."""
    try:
        payload, crc = text.strip().rsplit(",", 1)
        if int(crc) != binascii.crc32(payload.encode()):
            return None
        version, brightness, mired = [int(v) for v in payload.split(",")]
    except ValueError:
        return None
    if version != PRESET_VERSION:
        return None
    if not BRIGHTNESS_MIN <= brightness <= BRIGHTNESS_MAX or not MIRED_COLD <= mired <= MIRED_WARM:
        return None
    return brightness, mired


class Controller:
    """Holds the wanted state and derives the next request from the lamp's last known state.

    Nothing is sent before the lamp's state was read once, so connecting changes nothing.
    """

    def __init__(self):
        self.lamp = None  # last state reported by the lamp, None while offline
        self.on = 0
        self.brightness = BRIGHTNESS_MIN
        self.mired = MIRED_WARM
        self.preset = None
        self.fade_ms = 0
        self.revision = 0  # counts operator actions
        self._fade = None  # (start, duration, from brightness, from mired)
        self._refused = 0

    @property
    def online(self):
        return self.lamp is not None

    def offline(self):
        """Drop everything pending: a late change after a reconnect would surprise."""
        self.lamp = None
        self._fade = None
        self._refused = 0
        self.revision += 1

    def _adopt(self, state):
        self.lamp = state
        self.on, self.brightness, self.mired = state
        self._fade = None
        self._refused = 0

    def output(self, now):
        """The state the lamp should have right now, including a running fade."""
        if self._fade is None:
            return self.on, self.brightness, self.mired
        start, duration, b0, m0 = self._fade
        elapsed = ticks_diff(now, start)
        if not 0 <= elapsed < duration:
            self._fade = None
            return self.on, self.brightness, self.mired
        b1 = self.brightness if self.on else min(b0, BRIGHTNESS_MIN)
        return (
            1,
            round(b0 + (b1 - b0) * elapsed / duration),
            round(m0 + (self.mired - m0) * elapsed / duration),
        )

    def _start_fade(self, before, now):
        """Fade from the output before the change to the new wanted state."""
        was_on, b0, m0 = before
        if not was_on:
            b0, m0 = min(self.brightness, BRIGHTNESS_MIN), self.mired
        self._fade = (now, self.fade_ms, b0, m0) if self.fade_ms and (was_on or self.on) else None

    def set_brightness(self, value):
        if self.online:
            self.brightness = clamp(value, BRIGHTNESS_MIN, BRIGHTNESS_MAX)
            self._knob()

    def set_mired(self, value):
        if self.online:
            self.mired = clamp(value, MIRED_COLD, MIRED_WARM)
            self._knob()

    def _knob(self):
        self.revision += 1
        if self.on:
            self._fade = None  # the knob acts at once; a fade to off continues

    def toggle(self, now):
        if self.online:
            before = self.output(now)
            self.on ^= 1
            self.revision += 1
            self._start_fade(before, now)

    def recall(self, now):
        """Switch on with the stored setting. Return False if there is none."""
        if not self.online or self.preset is None:
            return False
        before = self.output(now)
        self.on = 1
        self.brightness, self.mired = self.preset
        self.revision += 1
        self._start_fade(before, now)
        return True

    def store(self):
        """Take the current setting as preset. Return False while offline."""
        if not self.online:
            return False
        self.preset = (clamp(self.brightness, BRIGHTNESS_MIN, BRIGHTNESS_MAX), self.mired)
        return True

    def next_request(self, now):
        """Return the fields to send as a dict, or None if the lamp is up to date."""
        if not self.online:
            return None
        wanted = self.output(now)
        names = ("on", "brightness", "temperature")
        return {n: w for n, w, l in zip(names, wanted, self.lamp) if w != l} or None

    def written(self, request, state):
        """Lamp's answer to a request. After three refusals the lamp's state wins."""
        self.lamp = state
        reported = dict(zip(("on", "brightness", "temperature"), state))
        if all(reported[n] == v for n, v in request.items()):
            self._refused = 0
        else:
            self._refused += 1
            if self._refused >= 3:
                self._adopt(state)

    def failed(self, request):
        """No answer: the lamp may have applied the request or not, so send these fields again."""
        names = ("on", "brightness", "temperature")
        self.lamp = tuple(None if n in request else v for n, v in zip(names, self.lamp))

    def polled(self, state, revision):
        """State read from the lamp; follow it unless the operator acted meanwhile."""
        if self.lamp is None or (revision == self.revision and self._fade is None):
            self._adopt(state)
