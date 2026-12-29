"""Draw the printable building guide CAD/Bauanleitung.pdf (A4 landscape, German).

    1. run console_dump.py in Fusion (writes build/cad.json)
    2. python CAD/src/guide.py
The page is drawn in millimetres, so templates and scales are true when printed at 100 %.
"""
import json
import pathlib
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "CAD/src"), str(ROOT / "tools/pico-panel/stripboard")]
import drawing as dr  # noqa: E402
import stripboard as sb  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
DATE = "29.12.2026"
CAD = json.load(open(ROOT / "build/cad.json"))
P = CAD["params"]
BODY = {}
for _b in CAD["bodies"]:
    BODY.setdefault(_b["part"], []).append(_b)
RED, BLUE, GREY = "#c01a28", "#1746a8", "#555"
LIGHT = {
    "Gehaeuse": (.86, .88, .91), "Beschriftung": (.12, .12, .12), "Symbole": (.12, .12, .12), "Bodenplatte": (.75, .80, .87), "Tastenkappen": (1, .87, .62), "Displayhalter": (1, .80, .55),
    "Display 0.96 Zoll": (.62, .74, .95), "Tasterplatine": (.95, .88, .62), "Hauptplatine mit Pico W": (.95, .88, .62),
    "Potis": (.80, .80, .80), "Drehknoepfe": (.66, .66, .69), "Schrauben M2.5x6": (.93, .45, .42), "Lampe (Referenz)": (.93, .93, .93),
}
NAMED = {"Pico W": (.60, .85, .66), "USB-Buchse": (.8, .8, .8), "Funkmodul": (.8, .8, .8), "Stiftleiste 1": (.5, .5, .5),
         "Stiftleiste 2": (.5, .5, .5), "Taster T1": (.6, .6, .6), "Taster T2": (.6, .6, .6), "Bild": (.35, .5, .9)}


def n(v):
    """Number the way it is written on the drawing."""
    return ("%.2f" % v).rstrip("0").rstrip(".").replace(".", ",").replace("-", "−")


def pick(*parts, off=(0, 0, 0), only=None, color=True):
    if "Gehaeuse" in parts:  # the letters are printed into the case
        parts += ("Beschriftung",)
    if "Tastenkappen" in parts:
        parts += ("Symbole",)
    return [(b, np.array(off, float), (NAMED.get(b["name"], LIGHT[b["part"]]) if color else None))
            for q in parts for b in BODY[q] if only is None or b["name"].startswith(only)]


class Sheet:
    count, step, total = 0, 0, 0

    def __init__(self, title, sub="", scale=""):
        Sheet.count += 1
        self.no = Sheet.count
        self.fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
        a = self.ax = self.fig.add_axes((0, 0, 1, 1))
        a.set_xlim(0, 297), a.set_ylim(0, 210), a.axis("off")
        a.add_patch(Rectangle((8, 8), 281, 194, fc="none", ec="k", lw=1.1))
        a.plot([8, 289], [21, 21], "k", lw=1.1)
        cells = [(8, "Projekt", "DeskLamp Schaltpult"), (72, "Blatt", title), (172, "Massstab", scale or "–"),
                 (200, "Masse in mm", "ohne Angabe ±0,2"), (237, "Datum", DATE), (264, "Blatt-Nr.", None)]
        for x, small, big in cells:
            a.plot([x, x], [8, 21], "k", lw=.6)
            self.text(x + 1.5, 18.2, small, 5.5, color=GREY)
            self.text(x + 1.5, 12.2, big if big else "%d / %d" % (self.no, Sheet.total), 8.5, weight="bold")
        self.text(13, 194.5, title, 15, weight="bold")
        if sub:
            self.text(13, 188.6, sub, 8.5, color=GREY)

    def text(self, x, y, s, size=8, **k):
        k = {"va": "center", "ha": "left", **k}
        return self.ax.text(x, y, s, fontsize=size, **k)

    def para(self, x, y, w, s, size=8, lead=1.32, **k):
        """Wrapped text, y is the top. Returns the next free y."""
        line = size * .3528 * lead
        for part in s.split("\n"):
            for q in textwrap.wrap(part, max(8, int(w / (size * .3528 * .56)))) or [""]:
                self.ax.text(x, y, q, fontsize=size, va="top", ha="left", **k)
                y -= line
        return y

    def steps(self, x, y, w, items, size=8):
        """Numbered steps with a box to tick."""
        for head, body in items:
            Sheet.step += 1
            self.ax.add_patch(Rectangle((x, y - 4.2), 4, 4, fc="white", ec="k", lw=.9))
            self.text(x + 6, y - 2.2, "%d" % Sheet.step, size + 2, weight="bold", color=RED)
            q = self.para(x + 14, y - .5, w - 14, head, size, weight="bold")
            y = self.para(x + 14, q - .2, w - 14, body, size) - 2.6
        return y

    def note(self, x, y, w, head, body, color=RED, size=7.5):
        """Framed note, y is the top. Returns the next free y."""
        q = self.para(x + 3, y - 2.5, w - 6, head, size + .5, weight="bold", color=color, zorder=5)
        q = self.para(x + 3, q - .4, w - 6, body, size, zorder=5)
        self.ax.add_patch(Rectangle((x, q - .8), w, y - q + .8, fc="#fff8f2" if color == RED else "#f3f7ff", ec=color, lw=.9, zorder=1))
        return q - 4

    def table(self, x, y, widths, rows, size=7.5, h=5.2, head=True):
        for k, row in enumerate(rows):
            lines = max(str(c).count("\n") + 1 for c in row)
            hh = h + (lines - 1) * size * .45
            if head and k == 0:
                self.ax.add_patch(Rectangle((x, y - hh), sum(widths), hh, fc="#dfe5ee", ec="none"))
            xx = x
            for c, wd in zip(row, widths):
                self.ax.add_patch(Rectangle((xx, y - hh), wd, hh, fc="none", ec="k", lw=.4))
                self.text(xx + 1.2, y - hh / 2, str(c), size, weight="bold" if head and k == 0 else None, linespacing=1.25)
                xx += wd
            y -= hh
        return y

    def view(self, items, look, up, cx, cy, scale, px=.2, lw=.35):
        """Place a view with its middle at cx, cy. Returns a function from model mm to page mm."""
        v = dr.render(items, look, up, px)
        x0, x1, y0, y1 = v["ext"]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        q = lambda x, y: (cx + (x - mx) * scale, cy + (y - my) * scale)
        (a, b), (c, d) = q(x0, y0), q(x1, y1)
        self.ax.imshow(v["img"], extent=(a, c, b, d), origin="lower", interpolation="antialiased", zorder=2, aspect="auto")
        self.ax.add_collection(LineCollection([np.column_stack(q(s[:, 0], s[:, 1])) for s in v["lines"]], colors="k", linewidths=lw, zorder=3))
        self.ax.set_xlim(0, 297), self.ax.set_ylim(0, 210)
        return lambda x, y, z=0: q(*(v["m"] @ np.array([x, y, z], float))[:2])

    # dimensions, all in page mm
    def dim(self, a, b, off, label, size=6.5, vertical=False):
        ax = self.ax
        if vertical:
            x = off
            for q in (a, b):
                ax.plot([q[0], x + (1 if x > q[0] else -1)], [q[1]] * 2, color=BLUE, lw=.35, zorder=6)
            ax.annotate("", (x, a[1]), (x, b[1]), arrowprops=dict(arrowstyle="<|-|>", lw=.5, color=BLUE, mutation_scale=5, shrinkA=0, shrinkB=0), zorder=6)
            if abs(a[1] - b[1]) < 4:
                self.text(x + 1, (a[1] + b[1]) / 2, label, size, color=BLUE, zorder=7)
                return
            self.text(x - .4, (a[1] + b[1]) / 2, label, size, rotation=90, ha="right", color=BLUE, zorder=7, bbox=dict(fc="white", ec="none", pad=.3))
        else:
            y = off
            for q in (a, b):
                ax.plot([q[0]] * 2, [q[1], y + (1 if y > q[1] else -1)], color=BLUE, lw=.35, zorder=6)
            ax.annotate("", (a[0], y), (b[0], y), arrowprops=dict(arrowstyle="<|-|>", lw=.5, color=BLUE, mutation_scale=5, shrinkA=0, shrinkB=0), zorder=6)
            self.text((a[0] + b[0]) / 2, y + .4, label, size, ha="center", va="bottom", color=BLUE, zorder=7, bbox=dict(fc="white", ec="none", pad=.3))

    def call(self, at, to, label, size=6.8, color=BLUE, ha="left"):
        wide = max(map(len, label.split("\n"))) * size * .205
        start = to if ha != "left" or at[0] < to[0] + wide / 2 else (to[0] + wide + 1, to[1])  # never run behind the text
        self.ax.annotate("", at, start, arrowprops=dict(arrowstyle="-|>", lw=.6, color=color, mutation_scale=6, shrinkA=0, shrinkB=0), zorder=8)
        self.text(to[0] + (.8 if ha == "left" else -.8 if ha == "right" else 0), to[1], label, size, ha=ha, color=color, zorder=9,
                  bbox=dict(fc="white", ec="none", pad=.4))

    def ball(self, at, to, label):
        self.ax.plot([at[0], to[0]], [at[1], to[1]], color="k", lw=.6, zorder=8)
        self.ax.add_patch(Circle(at, .6, fc="k", zorder=8))
        self.ax.add_patch(Circle(to, 3.3, fc="white", ec="k", lw=.9, zorder=9))
        self.text(to[0], to[1], label, 8, ha="center", weight="bold", zorder=10)

    def board(self, paint, x, y, wmm, xlim, ylim, rows=None, font=.62):
        """A stripboard drawing, wmm wide on paper, lower left corner at x, y."""
        k = wmm / (xlim[1] - xlim[0])
        h = k * abs(ylim[1] - ylim[0])
        axes = []
        for q in range(rows or 1):
            axes.append(self.fig.add_axes((x / 297, (y + (0 if not rows else (rows - 1 - q) * (h + 7))) / 210, wmm / 297, h / 210)))
        paint(axes if rows else axes[0])
        for a in axes:
            a.set_title("")
            flip = a.get_ylim()[0] > a.get_ylim()[1]
            a.set_xlim(*xlim), a.set_ylim(*(ylim[::-1] if flip else ylim))
            for t in a.texts:
                t.set_fontsize(t.get_fontsize() * font), t.set_clip_on(True)
            for t in list(a.lines) + list(a.patches):
                t.set_linewidth(t.get_linewidth() * font)
        return axes, h, k


ISO = (.45, .75, -.62)


def panel(off=(0, 0, 0)):
    return pick("Gehaeuse", "Tastenkappen", "Display 0.96 Zoll", "Drehknoepfe", "Potis", off=off)


def sheet_overview():
    s = Sheet("Übersicht und Ablauf", "Bedienpult für das Elgato Key Light Air. Steht auf dem Lampenfuss, steuert die unveränderte Lampe über deren WLAN.")
    s.view(panel() + pick("Bodenplatte", "Lampe (Referenz)"), ISO, (0, 0, 1), 95, 105, .60, .3)
    s.text(92, 30, "Fertiges Pult auf dem Lampenfuss (hellgrau: Lampe)", 7.5, ha="center", color=GREY)
    s.text(188, 180, "Reihenfolge", 11, weight="bold")
    rows = [("Blatt", "Arbeit"), ("2", "Material und Werkzeug bereitlegen"), ("3", "Teile drucken, zuerst die Passprobe"),
            ("4 – 6", "Zeichnungen zum Nachmessen"), ("7 – 8", "Hauptplatine sägen, trennen, bestücken"), ("9", "Tasterplatine"),
            ("10", "Schablonen im Massstab 1:1"), ("11", "Kabel anlöten"), ("12", "Prüfen, Probelauf auf dem Tisch"),
            ("13 – 14", "Zusammenbau"), ("15", "Einschalten, Bedienung, Fehlerhilfe")]
    y = s.table(188, 175, (17, 79), rows)
    y = s.note(188, y - 5, 96, "Drucken mit 100 %", "Im Druckdialog «Tatsächliche Grösse» wählen, nicht «An Seite anpassen». Auf Blatt 10 zuerst die Prüfstrecke nachmessen.", BLUE)
    y = s.note(188, y, 96, "Sicherheit", "Beim Löten, Sägen und Messen ist kein USB-Kabel eingesteckt. Lötdampf absaugen, beim Sägen Staubmaske und Schutzbrille tragen. "
               "Die Lampe wird weder geöffnet noch verdrahtet.")
    s.note(188, y, 96, "Stand: Prototyp", "Das Modell ist auf Kollisionen geprüft, aber noch nie gebaut worden. Darum die Passproben und Zwischenprüfungen nicht überspringen.", BLUE)
    return s


def sheet_parts():
    s = Sheet("Stückliste und Explosionsansicht")
    look = (.42, .80, -.30)
    up = {"Drehknoepfe": 52, "Gehaeuse": 14, "Tastenkappen": -58, "Display 0.96 Zoll": -58, "Tasterplatine": -82, "Displayhalter": -78,
          "Hauptplatine mit Pico W": -122, "Bodenplatte": -168}
    it = [q for part, z in up.items() for q in pick(part, off=(0, 0, z))]
    it += [(b, np.array([0, 0, 36. if "Mutter" in b["name"] else -84.]), c) for b, _, c in pick("Potis")]
    f = s.view(it, look, (0, 0, 1), 80, 105, .60, .3)
    for num, at, to in ((1, (92, 40, 34), (146, 158)), (2, (92, 30, -166), (146, 50)), (3, (24, 23, -35), (146, 124)), (4, (22, -12, -66), (146, 97)),
                        (5, (-88, 20, -114), (15, 66)), (6, (32, 20, -70), (146, 111)), (7, (-12, -10, -40), (15, 112)), (8, (-58, -60, -76), (15, 92)),
                        (9, (-60, -60, 78), (15, 172))):
        s.ball(f(*at), to, str(num))
    rows = [("Pos", "Stk", "Teil", "Angaben"),
            ("1", "1", "Gehäuse mit Schrift", "Druck: gehaeuse-mit-schrift.3mf, 2 Farben"), ("2", "1", "Bodenplatte", "Druck: bodenplatte.stl"),
            ("3", "2", "Tastenkappen mit Symbol", "Druck: tasten-mit-symbol.3mf, 2 Farben"), ("4", "1", "Displayhalter", "Druck: displayhalter.stl"),
            ("5", "1", "Hauptplatine", "grosse Streifenplatine, gekürzt auf 82 × 70"),
            ("", "1", "Raspberry Pi Pico W", "mit Stiftleisten, Programm schon aufgespielt"), ("", "2", "Widerstand 10 kΩ", "R1, R2"),
            ("6", "1", "Tasterplatine", "Stück der kleinen Streifenplatine, 7 × 27 Löcher"), ("", "2", "Taster 6 × 6", "5,44 hoch"),
            ("7", "1", "Display 0,96\" I²C", "SSD1306, Adresse 0x3C, 27,17 × 28,5"), ("8", "3", "Potentiometer mit Mutter", "Gewinde 6,75, linear (ideal B10K)"),
            ("9", "3", "Drehknopf", "2 × Ø27 aussen, 1 × Ø22,8 Mitte"),
            ("–", "16", "Schraube M2,5 × 6", "Linsenkopf: 7 Boden, 4 Platine, 3 Taster, 2 Display"), ("–", "4", "Klebefuss Ø10", "mindestens 1,5 hoch"),
            ("–", "17", "Litze ca. 180 lang", "0,14 mm², Farben siehe Blatt 11"), ("–", "5", "Drahtbrücke", "Schaltdraht, isoliert"),
            ("–", "1", "USB-Kabel Micro-B", "Stecker höchstens 12 × 8, dazu Netzteil 5 V")]
    y = s.table(154, 185, (9, 9, 42, 71), rows, 7, 5.1)
    s.text(154, y - 6, "Werkzeug", 10, weight="bold")
    s.para(154, y - 10, 131, "Lötkolben und Lötzinn · Seitenschneider · feine Säge und Feile · Bohrer 2,9 (oder 3,0) · Bohrer 4 bis 5 oder Messer zum Trennen der "
           "Kupferbahnen · Schraubendreher für M2,5 · Schlüssel für die Potimuttern · Multimeter mit Durchgangsprüfer · Messschieber · Klebeband", 7.5)
    return s


def sheet_print():
    s = Sheet("Teile drucken", "Bambu P1S, Düse 0,4, Schicht 0,2. Muster in PLA, danach PETG.")
    up = (0, 0, -1)
    tilt = P["slope"]
    f = s.view(pick("Gehaeuse"), (.45, .75, .62), up, 57, 146, .39, .3)
    s.view(pick("Bodenplatte"), ISO, (0, 0, 1), 150, 146, .39, .3)
    s.view(pick("Tastenkappen", only="Taste Ein"), ISO, (0, 0, 1), 225, 152, 1.3, .1)
    s.view(pick("Displayhalter"), ISO, (0, 0, 1), 262, 152, .8, .1)
    s.call(f(-50, -60, 13), (14, 118), "Mulde: Stützen nötig")
    for x, a, b in ((57, "Gehäuse", "Oberseite nach unten"), (150, "Bodenplatte", "Unterseite nach unten"), (225, "2 Tastenkappen", "Kragen nach unten"), (262, "Displayhalter", "flache Seite nach unten")):
        s.text(x, 112, a, 9, ha="center", weight="bold"), s.text(x, 107.5, b, 7.5, ha="center", color=GREY)
    s.table(13, 101, (32, 47, 34, 30), [("Teil", "Lage im Slicer", "Stützen", "Wände"), ("Tastenkappen", "3MF liegt schon richtig", "keine", "3"),
            ("Displayhalter", "auf die flache Seite legen", "keine", "3"), ("Gehäuse mit Schrift", "3MF liegt schon richtig", "Mulde, USB-Öffnung", "3"),
            ("Bodenplatte", "wie exportiert", "keine", "3")], 7.5)
    s.note(13, 69, 143, "Ausrichten", "Die Oberseite ist um %s° geneigt. Der Displayhalter liegt im STL so, wie er eingebaut ist: im Slicer mit "
           "«Auf Fläche legen» flach aufs Bett bringen. Füllung 20 %%, Rand (Brim) beim Gehäuse und bei der Bodenplatte gegen Verzug." % n(round(np.degrees(tilt), 1)), BLUE)
    s.note(13, 45, 143, "Schrift und Symbole in zweiter Farbe (AMS nötig)", "gehaeuse-mit-schrift.3mf und tasten-mit-symbol.3mf öffnen. Jedes Objekt hat zwei Teile: Dem zweiten («…_2») die zweite "
           "Farbe geben. Dicke %s: beim Gehäuse die Schichten 1 bis 3, bei den Tasten 28 bis 30." % n(P["label_t"]))
    s.steps(163, 101, 121, [
        ("Passprobe drucken: 2 Kappen, 1 Displayhalter", "Dauert kurz. Masse der Kappe prüfen: 18 × 18, Kragen 21 × 21."),
        ("Gehäuse mit Schrift drucken", "In der Vorschau prüfen: Schrift nur in den Schichten 1 bis 3. Stützen nur in Mulde und USB-Öffnung, nicht am Rand. Danach Stützen entfernen und die Schlitze um die Potilöcher frei machen."),
        ("Bodenplatte drucken", "Muss mit Spiel ins Gehäuse fallen. Klemmt sie, die Kante leicht nachfeilen."),
        ("Teile am Druck probieren, noch ohne Löten", "Kappen laufen frei. Display liegt im Rahmen und das Bild sitzt im Fenster. Potigewinde und Haltestift passen in die Löcher. "
         "USB-Stecker geht durch die Öffnung. Gehäuse lässt sich von vorne auf die Stange schieben.")])
    return s


def sheet_case():
    s = Sheet("Pos. 1 Gehäuse", "Längen auf der Oberseite sind entlang der schrägen Fläche ab Vorderkante gemessen.", "1:2")
    k = .5
    f = s.view(pick("Gehaeuse"), (0, 0, -1), (0, 1, 0), 78, 122, k)
    yy = lambda q: -100 + q
    s.text(78, 184, "Ansicht von oben", 8, ha="center", weight="bold")
    s.dim(f(-100, -100), f(100, -100), 63, "200")
    s.dim(f(-100, -100), f(-100, 100), 16, "200", vertical=True)
    s.dim(f(-50, yy(40)), f(0, yy(40)), f(0, yy(23))[1], "50")
    s.dim(f(0, yy(40)), f(50, yy(40)), f(0, yy(23))[1], "50")
    s.dim(f(78, yy(20)), f(78, yy(60)), 134, "40", vertical=True)
    s.dim(f(16.51, yy(0)), f(16.51, yy(P["btn_s"])), 141, n(P["btn_s"]) + " (Mitte Tasten)", vertical=True)
    s.dim(f(12, yy(0)), f(12, yy(P["disp_s"] + P["win_off"])), 148, n(P["disp_s"] + P["win_off"]) + " (Mitte Fenster)", vertical=True)
    s.dim(f(-78, yy(60)), f(78, yy(60)), f(0, yy(72))[1], "156 (Mulde, 3 tief, R12)")
    s.dim(f(-12.12, 100), f(12.12, 100), 176.5, n(P["slot_w"]))
    s.dim(f(12.12, 100), f(0, 100 - P["pole_y"] - P["slot_w"] / 2), f(28, 0)[0], n(P["pole_y"] + P["slot_w"] / 2), vertical=True)
    s.dim(f(-16.51, yy(122)), f(16.51, yy(122)), f(0, yy(107))[1], n(2 * P["btn_dx"]))
    s.call(f(-50, yy(43.5)), (24, 118), "3 × Ø%s\n12 Schlitze %s × 3" % (n(P["pot_hole"]), n(P["lug_w"] + P["lug_gap"])), 6.3)
    s.call(f(44, yy(67)), (100, 125), "Schrift bündig,\n%s dick, 2. Farbe" % n(P["label_t"]), 6.3)
    s.call(f(72, 86), (120, 180), "Fase %s × %s rundum" % (n(P["edge_c"]), n(1.25 * P["edge_c"])), 6.3)
    s.call(f(-81, 81), (22, 180), "R65")
    s.call(f(-12.2, yy(91.6)), (26, 128), "Fenster %s × %s" % (n(P["win_w"]), n(P["win_l"])), 6.3)
    s.call(f(-25.8, yy(124)), (24, 142), "2 × %s × %s" % ((n(P["cap_w"] + 2 * P["cap_gap"]),) * 2), 6.3)
    g = s.view(pick("Gehaeuse"), (0, 0, 1), (0, 1, 0), 222, 122, k)
    s.text(222, 185.5, "Ansicht von unten (seitenverkehrt)", 8, ha="center", weight="bold")
    s.dim(g(88, -48), g(-88, -48), 65, "2 × 88 = 176")
    s.dim(g(71, 71), g(-71, 71), 173.5, "142")
    s.dim(g(P["boss_x4"], 88), g(-P["boss_x4"], 88), 178.5, n(2 * P["boss_x4"]))
    s.dim(g(-88, 0), g(-88, -48), 278, "48", vertical=True)
    s.dim(g(-71, 0), g(-71, 71), 278, "71", vertical=True)
    s.dim(g(0, 0), g(0, -90), g(8, 0)[0], "90", vertical=True)
    s.dim(g(P["boss_x4"], 0), g(P["boss_x4"], 88), g(30, 0)[0], "88", vertical=True)
    s.call(g(0, -90), (236, 72), "7 Schraubdome Ø6, Kernloch Ø2,25 × 8 tief", 6.3)
    s.call(g(-20.5, yy(88)), (243, 118), "2 Dome Display", 6.3)
    s.call(g(-30.48, yy(122)), (243, 136), "3 Dome Tasterplatine", 6.3)
    s.ax.plot([222, 222], [70, 174], color=BLUE, lw=.4, ls=(0, (8, 2, 1, 2)), zorder=5)
    h = s.view(pick("Gehaeuse"), (1, 0, 0), (0, 0, 1), 78, 42, k)
    s.text(78, 55, "Ansicht von links", 8, ha="center", weight="bold")
    s.dim(h(0, -100, 0), h(0, -100, 18), 139, "18", vertical=True)
    s.dim(h(0, 100, 0), h(0, 100, 28), 20, "28", vertical=True)
    s.dim(h(0, -100, 0), h(0, -P["pico_y"], 8), 29, "%s (Mitte USB)" % n(100 - P["pico_y"]))
    s.call(h(0, -P["pico_y"], P["usb_z"]), (100, 52), "USB %s × %s, Mitte %s hoch" % (n(P["usb_w"]), n(P["usb_h"]), n(P["usb_z"])), 6.3)
    s.note(160, 58, 124, "Nach dem Druck nachmessen", "Aussenmass 200 × 200, Höhe 18 vorne und 28 hinten, Schlitz %s, Potilöcher %s, Kernlöcher %s. "
           "Wandstärke rundum 3. Die Kernlöcher nicht aufbohren: Die Schrauben schneiden ihr Gewinde selbst." % (n(P["slot_w"]), n(P["pot_hole"]), n(P["scr_core"])), BLUE)
    return s


def sheet_plate():
    s = Sheet("Pos. 2 Bodenplatte", "Nullpunkt ist die Mitte der Platte, vorne ist unten auf dem Blatt.", "1:2")
    f = s.view(pick("Bodenplatte"), (0, 0, -1), (0, 1, 0), 78, 122, .5)
    s.text(78, 184, "Ansicht von oben (innen)", 8, ha="center", weight="bold")
    a = P["base_w"] / 2 - 3.3
    x1, x2 = -P["mpcb_left"] + P["strip34"] + P["grid"], -P["mpcb_left"] + P["strip34"] + 25 * P["grid"]
    y1, y2 = -P["mpcb_y"] / 2 + 1.5 * P["grid"], -P["mpcb_y"] / 2 + 30.5 * P["grid"]
    s.dim(f(-a, -a), f(a, -a), 64, n(2 * a))
    s.dim(f(-a, -a), f(-a, a), 17, n(2 * a), vertical=True)
    s.dim(f(x1, y2), f(x2, y2), f(0, 52)[1], n(x2 - x1))
    s.dim(f(x1, y1), f(x1, y2), f(x1 - 0, 0)[0] - 4.5, n(y2 - y1), vertical=True)
    s.dim(f(x2, y1), f(0, y1), f(0, y1 - 0)[1] + 5, n(-x2))
    s.dim(f(-50, -72), f(0, -72), f(0, -84)[1], "50"), s.dim(f(0, -72), f(50, -72), f(0, -84)[1], "50")
    s.dim(f(62, -72), f(62, -42), 133, "30", vertical=True)
    s.dim(f(38, -42), f(62, -42), f(0, -36)[1], "24")
    s.dim(f(-15.425, a), f(15.425, a), 177, n(P["slot_w"] + 6.6))
    s.call(f(x2, y2), (84, 142), "4 Abstandshalter Ø6 × 3\nKernloch Ø2,25 × 4,8 tief", 6.3)
    s.call(f(56, -50), (114, 108), "3 Taschen, 1,6 tief", 6.3)
    s.call(f(-79, 79), (24, 181), "R" + n(P["corner_r"] - 3.3))
    g = s.view(pick("Bodenplatte"), (0, 0, 1), (0, 1, 0), 222, 122, .5)
    s.text(222, 184, "Ansicht von unten (aussen)", 8, ha="center", weight="bold")
    s.dim(g(75, -62), g(-75, -62), 64, "150")
    s.dim(g(-75, -62), g(-75, 62), 280, "124", vertical=True)
    s.call(g(75, 62), (190, 150), "4 Mulden Ø10,5 × 1\nfür Klebefüsse", 6.3)
    s.call(g(0, -90), (232, 84), "7 × Ø2,9 durch,\nSenkung Ø5,6 × 2 tief", 6.3)
    h = s.view(pick("Bodenplatte"), (0, 1, 0), (0, 0, 1), 78, 40, .5)
    s.text(78, 50, "Ansicht von vorne", 8, ha="center", weight="bold")
    s.dim(h(a, 0, 0), h(a, 0, 3.2), 134, "3,2", vertical=True)
    s.dim(h(-a, 0, 0), h(x1 - 3, 0, 6.2), 21, "6,2", vertical=True)
    s.note(160, 56, 124, "Nach dem Druck nachmessen", "Lochabstand der Abstandshalter %s × %s: Er muss zu den Bohrungen der Hauptplatine passen (Blatt 7). "
           "Die Schraubenköpfe verschwinden ganz in den Senkungen." % (n(x2 - x1), n(y2 - y1)), BLUE)
    return s


def section(s, key, axes, x, y, scale):
    for b in CAD["bodies"]:
        if key not in b["cut"] or b["name"] == "Bild":
            continue
        col = NAMED.get(b["name"], LIGHT[b["part"]])
        lp = sorted(dr.loops(b["cut"][key], axes), key=lambda q: -np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
        vs, cs = [], []
        for q in lp:
            q = q * scale + (x, y)
            vs.append(q), cs.append([Path.MOVETO] + [Path.LINETO] * (len(q) - 2) + [Path.CLOSEPOLY])
        # opposite directions leave the holes empty
        area = lambda q: np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])
        for i, q in enumerate(vs):
            inside = sum(Path(o).contains_point(q[0] + 1e-6) for j, o in enumerate(vs) if j != i) % 2
            if (area(q) > 0) == bool(inside):
                vs[i] = q[::-1]
        hatch = {"Gehaeuse": "////", "Bodenplatte": "\\\\\\\\", "Lampe (Referenz)": "...."}.get(b["part"])
        clip = Rectangle((x - 104 * scale, y - 9 * scale), 208 * scale, 58 * scale, transform=s.ax.transData)
        p = PathPatch(Path(np.vstack(vs), np.concatenate(cs)), fc=col, ec="k", lw=.45, hatch=hatch, zorder=4)
        s.ax.add_patch(p)
        p.set_clip_path(clip)
    return lambda u, v: (x + u * scale, y + v * scale)


def sheet_sections():
    plt.rcParams["hatch.linewidth"] = .25
    s = Sheet("Schnitte durch das fertige Pult", "Zeigt, wo jedes Teil sitzt und wie viel Platz bleibt.", "1:1,25")
    k = .8
    f = section(s, "A", (1, 2), 100, 147, k)
    s.text(13, 181, "Schnitt A: durch Poti Helligkeit und Hauptplatine (vorne ist links)", 8.5, weight="bold")
    s.dim(f(-100, 0), f(-100, 18), 16, "18", vertical=True), s.dim(f(100, 0), f(100, 28), 187, "28", vertical=True)
    s.call(f(-60, 2.6), (76, 135), "1,7 Luft unter dem Poti", 6.8)
    s.call(f(-10, 11), (104, 173.5), "Pico, direkt eingelötet", 6.8)
    s.call(f(15, 5), (132, 135), "3 Abstand für die Lötseite", 6.8)
    f = section(s, "B", (1, 2), 100, 94, k)
    s.text(13, 128, "Schnitt B: durch die Mitte, mit Display, Tasterplatine und Stange", 8.5, weight="bold")
    s.call(f(-12, 17), (74, 121), "Display im Rahmen", 6.8), s.call(f(-14, 11), (78, 82), "Displayhalter", 6.8)
    s.call(f(23, 13), (124, 82), "Tasterplatine", 6.8), s.call(f(41, 18), (112, 121), "Schlitzwand", 6.8)
    f = section(s, "C", (0, 2), 100, 41, k)
    s.text(13, 75, "Schnitt C: durch Pico und USB, von vorne gesehen (links ist links)", 8.5, weight="bold")
    s.call(f(-99, 12), (18, 68), "USB-Öffnung", 6.8), s.call(f(-70, 11), (48, 29), "Pico W", 6.8), s.call(f(4, 18), (110, 68), "Display", 6.8)
    s.dim(f(-95.8, 13), f(-100, 13), 28, "4,2")
    y = s.table(200, 181, (58, 26), [("Luft im Modell", "mm"), ("Poti zu Bodenplatte", "1,7"), ("Pico zu Gehäuse", "2,5"), ("USB-Buchse zu Wand innen", "3,0 (seitlich)"),
                ("Tasterplatine zu Hauptplatine", "4,1"), ("Displayhalter zu Hauptplatine", "5,3"), ("Stange zu Schlitz", "0,75"), ("Kappe zu Ausschnitt", "0,3"), ("Kappe zu Taster", "0,2")], 7)
    y = s.note(200, y - 6, 84, "Kabelwege", "Kabel hinten und rechts im freien Raum verlegen. Nichts unter die Potis, unter die Tasterplatine oder über den Pico klemmen.")
    s.note(200, y, 84, "Lötseite", "Unter der Hauptplatine sind 3 mm Platz. Alle Beine auf höchstens 2,5 mm kürzen.")
    return s


def sheet_cuts():
    s = Sheet("Hauptplatine: sägen, bohren, trennen", "Ansicht auf die KUPFERSEITE, Bahn 3 oben. Schwarze Ringe: Pico, grüne Ringe: übrige Lötstellen.", "ca. 1,3:1")
    s.board(sb.paint_copper, 12, 45, 160, (-4.2, 43.4), (.3, 36.4), font=.66)
    s.steps(180, 184, 105, [
        ("Zuschnitt und Löcher anzeichnen", "Auf der Kupferseite mit Filzstift: Sägelinien zwischen Spalte 10 und 11 und zwischen Bahn 7 und 8. Die Schablone auf Blatt 10 hilft."),
        ("4 Löcher bohren, Ø2,9", "Mittelpunkte in den Rasterlöchern (Bahn, Spalte): (33,12), (33,41), (9,12), (9,41)."),
        ("Platine zusägen", "Übrig bleiben die Bahnen 8 bis 34 und die Spalten 11 bis 42, das sind 82 × 70. Kanten glatt feilen."),
        ("26 Kupferbahnen trennen", "Kreuze in der Zeichnung. Mit einem Bohrer von Hand in das Loch drehen, bis rundum kein Kupfer mehr steht:\n"
         "Rot: Spalte 22, Bahnen 15 bis 34 (20 Stück)\nBlau: Spalte 17, Bahnen 20, 27, 29, 30\nViolett: Spalte 27, Bahnen 33, 34"),
        ("Jede Trennung prüfen", "Durchgangsprüfer links und rechts neben jedem Kreuz auf derselben Bahn: Es darf nie piepsen. Auch benachbarte Bahnen dürfen keine Verbindung haben. Kupferspäne wegbürsten.")])
    s.note(180, 58, 105, "Achtung, seitenrichtig", "Beide Platinenseiten sind so gezeichnet, dass Spalte 1 links ist. Beim Umdrehen auf die Bestückungsseite liegt Bahn 34 oben. "
           "Massgebend sind immer die aufgedruckten Nummern.")
    return s


def sheet_board():
    s = Sheet("Hauptplatine: bestücken", "Ansicht auf die BESTÜCKUNGSSEITE, Bahn 34 oben. Gelötet wird auf der Rückseite.", "ca. 1,3:1")
    s.board(sb.paint_parts, 12, 45, 160, (-4.2, 43.4), (.3, 36.4), font=.66)
    y = s.table(180, 184, (12, 30, 30, 33), [("Brücke", "von (Bahn, Spalte)", "nach", "Netz")]
                + [(k, "(%d, %d)" % a, "(%d, %d)" % b, t) for k, (a, b, t) in sb.LINKS.items()], 6.6, 4.9)
    y = s.table(180, y - 2, (12, 30, 30, 33), [("R", "von (Bahn, Spalte)", "nach", "Wert")]
                + [(k, "(%d, %d)" % a, "(%d, %d)" % b, "10 kΩ") for k, (a, b) in sb.RESISTORS.items()], 6.6, 4.9)
    y = s.steps(180, y - 4, 105, [
        ("5 Drahtbrücken D1 bis D5 einlöten", "Isolierten Draht flach auf die Platine legen."),
        ("Widerstände R1 und R2 einlöten", "Liegend, die Richtung ist egal."),
        ("Prüfen nach Tabelle auf Blatt 12, Teil A", "Jetzt, solange der Pico noch nicht drin ist."),
        ("Pico W einlöten, ohne Sockel", "USB zeigt zur Kante bei Bahn 34. Pin 1 (GP0) kommt in (34,19), Pin 40 (VBUS) in (34,26). Erst zwei Ecken löten, Lage prüfen, dann den Rest."),
        ("Alle Beine auf 2,5 mm kürzen", "Darunter sind im Gehäuse nur 3 mm Platz.")])
    s.note(180, y, 105, "Vor dem Einlöten", "Der Pico lässt sich danach kaum mehr entfernen. Er muss am Steckbrett mit dem Bedienprogramm noch funktionieren.")
    return s


def sheet_buttons():
    s = Sheet("Pos. 6 Tasterplatine", "Stück der kleinen Streifenplatine, 7 Bahnen × 27 Löcher, 68,6 × 17,8. Nummern selbst abzählen.", "ca. 2:1")
    s.board(sb.paint_buttons, 14, 62, 150, (-.8, 28.2), (0, 8.6), rows=2, font=.78)
    s.text(14, 162, "KUPFERSEITE: 8 Trennungen (rot), 3 Löcher Ø2,9", 8.5, weight="bold"), s.text(14, 111.5 + .5, "BESTÜCKUNGSSEITE (Bahn 7 zeigt im Gehäuse nach hinten zur Stange)", 8.5, weight="bold")
    s.note(14, 55, 150, "Einbaulage", "Bestückungsseite zeigt nach oben zu den Kappen. T1 (Ein/Aus) sitzt links, T2 (Speicher) rechts, von oben gesehen. "
           "Die Schraubenköpfe liegen auf der Kupferseite, darum sind die Bahnen 3 und 5 rund um die Löcher getrennt.", BLUE)
    s.steps(175, 184, 110, [
        ("Stück mit 7 × 27 Löchern zusägen", "Sägelinie jeweils durch die nächste Lochreihe, dann bis knapp vor das Mass 68,6 × 17,8 feilen."),
        ("3 Löcher Ø2,9 bohren", "Bahn 4, Spalten 2, 14 und 26."),
        ("8 Bahnen trennen", "Bahnen 3 und 5, je in den Spalten 4, 12, 16 und 24. Mit dem Durchgangsprüfer kontrollieren."),
        ("Taster einlöten", "T1 in die Spalten 6 und 9, T2 in die Spalten 19 und 22, Beine in den Bahnen 3 und 5. Die Taster müssen ganz und gerade aufliegen, sonst klemmen die Kappen."),
        ("Taster prüfen", "Zwischen Bahn 3 und Bahn 5 beim Taster: losgelassen keine Verbindung, gedrückt Durchgang. Piepst es dauernd, ist der Taster um 90° verdreht."),
        ("Lötstellen kürzen", "Höchstens 2 mm auf der Kupferseite.")])
    return s


def sheet_templates():
    s = Sheet("Schablonen 1:1 für beide Platinen", "Nur gültig, wenn die Prüfstrecke genau 100 mm lang ist. Ausschneiden und auf die KUPFERSEITE kleben.", "1:1")
    g = P["grid"]
    a = s.ax

    def cross(x, y, r):
        a.plot([x - r, x + r], [y, y], "k", lw=.4), a.plot([x, x], [y - r, y + r], "k", lw=.4)

    # main board, copper side: strip 34 at the bottom, column 11 left
    ox, oy = 36, 74
    X, Y = lambda c: ox + (c - 10.5) * g, lambda q: oy + (34 - q) * g
    x0, x1, y0, y1 = X(10.5), X(42.5) + .7, Y(34) - P["strip34"], Y(7.5)
    a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="k", lw=.8))
    for q in range(8, 35):
        for c in range(11, 43):
            a.add_patch(Circle((X(c), Y(q)), .35, fc="none", ec="#999", lw=.25))
        s.text(x0 - 1.5, Y(q), str(q), 5, ha="right", weight="bold" if q % 5 == 0 else None)
    for c in range(11, 43):
        s.text(X(c), y1 + 2, str(c), 4.6, ha="center", rotation=90, va="bottom")
    for q, c in sb.CUTS:
        a.plot([X(c) - .9, X(c) + .9], [Y(q) - .9, Y(q) + .9], color=RED, lw=.8), a.plot([X(c) - .9, X(c) + .9], [Y(q) + .9, Y(q) - .9], color=RED, lw=.8)
    for q, c in sb.SCREWS:
        a.add_patch(Circle((X(c), Y(q)), 1.45, fc="none", ec=BLUE, lw=.8)), cross(X(c), Y(q), 2.4)
    s.text((x0 + x1) / 2, y1 + 12, "Hauptplatine, Kupferseite (Bahn 8 oben)", 8.5, ha="center", weight="bold")
    s.text((x0 + x1) / 2, y0 - 3, "Kante bei Bahn 34 = Originalkante, USB-Seite", 6.5, ha="center", color=GREY)
    # button board, copper side: strip 1 on top
    bx, by = 168, 128
    U, V = lambda c: bx + (c - .5) * g, lambda q: by + (7.5 - q) * g
    a.add_patch(Rectangle((bx, by), 27 * g, 7 * g, fc="none", ec="k", lw=.8))
    for q in sb.B_STRIPS:
        for c in sb.B_COLUMNS:
            a.add_patch(Circle((U(c), V(q)), .35, fc="none", ec="#999", lw=.25))
        s.text(bx - 1.5, V(q), str(q), 5, ha="right")
    for c in sb.B_COLUMNS:
        s.text(U(c), by + 7 * g + 1, str(c), 4.6, ha="center", rotation=90, va="bottom")
    for q, c in sb.B_CUTS:
        a.plot([U(c) - .9, U(c) + .9], [V(q) - .9, V(q) + .9], color=RED, lw=.8), a.plot([U(c) - .9, U(c) + .9], [V(q) + .9, V(q) - .9], color=RED, lw=.8)
    for q, c in sb.B_SCREWS:
        a.add_patch(Circle((U(c), V(q)), 1.45, fc="none", ec=BLUE, lw=.8)), cross(U(c), V(q), 2.4)
    s.text(bx + 13.5 * g, by + 7 * g + 9, "Tasterplatine, Kupferseite (Bahn 1 oben)", 8.5, ha="center", weight="bold")
    # ruler
    a.plot([36, 136], [40, 40], "k", lw=1)
    for k in range(101):
        a.plot([36 + k] * 2, [40, 40 + (4 if k % 10 == 0 else 2.6 if k % 5 == 0 else 1.6)], "k", lw=.5)
        if k % 10 == 0:
            s.text(36 + k, 46, str(k), 6, ha="center")
    s.text(36, 35, "Prüfstrecke: muss auf dem Ausdruck genau 100 mm messen", 8, weight="bold")
    a.add_patch(Circle((174, 106), 1.45, fc="none", ec=BLUE, lw=.8)), cross(174, 106, 2.4), s.text(180, 106, "Loch Ø2,9 bohren", 7.5)
    a.plot([173, 175], [99, 101], color=RED, lw=.9), a.plot([173, 175], [101, 99], color=RED, lw=.9), s.text(180, 100, "Kupferbahn trennen", 7.5)
    a.plot([171, 177], [94, 94], "k", lw=.8), s.text(180, 94, "Sägekante", 7.5)
    s.note(166, 84, 119, "Vor dem Kleben", "Schablone gegen das Licht auf die Platine legen: Jeder Kreis muss auf einem Loch liegen. Passt es am anderen Ende nicht mehr, wurde nicht mit 100 % gedruckt.")
    return s


def sheet_wires():
    s = Sheet("Verdrahtung", "17 Litzen, je ca. 180 lang. Punkte als (Bahn, Spalte) auf der Hauptplatine (HP) und der Tasterplatine (TP).")
    c = {"GND": ("blau", sb.COL["GND"]), "3V3": ("rot", sb.COL["3V3"]), "SDA": ("grün", sb.COL["SDA"]), "SCL": ("gelb", sb.COL["SCL"]), "sig": ("orange", sb.COL["sig"])}
    rows = []
    for k, net in (("GND", "GND"), ("VIN", "3V3"), ("SCL", "SCL"), ("SDA", "SDA")):
        rows.append(("HP (%d, %d)" % sb.DISPLAY[k], "Display " + k, net))
    for t in ("T1", "T2"):
        for leg, net in (("sig", "sig"), ("gnd", "GND")):
            rows.append(("HP (%d, %d)" % sb.BUTTONS[t][leg], "TP (%d, %d)  %s" % (sb.B_WIRES[t][leg] + ("Ein/Aus" if t == "T1" else "Speicher",)), net))
    for t, name in (("P1", "Helligkeit"), ("P2", "Farbe"), ("P3", "Fade")):
        for leg, net, lug in (("-", "GND", "rechts (−)"), ("W", "sig", "Mitte"), ("+", "3V3", "links (+)")):
            rows.append(("HP (%d, %d)" % sb.POTS[t][leg], "%s %s, %s" % (t, name, lug), net))
    assert len(rows) == 17
    y, h = 182, 6.6
    widths = (8, 27, 52, 21, 12)
    s.table(13, y, widths, [("Nr", "von", "nach", "Farbe", "fertig")], 7.5, h)
    for i, (a, b, net) in enumerate(rows):
        yy = y - h * (i + 1)
        s.table(13, yy, widths, [(str(i + 1), a, b, "", "")], 7.5, h, head=False)
        s.ax.plot([102, 107], [yy - h / 2] * 2, color=c[net][1], lw=3.2, solid_capstyle="butt"), s.text(109, yy - h / 2, c[net][0], 7)
        s.ax.add_patch(Rectangle((125, yy - h / 2 - 1.6), 3.2, 3.2, fc="white", ec="k", lw=.7))
    s.text(13, 58, "Farben sind ein Vorschlag. Wichtig ist nur, dass jeder Punkt stimmt.", 7, color=GREY)
    # pot from behind
    a = s.ax
    cx, cy = 172, 146
    s.text(172, 178, "Poti von HINTEN", 9, ha="center", weight="bold"), s.text(172, 173.5, "(Lötseite, Lötfahnen nach unten)", 7, ha="center", color=GREY)
    a.add_patch(Circle((cx, cy), 15, fc="#e6e6e6", ec="k", lw=1)), a.add_patch(Circle((cx, cy), 3, fc="#bbb", ec="k", lw=.7))
    for dx, lab, col in ((-9, "links\n+ 3,3 V", c["3V3"][1]), (0, "Mitte\nSchleifer", c["sig"][1]), (9, "rechts\n− GND", c["GND"][1])):
        a.add_patch(Rectangle((cx + dx - 1.6, cy - 24), 3.2, 14, fc="#d9b36a", ec="k", lw=.7, zorder=4))
        a.plot([cx + dx] * 2, [cy - 23, cy - 29], color=col, lw=3, zorder=5)
        s.text(cx + dx * 1.5, cy - 34, lab, 7, ha="center", color=col, weight="bold")
    # display from the front
    s.text(243, 178, "Display von VORNE", 9, ha="center", weight="bold")
    a.add_patch(Rectangle((224, 126), 38, 40, fc="#dbe5f7", ec="k", lw=1)), a.add_patch(Rectangle((225, 134), 36, 21, fc="#333", ec="k"))
    for i, (k, net) in enumerate((("GND", "GND"), ("VIN", "3V3"), ("SCL", "SCL"), ("SDA", "SDA"))):
        x = 235.4 + i * 5.1
        a.add_patch(Circle((x, 163), 1.3, fc=c[net][1], ec="k", lw=.7)), s.text(x, 158.6, k, 5.2, ha="center", weight="bold")
    s.text(243, 121, "Reihenfolge am eigenen Display ablesen!", 7, ha="center", color=RED, weight="bold")
    y = s.steps(140, 101, 145, [
        ("17 Litzen an die Hauptplatine löten", "Von der Bestückungsseite einstecken, hinten löten, kürzen. Jede Litze mit ihrer Nummer beschriften (Klebeband)."),
        ("Litzen 1 bis 4 ans Display löten", "Direkt an die Stifte auf der Rückseite. Steckhülsen sind zu lang für das Gehäuse. Vorne dürfen die Lötstellen höchstens 2,5 mm vorstehen."),
        ("Litzen 5 bis 8 an die Tasterplatine löten", "Von der Kupferseite her anlöten, damit unter den Kappen nichts im Weg ist."),
        ("Litzen 9 bis 17 an die Potis löten", "Lötstellen flach halten: Unter den Potis bleiben nur 1,7 mm. Litzen seitlich wegführen.")])
    s.note(13, 52, 118, "Dreht ein Regler falsch herum?", "Dann bei diesem Poti die beiden äusseren Litzen (+ und −) tauschen. Die Mitte bleibt.", BLUE)
    return s


def joined(a, b, pico):
    """Do the cuts and links connect two holes, before or after the Pico is in place?"""
    up = {}

    def find(h):
        while up.setdefault(h, h) != h:
            h = up[h]
        return h

    for q in sb.STRIPS:
        for k in list(sb.COLUMNS)[:-1]:
            if (q, k) not in sb.CUTS and (q, k + 1) not in sb.CUTS:
                up[find((q, k))] = find((q, k + 1))
    for p, q, _ in sb.LINKS.values():
        up[find(p)] = find(q)
    return find(a) == find(b)


def sheet_tests():
    s = Sheet("Prüfen und Probelauf", "Alle Messungen ohne USB-Kabel. Punkte als (Bahn, Spalte) auf der Lötseite der Hauptplatine.")
    yes = [((30, 26), (29, 14), "3,3 V bis Display VIN"), ((30, 26), (11, 20), "3,3 V bis Bahn 11"), ((32, 19), (30, 14), "GND bis Display GND"), ((29, 19), (27, 14), "SDA"),
           ((28, 19), (28, 14), "SCL"), ((16, 19), (20, 13), "Taster 1"), ((15, 19), (15, 13), "Taster 2")]
    ohm = [((16, 19), (11, 20), "R1"), ((15, 19), (11, 20), "R2")]
    no = [((30, 26), (32, 26), "3,3 V gegen GND"), ((30, 26), (31, 26), "Nachbarbahnen"), ((30, 14), (29, 14), "Display GND gegen VIN"), ((29, 14), (28, 14), "VIN gegen SCL"),
          ((28, 14), (27, 14), "SCL gegen SDA"), ((33, 26), (33, 28), "Trennung VSYS"), ((34, 26), (34, 28), "Trennung VBUS"), ((25, 26), (26, 26), "Schleifer 1 gegen 2")]
    for a, b, _ in yes:
        assert joined(a, b, False), (a, b)
    for a, b, _ in ohm + no:
        assert not joined(a, b, False), (a, b)
    q = lambda h: "(%d, %d)" % h
    s.text(13, 182, "Teil A: vor dem Einlöten des Pico, ohne Kabel", 10, weight="bold")
    rows = [("Punkt 1", "Punkt 2", "Prüft", "Soll", "ok")]
    rows += [(q(a), q(b), t, "Durchgang", "") for a, b, t in yes] + [(q(a), q(b), t, "ca. 10 kΩ", "") for a, b, t in ohm] + [(q(a), q(b), t, "keine Verbindung", "") for a, b, t in no]
    y = s.table(13, 178, (19, 19, 45, 32, 10), rows, 7.2, 5)
    s.para(13, y - 2.5, 125, "Stimmt eine Zeile nicht: Lötbrücken, vergessene Trennungen und Drahtbrücken auf Blatt 7 und 8 suchen. Erst weiterbauen, wenn alles stimmt.", 7.5)
    s.text(148, 182, "Teil B: fertig verdrahtet, vor dem ersten Einstecken", 10, weight="bold")
    y = s.steps(148, 176, 137, [
        ("Widerstand 3,3 V gegen GND messen", "Punkte (30, 28) und (32, 28), Messbereich 20 kΩ, kein USB. Erwartet: bei drei Potis mit 10 kΩ höchstens etwa 3,3 kΩ, mit Pico auch weniger. "
         "ABBRUCH unter 100 Ω: Kurzschluss suchen, nicht einstecken. Dreht man an den Potis, darf der Wert nicht gegen 0 gehen."),
        ("Potis einzeln messen", "Schleifer gegen GND: (25,28), (26,28) und (28,28) jeweils gegen (32,28). Der Wert ändert sich beim Drehen ohne Sprünge und geht an einem Anschlag gegen 0."),
        ("Teile auf dem Tisch auslegen", "Auf nicht leitender Unterlage, nichts berührt sich. Display und Taster frei legen."),
        ("USB einstecken", "Nur den Pico versorgen (USB-Netzteil 5 V oder PC). Das Display zeigt innert Sekunden «Suche Lampe». "
         "ABBRUCH bei Geruch, warmen Teilen oder dunklem Display: sofort ausstecken."),
        ("Mit der Lampe testen", "Lampe einschalten. Nach dem Verbinden steht «Licht ein» oder «Licht aus» auf dem Display. Alle Regler und beide Taster nach Blatt 15 durchgehen."),
        ("USB ausstecken", "Erst jetzt wird eingebaut.")])
    s.note(148, y, 137, "Nicht verwechseln", "VBUS (34,26) und VSYS (33,26) führen etwa 5 V. Potis, Display und Taster dürfen nur an 3,3 V (Bahn 30 rechts, Bahn 11).")
    return s


def under(*extra):
    return pick("Gehaeuse") + [q for e in extra for q in e]


def sheet_lid():
    s = Sheet("Zusammenbau 1: Deckel bestücken", "Gehäuse mit der Oberseite nach unten auf ein weiches Tuch legen. Die Bilder zeigen den Blick von unten: Vorne ist oben, links bleibt links.")
    look, up = (0, .28, 1), (0, -1, 0)
    bt = pick("Tastenkappen", "Tasterplatine") + pick("Schrauben M2.5x6", only="M2.5x6 Taster")
    di = pick("Display 0.96 Zoll", "Displayhalter") + pick("Schrauben M2.5x6", only="M2.5x6 Display")
    po = pick("Potis")
    done = lambda q: [(b, o, (.93, .93, .93)) for b, o, _ in q]
    f = s.view(under(bt), look, up, 56, 134, .42, .3)
    s.call(f(-30.5, 22, 10), (18, 100), "3 × M2,5 × 6"), s.call(f(-16.5, 28, 17), (62, 92), "Kappen")
    f = s.view(under(done(bt), di), look, up, 148.5, 134, .42, .3)
    s.call(f(-20.5, -12, 10), (106, 104), "2 × M2,5 × 6"), s.call(f(0, 3, 14), (150, 92), "Stiftleiste nach hinten")
    f = s.view(under(done(bt + di), po), look, up, 241, 134, .42, .3)
    s.call(f(50, -47, 5), (208, 97), "Lötfahnen nach hinten"), s.call(f(-50, -60, 4), (262, 184), "Poti P1", ha="center")
    for x, t in ((56, "Bild 1: Kappen und Taster"), (148.5, "Bild 2: Display"), (241, "Bild 3: Potis")):
        s.text(x, 86, t, 9, ha="center", weight="bold")
    s.steps(13, 80, 87, [
        ("Kappen einlegen", "Von innen in die Ausschnitte. Ein/Aus (Kreis) links, Speicher (Fähnchen) rechts, von oben gesehen. Symbole stehen richtig, wenn man von vorne schaut."),
        ("Tasterplatine anschrauben", "Taster zu den Kappen, Bahn 7 nach hinten. Schrauben nur handfest. Beide Tasten müssen fühlbar klicken und zurückfedern.")], 7.6)
    s.steps(105, 80, 87, [
        ("Display einlegen", "Schutzfolie abziehen. Glas nach unten, Stiftleiste nach hinten. Es muss flach im Rahmen liegen."),
        ("Displayhalter anschrauben", "Die zwei Stege drücken links und rechts auf die Platine, nicht auf Bauteile. Handfest, Glas kann brechen. Von oben prüfen, ob das Bild im Fenster sitzt.")], 7.6)
    s.steps(197, 80, 87, [
        ("Potis einsetzen", "P1 Helligkeit links, P2 Farbe Mitte, P3 Fade rechts, von oben gesehen. Haltestift in einen der vier Schlitze. Lötfahnen nach hinten, nur dort sind die Taschen lang genug."),
        ("Muttern und Knöpfe montieren", "Muttern von oben anziehen. Potis in Mittelstellung drehen, Knöpfe mit dem Strich nach hinten aufstecken: Ø27 aussen, Ø22,8 Mitte.")], 7.6)
    return s


def sheet_base():
    s = Sheet("Zusammenbau 2: Boden, schliessen, aufsetzen")
    f = s.view(pick("Bodenplatte", "Hauptplatine mit Pico W") + pick("Schrauben M2.5x6", only="M2.5x6 Platine"), ISO, (0, 0, 1), 55, 145, .38, .3)
    s.call(f(-29, -37, 9), (70, 113), "4 × M2,5 × 6"), s.call(f(-94, -10.5, 13), (14, 158), "USB nach links")
    s.text(57, 100, "Bild 4: Hauptplatine auf der Bodenplatte", 9, ha="center", weight="bold")
    down = lambda q, z: [(b, o + (0, 0, z), c) for b, o, c in q]
    f = s.view(pick("Gehaeuse", "Potis", "Tasterplatine", "Displayhalter", "Display 0.96 Zoll") + down(pick("Bodenplatte"), -45) + down(pick("Schrauben M2.5x6", only="M2.5x6 Boden"), -62),
               (.45, .75, .62), (0, 0, -1), 149, 145, .37, .3)
    s.call(f(-P["boss_x4"], 88, -62), (178, 184), "7 × M2,5 × 6")
    s.text(150, 100, "Bild 5: Bodenplatte einlegen und schrauben", 9, ha="center", weight="bold")
    s.view(down(panel() + pick("Bodenplatte"), 0) + pick("Lampe (Referenz)", off=(0, 95, 0)), (.55, .62, -.5), (0, 0, 1), 241, 146, .275, .35)
    s.ax.annotate("", (222, 126), (212, 117), arrowprops=dict(arrowstyle="-|>", lw=2.2, color=RED), zorder=9)
    s.text(243, 100, "Bild 6: von vorne auf den Fuss schieben", 9, ha="center", weight="bold")
    s.steps(13, 93, 87, [
        ("Hauptplatine anschrauben", "USB zur linken Kante, Spalte 42 nach hinten. Lötseite liegt frei, kein Bein berührt die Bodenplatte."),
        ("Kabel ordnen", "In den freien Raum hinten und rechts legen, mit Klebeband sichern. Taschen der Potis, Antenne des Pico und die 7 Schraubdome frei lassen.")], 7.8)
    s.steps(105, 93, 87, [
        ("Bodenplatte einlegen", "Gehäuse liegt noch auf der Oberseite. Die Platte muss ohne Druck einsinken. Klemmt es, liegt ein Kabel im Weg."),
        ("Nochmals kurz testen", "Vor dem Schrauben USB einstecken: Display, Regler und Tasten gehen. Wieder ausstecken."),
        ("7 Schrauben eindrehen", "Alle ansetzen, dann über Kreuz handfest anziehen. Nicht überdrehen, das Gewinde ist nur Kunststoff.")], 7.8)
    s.steps(197, 93, 87, [
        ("4 Klebefüsse aufkleben", "In die runden Mulden der Unterseite."),
        ("Pult auf den Lampenfuss schieben", "Von vorne, die Stange gleitet in den Schlitz. Lampenkabel nicht einklemmen."),
        ("USB-Kabel links einstecken", "Kabel so legen, dass es nicht am Pult zieht.")], 7.8)
    return s


def sheet_use():
    s = Sheet("Einschalten, Bedienung, Fehlerhilfe")
    y = s.steps(13, 184, 128, [
        ("Lampe einschalten, dann das Pult", "Die Lampe muss ihr eigenes WLAN offen haben («Elgato Key Light Air …»). Ist sie in einem Heimnetz angemeldet, findet das Pult sie nicht."),
        ("Schlussprüfung", "Jede Zeile der Tabelle ausprobieren und abhaken.")])
    y = s.table(13, y, (39, 77, 12), [("Bedienung", "Wirkung", "ok"), ("Regler links", "Helligkeit 3 bis 100 %", ""), ("Regler Mitte", "Farbe: links warm 2900 K, rechts kalt 7000 K", ""),
                ("Regler rechts", "Überblendzeit 0 bis 5 s", ""), ("Taste Ein/Aus", "Lampe ein oder aus, mit Überblenden", ""), ("Speicher, 1 s halten", "aktuelle Einstellung speichern («Gespeichert»)", ""),
                ("Speicher, kurz", "gespeicherte Einstellung abrufen («Abgerufen»)", ""), ("Pult aus- und einstecken", "Lampe ändert sich nicht, Speicher bleibt", "")], 7.5, 5.6)
    y = s.note(13, y - 5, 128, "Gut zu wissen", "Ein Regler übernimmt erst, wenn man ihn dreht. Das Pult ändert die Lampe beim Verbinden nie von selbst.", BLUE)
    s.text(13, y - 3, "Notizen", 10, weight="bold")
    for k in range(int((y - 10 - 26) // 8)):
        s.ax.plot([13, 141], [y - 14 - 8 * k] * 2, color="#aaa", lw=.5)
    s.text(150, 182, "Fehlerhilfe (zuerst USB ausstecken)", 10, weight="bold")
    s.table(150, 178, (42, 93), [("Was", "Mögliche Ursache und Abhilfe"),
            ("Display bleibt dunkel", "VIN und GND am Display prüfen (Litzen 1, 2). SDA und SCL vertauscht?\n(Litzen 3, 4). Anderes USB-Kabel oder Netzteil versuchen."),
            ("«Keine Lampe»", "Lampe aus, zu weit weg oder in einem Heimnetz angemeldet."),
            ("«Mehrere Lampen»", "Mehr als ein Key Light Air in Reichweite. Das Pult verbindet absichtlich\nnicht, damit es keine fremde Lampe steuert."),
            ("Regler ohne Wirkung", "Mittlere Litze (Schleifer) oder + und − des Potis prüfen."),
            ("Regler läuft verkehrt", "Die beiden äusseren Litzen dieses Potis tauschen."),
            ("Wert springt", "Kalte Lötstelle an einem Poti oder GND lose. Nachlöten."),
            ("Taste ohne Wirkung", "Litzen 5 bis 8, Trennungen der Tasterplatine, Widerstände R1 und R2."),
            ("Taste dauernd gedrückt", "Kappe klemmt oder Taster verdreht. Schrauben der Tasterplatine lösen:\nGeht es dann, eine dünne Scheibe unterlegen."),
            ("Taste ohne Klick", "Taster sitzt schräg oder ist nicht ganz eingesteckt."),
            ("Pult wackelt", "Klebefüsse prüfen, sie müssen über die Unterseite vorstehen."),
            ("Bodenplatte sitzt nicht", "Kabel eingeklemmt oder Lötbeine zu lang (höchstens 2,5 mm).")], 7, 6)
    s.note(150, 62, 135, "Programm neu aufspielen", "Eine neue Fassung des Programms lässt sich über USB übertragen, ohne das Pult zu öffnen: siehe tools/pico-panel/README.md, Abschnitt «Setup», Punkt 3.", BLUE)
    return s


SHEETS = [sheet_overview, sheet_parts, sheet_print, sheet_case, sheet_plate, sheet_sections, sheet_cuts, sheet_board, sheet_buttons,
          sheet_templates, sheet_wires, sheet_tests, sheet_lid, sheet_base, sheet_use]


def main():
    assert not sb.check() + sb.check_buttons()
    Sheet.total = len(SHEETS)
    path = ROOT / "CAD/Bauanleitung.pdf"
    with PdfPages(path, metadata={"Title": "DeskLamp Schaltpult: Bauanleitung", "Author": "", "Creator": "CAD/src/guide.py", "CreationDate": None}) as pdf:
        for make in SHEETS:
            pdf.savefig(make().fig, dpi=250)
            plt.close("all")
    print(path, Sheet.count, "sheets", Sheet.step, "steps", path.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
