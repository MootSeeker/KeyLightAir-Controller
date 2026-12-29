"""Stripboard layout of the panel: data, net check and drawings.

    python stripboard.py            check the layout, then write the drawings next to this file

Holes are (strip, column) with the numbers printed on the copper side: strips 3..34, columns 1..42.
Strips run horizontally. Both sides show column 1 on the left; the component side has strip 34 on top.
"""
import itertools
import pathlib

STRIPS, COLUMNS = range(3, 35), range(1, 43)
KEEP_STRIP, KEEP_COLUMN = 8, 11  # the board is sawn off below strip 8 and left of column 11 for the console
SCREWS = [(33, 12), (33, 41), (9, 12), (9, 41)]  # drill 2.9 mm, same places as in CAD/src/console_fusion.py

PICO_LEFT, PICO_RIGHT = 19, 26  # columns of pins 1-20 and 40-21, USB at strip 34
PICO_NAMES = {
    1: "GP0", 2: "GP1", 3: "GND", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 8: "GND", 9: "GP6", 10: "GP7",
    11: "GP8", 12: "GP9", 13: "GND", 14: "GP10", 15: "GP11", 16: "GP12", 17: "GP13", 18: "GND", 19: "GP14",
    20: "GP15", 21: "GP16", 22: "GP17", 23: "GND", 24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 28: "GND",
    29: "GP22", 30: "RUN", 31: "GP26", 32: "GP27", 33: "AGND", 34: "GP28", 35: "VREF", 36: "3V3", 37: "3V3_EN",
    38: "GND", 39: "VSYS", 40: "VBUS",
}


def pico_hole(pin):
    return (35 - pin, PICO_LEFT) if pin <= 20 else (pin - 6, PICO_RIGHT)


# A cut removes the copper around one hole.
CUTS_PICO = [(s, 22) for s in range(15, 35)]
CUTS_LEFT = [(30, 17), (29, 17), (27, 17), (20, 17)]
CUTS_5V = [(34, 27), (33, 27)]  # keeps the 5 V strips short
CUTS = CUTS_PICO + CUTS_LEFT + CUTS_5V

DISPLAY = {"GND": (30, 14), "VIN": (29, 14), "SCL": (28, 14), "SDA": (27, 14)}
# wires to the button board in the lid
BUTTONS = {"T1": {"sig": (20, 13), "gnd": (22, 13)}, "T2": {"sig": (15, 13), "gnd": (17, 13)}}
RESISTORS = {"R1": ((16, 12), (11, 12)), "R2": ((15, 14), (11, 14))}

# Button board: 7 strips x 27 holes from the small stripboard, own numbering, seen from the component side.
# Legs on the same strip are connected inside the button. The screw heads sit on the copper side,
# so the strips around all three screws are cut off.
B_STRIPS, B_COLUMNS = range(1, 8), range(1, 28)
B_SCREWS = [(4, 2), (4, 14), (4, 26)]
B_BUTTONS = {"T1": {"sig": [(3, 6), (3, 9)], "gnd": [(5, 6), (5, 9)]}, "T2": {"sig": [(3, 19), (3, 22)], "gnd": [(5, 19), (5, 22)]}}
B_WIRES = {"T1": {"sig": (3, 10), "gnd": (5, 10)}, "T2": {"sig": (3, 18), "gnd": (5, 18)}}
B_CUTS = [(s, c) for s in (3, 5) for c in (4, 12, 16, 24)]
POTS = {
    "P1": {"-": (32, 39), "+": (30, 39), "W": (25, 39)},
    "P2": {"-": (32, 36), "+": (30, 36), "W": (26, 36)},
    "P3": {"-": (32, 32), "+": (30, 32), "W": (28, 32)},
}
LINKS = {
    "D1": ((30, 28), (11, 28), "3,3 V nach unten"),
    "D2": ((11, 15), (29, 15), "3,3 V zum Display"),
    "D3": ((32, 16), (30, 16), "GND zum Display"),
    "D4": ((29, 18), (27, 16), "SDA zum Display"),
    "D5": ((20, 16), (16, 16), "Taster T1 zu GP14"),
}

# Wanted circuit, from main.py and README.md. Pins not listed must stay alone (GND pins are one net).
NETS = {
    "GND": ["Pico.38", "Display.GND", "T1.gnd", "T2.gnd", "P1.-", "P2.-", "P3.-"],
    "3V3": ["Pico.36", "Display.VIN", "R1.b", "R2.b", "P1.+", "P2.+", "P3.+"],
    "SDA": ["Pico.6", "Display.SDA"],
    "SCL": ["Pico.7", "Display.SCL"],
    "T1": ["Pico.19", "T1.sig", "R1.a"],
    "T2": ["Pico.20", "T2.sig", "R2.a"],
    "P1": ["Pico.31", "P1.W"],
    "P2": ["Pico.32", "P2.W"],
    "P3": ["Pico.34", "P3.W"],
}


def terminals():
    t = {"Pico.%d" % p: [pico_hole(p)] for p in range(1, 41)}
    t.update({"Display." + n: [h] for n, h in DISPLAY.items()})
    for name, b in BUTTONS.items():
        for leg, (s, c) in b.items():
            t["%s.%s" % (name, leg)] = [(s, c)]
    for name, (a, b) in RESISTORS.items():
        t[name + ".a"], t[name + ".b"] = [a], [b]
    for name, p in POTS.items():
        t.update({"%s.%s" % (name, k): [h] for k, h in p.items()})
    return t


def check(cuts=CUTS, links=LINKS):
    """Return a list of errors; empty if the board makes exactly the wanted circuit."""
    errors = []
    term = terminals()
    used = [h for hs in term.values() for h in hs] + [h for a, b, _ in links.values() for h in (a, b)]
    for h in set(used):
        if used.count(h) > 1:
            errors.append("hole used twice: %s" % (h,))
        if h in cuts:
            errors.append("hole is cut: %s" % (h,))
    for h in used:
        if any(max(abs(h[0] - a), abs(h[1] - b)) < 2 for a, b in SCREWS):
            errors.append("under a screw: %s" % (h,))
    for s, c in used + list(cuts):
        if s not in STRIPS or c not in COLUMNS or s < KEEP_STRIP or c < KEEP_COLUMN:
            errors.append("outside the board: %s" % ((s, c),))

    parent = {(s, c): (s, c) for s in STRIPS for c in COLUMNS}

    def find(h):
        while parent[h] != h:
            h = parent[h]
        return h

    for s in STRIPS:
        for c in COLUMNS[:-1]:
            if (s, c) not in cuts and (s, c + 1) not in cuts:
                parent[find((s, c))] = find((s, c + 1))
    for a, b, _ in links.values():
        parent[find(a)] = find(b)
    grounds = ["Pico.%d" % p for p, n in PICO_NAMES.items() if n == "GND"]
    for g in grounds:
        parent[find(term[g][0])] = find(term["Pico.38"][0])

    want = {t: net for net, ts in NETS.items() for t in ts}
    want.update({g: "GND" for g in grounds})
    for t in term:
        want.setdefault(t, t)  # everything else alone
    for a, b in itertools.combinations(term, 2):
        joined = find(term[a][0]) == find(term[b][0])
        if joined != (want[a] == want[b]):
            errors.append("%s: %s - %s" % ("SHORT" if joined else "OPEN", a, b))
    return errors


def check_buttons(cuts=B_CUTS):
    """Every wire must reach both legs of its own contact and nothing else, screws must touch no net."""
    errors, owner = [], {}
    for t, legs in B_BUTTONS.items():
        for leg, holes in legs.items():
            net = t + "." + leg
            for s, c in holes + [B_WIRES[t][leg]]:
                if (s, c) in cuts or owner.get((s, c), net) != net:
                    errors.append("hole not free: %s" % ((s, c),))
                for d in (1, -1):  # walk along the copper
                    k = c
                    while k in B_COLUMNS and (s, k) not in cuts:
                        if owner.setdefault((s, k), net) != net:
                            errors.append("SHORT %s - %s" % (net, owner[s, k]))
                        k += d
    for s, c in B_SCREWS:
        errors += ["screw head on %s" % n for (a, b), n in owner.items() if abs(a - s) <= 1 and abs(b - c) <= 1]
    return errors


def self_test():
    """Every cut that separates two nets and every link must be missed by the check."""
    needless = [c for c in CUTS if not check(cuts=[x for x in CUTS if x != c])]
    # strips 17, 22 and 32 have GND pins on both sides; cut anyway to keep one simple rule
    assert sorted(needless) == sorted(CUTS_5V + [(17, 22), (22, 22), (32, 22)]), needless
    for name in LINKS:
        assert check(links={k: v for k, v in LINKS.items() if k != name}), name
    for cut in B_CUTS:
        assert check_buttons([x for x in B_CUTS if x != cut]), cut


COL = {"GND": "#1f4fbf", "3V3": "#d0202c", "SDA": "#16915a", "SCL": "#c79a00", "sig": "#e07010"}


def base(ax, copper):
    from matplotlib.patches import Circle, Rectangle

    ax.add_patch(Rectangle((-3.6, 1.6), 46.4, 33.4, fc="#f3e9b8", ec="#8a7a40", lw=1.5, zorder=0))
    ax.add_patch(Circle((-2.2, 33), 0.4, fc="white", ec="#555", zorder=1))
    for s in STRIPS:
        ax.add_patch(Rectangle((0.5, s - 0.4), 42, 0.8, fc="#d99a5b" if copper else "#ecd9a4", ec="none", zorder=1))
        ax.text(-0.1, s, str(s), ha="right", va="center", fontsize=8, weight="bold" if s % 5 == 0 else None)
        for c in COLUMNS:
            ax.add_patch(Circle((c, s), 0.14, fc="#4a3a20" if copper else "#a89458", ec="none", zorder=2))
    for c in COLUMNS:
        if c == 1 or c % 2 == 0:
            for y in (1.0, 35.6):
                ax.text(c, y, str(c), ha="center", va="center", fontsize=8, weight="bold" if c % 5 == 0 else None)
    grey = dict(fc="#777", ec="none", alpha=.55, zorder=8)
    ax.add_patch(Rectangle((-3.6, 1.6), KEEP_COLUMN - .5 + 3.6, 33.4, **grey))
    ax.add_patch(Rectangle((KEEP_COLUMN - .5, 1.6), 42.8 - KEEP_COLUMN + .5, KEEP_STRIP - .5 - 1.6, **grey))
    ax.plot([KEEP_COLUMN - .5] * 2, [KEEP_STRIP - .5, 35], color="black", lw=2.5, ls="--", zorder=9)
    ax.plot([KEEP_COLUMN - .5, 42.8], [KEEP_STRIP - .5] * 2, color="black", lw=2.5, ls="--", zorder=9)
    ax.text(3.6, 18, "ABSÄGEN\nlinks von Spalte 11", ha="center", va="center", fontsize=12, weight="bold", color="white", zorder=10)
    ax.text(27, 4.6, "ABSÄGEN: Bahnen 3 bis 7", ha="center", va="center", fontsize=12, weight="bold", color="white", zorder=10)
    for s, c in SCREWS:
        ax.add_patch(Circle((c, s), .57, fc="white", ec="black", lw=2, zorder=9))
    ax.set_xlim(-4.2, 43.4)
    ax.set_ylim(36.4, 0.3) if copper else ax.set_ylim(0.3, 36.4)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_copper(path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle

    fig, ax = plt.subplots(figsize=(15, 12.2))
    base(ax, True)
    for group, color in ((CUTS_PICO, "#d0202c"), (CUTS_LEFT, "#1f4fbf"), (CUTS_5V, "#7a1fa0")):
        for s, c in group:
            ax.add_patch(Rectangle((c - 0.45, s - 0.42), 0.9, 0.84, fc="white", ec="none", zorder=3))
            ax.plot([c - .4, c + .4], [s - .4, s + .4], color=color, lw=3, zorder=4)
            ax.plot([c - .4, c + .4], [s + .4, s - .4], color=color, lw=3, zorder=4)
    for p in range(1, 41):
        s, c = pico_hole(p)
        ax.add_patch(Circle((c, s), 0.3, fc="none", ec="#222", lw=1.2, zorder=4))
    others = [h for n, hs in terminals().items() if not n.startswith("Pico") for h in hs]
    others += [h for a, b, _ in LINKS.values() for h in (a, b)]
    for s, c in others:
        ax.add_patch(Circle((c, s), 0.3, fc="none", ec="#0a7a30", lw=1.2, zorder=4))
    box = dict(fc="white", ec="none", alpha=.9, pad=1.5)
    ax.text(22, 13.2, "ROT: 20 Trennungen\nSpalte 22, Bahnen 15–34", color="#d0202c", ha="center", va="center", fontsize=11, weight="bold", bbox=box, zorder=6)
    ax.text(14.8, 24.3, "BLAU: Spalte 17\n20, 27, 29, 30", color="#1f4fbf", ha="center", va="center", fontsize=11, weight="bold", bbox=box, zorder=6)
    ax.text(35.2, 34, "VIOLETT: 2 Trennungen, Spalte 27\nBahnen 33, 34", color="#7a1fa0", ha="center", va="center", fontsize=11, weight="bold", bbox=box, zorder=6)
    ax.set_title("KUPFERSEITE – hier trennen (26 Stellen), 4 Löcher 2,9 mm bohren\nBahn 3 oben, aufgedruckte Nummern links. Schwarze Kreise: Pico-Pins, grüne: übrige Lötstellen",
                 fontsize=13, weight="bold")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def draw_parts(path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(15, 12.2))
    base(ax, False)

    def dot(h, color):
        ax.add_patch(Circle((h[1], h[0]), 0.3, fc=color, ec="black", lw=.7, zorder=9))

    # Pico: 21 x 51 mm
    ax.add_patch(Rectangle((22.5 - 4.13, 24.5 - 10.04), 8.27, 20.08, fc="#2f8f5b", ec="#12402a", alpha=.9, zorder=3))
    ax.add_patch(Rectangle((22.5 - 1.5, 33.1), 3, 1.95, fc="#bbb", ec="#444", zorder=4))
    ax.text(22.5, 32.4, "USB", ha="center", va="center", fontsize=9, weight="bold", color="white", zorder=5)
    ax.text(22.5, 21, "Pico W", ha="center", va="center", fontsize=11, weight="bold", color="white", zorder=5)
    ax.text(22.5, 15.6, "Antenne", ha="center", va="center", fontsize=8, color="white", zorder=5)
    pin_color = {}
    for net, ts in NETS.items():
        for t in ts:
            if t.startswith("Pico."):
                pin_color[int(t[5:])] = COL.get(net, COL["sig"])
    pin_color.update({3: COL["GND"], 13: COL["GND"], 18: COL["GND"]})  # used through their strips
    for p in range(1, 41):
        s, c = pico_hole(p)
        dot((s, c), pin_color.get(p, "#ddd"))
        left = p <= 20
        ax.text(c + (.5 if left else -.5), s, "%s" % PICO_NAMES[p], ha="left" if left else "right", va="center",
                fontsize=6.5, color="white", weight="bold" if p in pin_color else None, zorder=6)

    for n, h in DISPLAY.items():
        dot(h, COL.get({"VIN": "3V3"}.get(n, n)))
        ax.text(h[1] - .5, h[0], n, ha="right", va="center", fontsize=9, weight="bold", zorder=6)
    ax.text(12.6, 31.7, "Kabel Display", ha="center", va="center", fontsize=9, weight="bold", zorder=6)
    for name, b in BUTTONS.items():
        for leg, h in b.items():
            dot(h, COL["GND"] if leg == "gnd" else COL["sig"])
            ax.text(h[1] - .5, h[0], name + (" −" if leg == "gnd" else ""), ha="right", va="center", fontsize=9, weight="bold", zorder=6)
    for name, (a, b) in RESISTORS.items():
        ax.plot([a[1], b[1]], [a[0], b[0]], color="#777", lw=2, zorder=5)
        m = (a[0] + b[0]) / 2
        ax.add_patch(FancyBboxPatch((a[1] - .32, m - 1.2), .64, 2.4, boxstyle="round,pad=0.05", fc="#e6c88f", ec="#7a5a20", zorder=6))
        dot(a, COL["sig"]), dot(b, COL["3V3"])
        ax.text(a[1], m, name, rotation=90, ha="center", va="center", fontsize=8, weight="bold", zorder=7)
    net_of = {"D1": "3V3", "D2": "3V3", "D3": "GND", "D4": "SDA", "D5": "sig"}
    label = {"D1": (28.6, 18), "D2": (14.4, 19), "D3": (16.7, 31), "D4": (17.6, 27.5), "D5": (16.6, 18.5)}
    for name, (a, b, _) in LINKS.items():
        color = COL[net_of[name]]
        ax.plot([a[1], b[1]], [a[0], b[0]], color="white", lw=6, zorder=7)
        ax.plot([a[1], b[1]], [a[0], b[0]], color=color, lw=3.5, zorder=8)
        dot(a, color), dot(b, color)
        x, y = label[name]
        ax.text(x, y, name, ha="center", va="center", fontsize=9, color=color, weight="bold", zorder=10,
                bbox=dict(fc="white", ec=color, lw=.8, pad=1.2))
    role = {"P1": "Helligkeit", "P2": "Farbe", "P3": "Fade"}
    for name, p in POTS.items():
        for k, h in p.items():
            dot(h, {"-": COL["GND"], "+": COL["3V3"], "W": COL["sig"]}[k])
            ax.text(h[1] + .5, h[0], {"-": "−", "+": "+", "W": "Mitte"}[k], ha="left", va="center", fontsize=9, weight="bold", zorder=10)
        ax.text(p["-"][1], 33.6, "%s\n%s" % (name, role[name]), ha="center", va="center", fontsize=9, weight="bold", zorder=10,
                bbox=dict(fc="white", ec="#888", pad=1.5))
    ax.text(35.5, 12, "Bahn 11 = 3,3 V, R1 und R2 = 10 kΩ", ha="center", va="center", fontsize=9, color=COL["3V3"], weight="bold")
    ax.text(38, 23, "Potis: Drähte anlöten", ha="center", va="center", fontsize=9)
    ax.set_title("BESTÜCKUNGSSEITE – Hauptplatine gekürzt für das Gehäuse (Bahn 34 oben)\n"
                 "Blau GND · Rot 3,3 V · Grün SDA · Gelb SCL · Orange Taster und Schleifer", fontsize=13, weight="bold")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def draw_buttons(path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle

    fig, axes = plt.subplots(2, 1, figsize=(13, 8.6))
    for ax, copper in zip(axes, (True, False)):
        ax.add_patch(Rectangle((.5, .5), 27, 7, fc="#f3e9b8", ec="#8a7a40", lw=1.5))
        for s in B_STRIPS:
            ax.add_patch(Rectangle((.5, s - .4), 27, .8, fc="#d99a5b" if copper else "#ecd9a4", ec="none"))
            ax.text(0, s, str(s), ha="center", va="center", fontsize=9)
            for c in B_COLUMNS:
                ax.add_patch(Circle((c, s), .14, fc="#4a3a20", ec="none"))
        for c in B_COLUMNS:
            ax.text(c, 8, str(c), ha="center", va="center", fontsize=8)
        for s, c in B_SCREWS:
            ax.add_patch(Circle((c, s), .57, fc="white", ec="black", lw=2, zorder=5))
        if copper:
            for s, c in B_CUTS:
                ax.add_patch(Rectangle((c - .45, s - .42), .9, .84, fc="white", ec="none", zorder=3))
                for d in (1, -1):
                    ax.plot([c - .4, c + .4], [s - .4 * d, s + .4 * d], color="#d0202c", lw=3, zorder=4)
        for t, legs in B_BUTTONS.items():
            if not copper:
                x = (legs["sig"][0][1] + legs["sig"][1][1]) / 2
                ax.add_patch(Rectangle((x - 1.18, 2.82), 2.36, 2.36, fc="#555", ec="black", zorder=3))
                ax.text(x, 4, t, ha="center", va="center", color="white", weight="bold", zorder=4)
            for leg, holes in legs.items():
                for s, c in holes:
                    ax.add_patch(Circle((c, s), .3, fc="#ddd", ec="black", zorder=6))
                s, c = B_WIRES[t][leg]
                ax.add_patch(Circle((c, s), .32, fc=COL["GND"] if leg == "gnd" else COL["sig"], ec="black", zorder=6))
        ax.set_xlim(-.8, 28.2)
        ax.set_ylim(8.6, 0) if copper else ax.set_ylim(0, 8.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title("KUPFERSEITE: 8 Trennungen, Bahnen 3 und 5, Spalten 4, 12, 16, 24 · Schraubenlöcher 2,9 mm: Bahn 4, Spalten 2, 14, 26" if copper
                     else "BESTÜCKUNGSSEITE: graue Beine = Taster, blau = GND-Draht, orange = Signal-Draht (Bahn 7 oben)", fontsize=11, weight="bold")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    found = check() + check_buttons()
    if found:
        raise SystemExit("\n".join(found))
    self_test()
    print("net check ok: %d cuts, %d links" % (len(CUTS), len(LINKS)))
    here = pathlib.Path(__file__).parent
    draw_copper(here / "copper-cuts.png")
    draw_parts(here / "parts.png")
    draw_buttons(here / "button-board.png")
