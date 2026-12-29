"""Parametric console for the lamp foot, built through the Fusion API.

Run inside Fusion (MCP script or Scripts and Add-Ins). It creates a new, unsaved document.
Axes: X right, Y to the back, Z up; origin in the middle of the lamp foot on its top face.
Top-side features are placed by X and by the distance S from the front edge along the sloped top.
"""
import math

import adsk.core as ac
import adsk.fusion as af

DOC_NAME = "DeskLamp Schaltpult"

# name, expression, unit, comment. "MESSEN" marks values that nobody has measured yet.
PARAMS = [
    ("base_w", "200 mm", "mm", "Breite Lampenfuss (Angabe Nutzer)"),
    ("base_d", "200 mm", "mm", "Tiefe Lampenfuss (Angabe Nutzer)"),
    ("corner_r", "65 mm", "mm", "Eckradius, Angabe 60-70: MESSEN"),
    ("h_front", "18 mm", "mm", "Hoehe vorne"),
    ("h_rear", "28 mm", "mm", "Hoehe hinten"),
    ("slope", "atan((h_rear - h_front) / base_d)", "deg", "Neigung der Oberseite"),
    ("wall", "3 mm", "mm", "Wand und Oberseite"),
    ("edge_c", "2 mm", "mm", "Fase der oberen Kante, druckt ohne Stuetzen"),
    ("label_t", "0.6 mm", "mm", "Dicke der buendigen Schrift und Symbole: 3 Schichten zu 0.2 mm"),
    ("pole_d", "22.75 mm", "mm", "Stange (Angabe Nutzer)"),
    ("pole_clear", "0.75 mm", "mm", "Spiel um die Stange, je Seite"),
    ("pole_y", "46 mm", "mm", "Stangenmitte bis Hinterkante, ca., gemessen vom Nutzer"),
    ("slot_w", "pole_d + 2 * pole_clear", "mm", "Schlitzbreite"),
    ("plate_t", "3.2 mm", "mm", "Bodenplatte"),
    ("plate_gap", "0.3 mm", "mm", "Spiel der Bodenplatte"),
    ("scr_core", "2.25 mm", "mm", "Kernloch M2.5 in Kunststoff (BekantX)"),
    ("scr_free", "2.9 mm", "mm", "Durchgang M2.5 (BekantX)"),
    ("scr_head_d", "5 mm", "mm", "Linsenkopf M2.5"),
    ("scr_head_h", "2 mm", "mm", "Linsenkopf M2.5"),
    ("scr_l", "6 mm", "mm", "Schraube M2.5x6"),
    ("scr_seat", "1.2 mm", "mm", "Material unter dem Kopf im Boden"),
    ("boss_d", "6 mm", "mm", "Schraubdome"),
    ("boss_x1", "88 mm", "mm", "Dome Seite"), ("boss_y1", "48 mm", "mm", "Dome Seite, vor der Mitte"),
    ("boss_x2", "71 mm", "mm", "Dome hinten"), ("boss_y2", "71 mm", "mm", "Dome hinten"),
    ("boss_y3", "90 mm", "mm", "Dom vorne Mitte"),
    ("boss_x4", "slot_w / 2 + wall + boss_d", "mm", "Dome am Schlitz"), ("boss_y4", "88 mm", "mm", "Dome am Schlitz"),
    ("foot_d", "10.5 mm", "mm", "Mulde Klebefuss"), ("foot_t", "1 mm", "mm", "Tiefe Klebefuss"),
    ("foot_x", "75 mm", "mm", "Klebefuesse"), ("foot_y", "62 mm", "mm", "Klebefuesse"),
    # knobs
    ("knob_s", "40 mm", "mm", "Knoepfe ab Vorderkante"), ("knob_dx", "50 mm", "mm", "Abstand der Knoepfe"),
    ("knob_d", "27 mm", "mm", "Knoepfe aussen, gemessen"), ("knob_h", "15 mm", "mm", "Knoepfe aussen, gemessen"),
    ("knob2_d", "22.8 mm", "mm", "Knopf Mitte, gemessen"), ("knob2_h", "12.5 mm", "mm", "Knopf Mitte, gemessen"),
    ("knob_top", "3 mm", "mm", "Knopf: Material ueber der Bohrung, Annahme"),
    ("knob_gap", "0.8 mm", "mm", "Spalt unter den aeusseren Knoepfen, folgt aus knob_top"),
    ("knob2_gap", "knob_gap + knob_h - knob2_h", "mm", "Spalt unter dem mittleren Knopf"),
    ("trough_w", "156 mm", "mm", "Mulde"), ("trough_l", "40 mm", "mm", "Mulde"),
    ("trough_t", "3 mm", "mm", "Tiefe der Mulde"), ("trough_r", "12 mm", "mm", "Mulde"),
    ("pot_thread_d", "6.75 mm", "mm", "Gewinde, gemessen"), ("pot_hole", "pot_thread_d + 0.4 mm", "mm", "Loch fuer Gewinde"),
    ("pot_d", "19 mm", "mm", "Potikoerper, aus Foto 18-19: MESSEN"),
    ("pot_h", "10.2 mm", "mm", "Potikoerper, mit Loetfahnen (0.8) hoechstens 11, gemessen"),
    ("pot_pocket", "1.6 mm", "mm", "Tasche in der Bodenplatte unter den Potis"), ("pot_thread", "5.75 mm", "mm", "Gewindelaenge, gemessen"),
    ("shaft_d", "5.96 mm", "mm", "Achse, gemessen"), ("shaft_l", "10 mm", "mm", "Achse ueber dem Gewinde, gemessen"),
    ("lug_r", "9 mm", "mm", "Haltestift ab Potimitte, gemessen"), ("lug_w", "2 mm", "mm", "Haltestift Breite, gemessen"),
    ("lug_gap", "0.4 mm", "mm", "Spiel Haltestift"), ("lug_t", "3 mm", "mm", "Schlitz radial, Stiftdicke unbekannt"),
    # display
    ("disp_s", "88 mm", "mm", "Display Mitte"), ("disp_w", "27.17 mm", "mm", "Modul, gemessen"),
    ("disp_l", "28.5 mm", "mm", "Modul, gemessen"), ("disp_glass", "1.2 mm", "mm", "Glas, gemessen"),
    ("glass_w", "26.65 mm", "mm", "Glas, gemessen"), ("glass_l", "15.19 mm", "mm", "Glas, gemessen"),
    ("glass_off", "3.9 mm", "mm", "Glas zur Stiftleiste versetzt, aus Foto"),
    ("disp_total", "3.75 mm", "mm", "Modul mit Glas und Bauteilen, gemessen"),
    ("solder_t", "1.3 mm", "mm", "Freiraum im Deckel fuer die Loetstellen der Stiftleiste"),
    ("disp_pcb", "1.2 mm", "mm", "Modulplatine"), ("disp_gap", "0.25 mm", "mm", "Spiel je Seite"),
    ("win_w", "24.5 mm", "mm", "Fenster, Bild auf Foto ausgemessen"), ("win_l", "13.5 mm", "mm", "Fenster"),
    ("win_off", "3.6 mm", "mm", "Fenster zur Stiftleiste versetzt, aus Foto"),
    ("rib_t", "1.6 mm", "mm", "Rahmen um das Display"), ("rib_h", "4.2 mm", "mm", "Rahmen um das Display"),
    ("clamp_x", "20.5 mm", "mm", "Schrauben Displayhalter"), ("clamp_t", "2.5 mm", "mm", "Displayhalter"),
    ("clamp_l", "10 mm", "mm", "Displayhalter"),
    # buttons
    ("btn_s", "122 mm", "mm", "Tasten ab Vorderkante"), ("btn_dx", "16.51 mm", "mm", "Tasten, 6.5 Raster, damit die Beine in Loecher treffen"),
    ("cap_w", "18 mm", "mm", "Tastenkappe"), ("cap_r", "4 mm", "mm", "Tastenkappe"),
    ("cap_gap", "0.3 mm", "mm", "Spiel je Seite"), ("cap_proud", "1.5 mm", "mm", "Ueberstand"),
    ("cap_flange", "1.5 mm", "mm", "Kragen unter der Oberseite, je Seite"), ("cap_ft", "1.5 mm", "mm", "Kragen Dicke"),
    ("sw_h", "5.44 mm", "mm", "Taster, Platine bis Stoesselspitze, gemessen"), ("cap_play", "0.2 mm", "mm", "Luft zum Stoessel"),
    ("post_l", "cap_ft + cap_play + sw_h", "mm", "Dome der Tasterplatine"),
    ("bpcb_w", "68.6 mm", "mm", "Tasterplatine, 27 Loecher"), ("bpcb_l", "17.8 mm", "mm", "Tasterplatine, 7 Loecher"),
    ("post_x", "30.48 mm", "mm", "Dome aussen, 12 Raster"),
    ("pcb_t", "1.6 mm", "mm", "Lochrasterplatine"),
    # main board, trimmed to strips 8-34 and columns 11-42
    ("mpcb_x", "70.2 mm", "mm", "Hauptplatine gekuerzt"), ("mpcb_y", "82 mm", "mm", "Hauptplatine gekuerzt"),
    ("mpcb_edge", "1 mm", "mm", "Luft zur Seitenwand"), ("so_h", "3 mm", "mm", "Abstandshalter, Loetseite hoechstens 2.5 mm"),
    ("mpcb_left", "base_w / 2 - wall - mpcb_edge", "mm", "Kante mit USB, links der Mitte"),
    ("grid", "2.54 mm", "mm", "Raster"), ("strip34", "2.9 mm", "mm", "Bahn 34 ab Kante, aus Foto"),
    ("pin_h", "2.5 mm", "mm", "Kunststoff der Stiftleiste, Pico direkt verloetet"),
    ("pico_y", "mpcb_y / 2 - 12 * grid", "mm", "Pico-Mitte vor der Gehaeusemitte"),
    ("pico_z", "plate_t + so_h + pcb_t + pin_h", "mm", "Unterseite Pico"),
    ("usb_w", "13 mm", "mm", "USB-Oeffnung"), ("usb_h", "9 mm", "mm", "USB-Oeffnung"),
    ("usb_z", "pico_z + 1 mm + 1.35 mm", "mm", "Mitte der USB-Buchse"),
]

NEW, JOIN, CUT = (af.FeatureOperations.NewBodyFeatureOperation, af.FeatureOperations.JoinFeatureOperation,
                  af.FeatureOperations.CutFeatureOperation)
H, V, AL = (af.DimensionOrientations.HorizontalDimensionOrientation,
            af.DimensionOrientations.VerticalDimensionOrientation, af.DimensionOrientations.AlignedDimensionOrientation)


def real(expr):
    return ac.ValueInput.createByString(expr)


class Part:
    """One component with helpers that keep every size and position tied to the parameters."""

    def __init__(self, design, name):
        self.design = design
        self.occ = design.rootComponent.occurrences.addNewComponent(ac.Matrix3D.create())
        self.c = self.occ.component
        self.c.name = name
        self._panel = None

    def val(self, expr):
        return self.design.unitsManager.evaluateExpression(expr, "mm")

    # planes
    def level(self, expr, name=None):
        i = self.c.constructionPlanes.createInput()
        i.setByOffset(self.c.xYConstructionPlane, real(expr))
        p = self.c.constructionPlanes.add(i)
        p.isLightBulbOn = False
        if name:
            p.name = name
        return p

    def panel(self):
        """Plane of the sloped top, hinged at the front edge."""
        if not self._panel:
            sk = self.c.sketches.add(self.level("h_front", "Vorderkante"))
            sk.name = "Vorderkante"
            y = -self.val("base_d / 2")
            line = sk.sketchCurves.sketchLines.addByTwoPoints(ac.Point3D.create(-1, y, 0), ac.Point3D.create(1, y, 0))
            line.isConstruction = True
            sk.geometricConstraints.addHorizontal(line)
            d = sk.sketchDimensions
            o = sk.originPoint
            d.addDistanceDimension(o, line.startSketchPoint, V, ac.Point3D.create(-2, y / 2, 0)).parameter.expression = "base_d / 2"
            d.addDistanceDimension(o, line.startSketchPoint, H, ac.Point3D.create(-1, 1, 0)).parameter.expression = "10 mm"
            d.addDistanceDimension(line.startSketchPoint, line.endSketchPoint, H, ac.Point3D.create(0, y - 1, 0)).parameter.expression = "20 mm"
            sk.isLightBulbOn = False
            i = self.c.constructionPlanes.createInput()
            i.setByAngle(line, real("slope"), self.c.xYConstructionPlane)
            p = self.c.constructionPlanes.add(i)
            if p.geometry.normal.y * p.geometry.normal.z > 0:  # must lean to the front
                p.definition.angle.expression = "-slope"
            p.name = "Oberseite"
            p.isLightBulbOn = False
            self._panel, self._hinge = p, line
        return self._panel

    def below(self, expr, name=None):
        """Plane parallel to the top, expr below it."""
        top = self.panel()
        i = self.c.constructionPlanes.createInput()
        sign = "-" if top.geometry.normal.z > 0 else ""
        i.setByOffset(top, real("%s(%s)" % (sign, expr)))
        p = self.c.constructionPlanes.add(i)
        p.isLightBulbOn = False
        if name:
            p.name = name
        return p

    def sketch(self, plane, name):
        return Sk(self, plane, name)

    # features
    def extrude(self, profiles, start, expr, op, name, up=True, body=None):
        """Extrude upwards (or into the case) from the sketch plane; start is an extra offset or None."""
        col = ac.ObjectCollection.create()
        for p in profiles:
            col.add(p)
        f = self.c.features.extrudeFeatures
        i = f.createInput(col, op)
        sk = profiles[0].parentSketch
        n = sk.xDirection.crossProduct(sk.yDirection)
        positive = (n.z > 0) == up
        ext = af.DistanceExtentDefinition.create(real(expr))
        direction = af.ExtentDirections.PositiveExtentDirection if positive else af.ExtentDirections.NegativeExtentDirection
        if start:
            i.startExtent = af.OffsetStartDefinition.create(real(("" if positive else "-") + "(%s)" % start))
        i.setOneSideExtent(ext, direction)
        if body and op != NEW:
            i.participantBodies = body if isinstance(body, list) else [body]
        r = f.add(i)
        r.name = name
        if op == NEW:
            r.bodies.item(0).name = name
        return r

    def pocket(self, profiles, start, expr, radius, name, body, up=False):
        """Cut with tools whose corners are rounded first."""
        f = self.extrude(profiles, start, expr, NEW, name, up)
        self.round_sides(f, radius, name + " Ecken")
        tools = ac.ObjectCollection.create()
        for k in range(f.bodies.count):
            tools.add(f.bodies.item(k))
        i = self.c.features.combineFeatures.createInput(body, tools)
        i.operation = CUT
        self.c.features.combineFeatures.add(i).name = name + " schneiden"

    def round_sides(self, feat, expr, name):
        """Fillet the edges between the side faces of an extrusion."""
        faces = [feat.sideFaces.item(k) for k in range(feat.sideFaces.count)]
        ids = [f.tempId for f in faces]
        col, seen = ac.ObjectCollection.create(), set()
        for f in faces:
            for e in f.edges:
                if e.tempId not in seen and e.faces.count == 2 and all(x.tempId in ids for x in e.faces):
                    if e.geometry.curveType == ac.Curve3DTypes.Line3DCurveType:
                        seen.add(e.tempId)
                        col.add(e)
        return self.fillet(col, expr, name)

    def fillet(self, edges, expr, name, chamfer=False):
        if chamfer:
            # deeper than wide, so that it needs no support when printed on the top face
            i = self.c.features.chamferFeatures.createInput2()
            i.chamferEdgeSets.addTwoDistancesChamferEdgeSet(edges, real(expr), real("1.25 * (%s)" % expr), False, True)
            r = self.c.features.chamferFeatures.add(i)
        else:
            i = self.c.features.filletFeatures.createInput()
            i.addConstantRadiusEdgeSet(edges, real(expr), True)
            r = self.c.features.filletFeatures.add(i)
        r.name = name
        return r


class Sk:
    """Sketch whose points are dimensioned from a reference: the origin, or the front edge on the top."""

    def __init__(self, part, plane, name):
        self.p = part
        self.s = part.c.sketches.add(plane)
        self.s.name = name
        self.s.isLightBulbOn = False
        self.tilted = abs(plane.geometry.normal.z) < 0.99999
        if self.tilted:
            part.panel()
            ref = self.s.project(part._hinge.startSketchPoint).item(0)
            ref.isReference = True
            self.ref = ref  # at X = -10 mm on the front edge
        else:
            self.ref = self.s.originPoint
        self.swap = abs(self.s.xDirection.x) < 0.9  # sketch X is not model X
        self.n = 0

    def pt(self, x, y):
        """Sketch position for X and Y (flat) or X and S (sloped), values in cm."""
        if not self.tilted:
            m = ac.Point3D.create(x, y, self.s.origin.z)
            q = self.s.modelToSketchSpace(m)
            return ac.Point3D.create(q.x, q.y, 0)
        r = self.ref.geometry
        xd, yd = self.s.xDirection, self.s.yDirection
        a = self.p.val("slope / 1 rad * 1 mm") * 10
        up = ac.Vector3D.create(0, math.cos(a), math.sin(a))
        dx = ac.Vector3D.create(x + 1, 0, 0)
        up.scaleBy(y)
        dx.add(up)
        return ac.Point3D.create(r.x + dx.dotProduct(xd), r.y + dx.dotProduct(yd), 0)

    def pin(self, point, xe, ye, both=True):
        """Dimension a sketch point. xe and ye are expressions with their sign in the value."""
        d = self.s.sketchDimensions
        hx, hy = (V, H) if self.swap else (H, V)
        self.n += 1
        t = ac.Point3D.create(point.geometry.x + .3 + .05 * self.n, point.geometry.y + .3 + .05 * self.n, 0)
        g = self.s.geometricConstraints
        for e, o, off in ((xe, hx, 1.0 if self.tilted else 0.0), (ye, hy, 0.0)):
            if e is None:
                continue
            v = self.p.val(e) + off
            if abs(v) < 1e-7:
                (g.addVerticalPoints if o == H else g.addHorizontalPoints)(self.ref, point)
                continue
            try:
                dim = d.addDistanceDimension(self.ref, point, o, t)
            except RuntimeError:  # the solver sometimes accepts only the other direction
                dim = d.addDistanceDimension(point, self.ref, o, t)
            full = "(%s)%s" % (e, " + 10 mm" if off else "")
            dim.parameter.expression = full if v > 0 else "-(%s)" % full

    def circle(self, x, y, dia):
        c = self.s.sketchCurves.sketchCircles.addByCenterRadius(self.pt(self.p.val(x), self.p.val(y)), self.p.val(dia) / 2)
        self.pin(c.centerSketchPoint, x, y)
        t = ac.Point3D.create(c.centerSketchPoint.geometry.x + 1, c.centerSketchPoint.geometry.y - 1, 0)
        self.s.sketchDimensions.addDiameterDimension(c, t).parameter.expression = dia
        return c

    def rect(self, x, y, w, l):
        """Rectangle by centre and size."""
        v = self.p.val
        a, b = self.pt(v(x) - v(w) / 2, v(y) - v(l) / 2), self.pt(v(x) + v(w) / 2, v(y) + v(l) / 2)
        r = self.s.sketchCurves.sketchLines.addTwoPointRectangle(a, b)
        g = self.s.geometricConstraints
        for k in range(4):
            q = r.item(k)
            flat = abs(q.startSketchPoint.geometry.y - q.endSketchPoint.geometry.y) < 1e-6
            (g.addHorizontal if flat else g.addVertical)(q)
        self.pin(r.item(0).startSketchPoint, "%s - (%s) / 2" % (x, w), "%s - (%s) / 2" % (y, l))
        self.pin(r.item(1).endSketchPoint, "%s + (%s) / 2" % (x, w), "%s + (%s) / 2" % (y, l))
        return r

    def poly(self, pts):
        """Closed polygon, every corner dimensioned."""
        L = self.s.sketchCurves.sketchLines
        q = [self.pt(self.p.val(x), self.p.val(y)) for x, y in pts]
        first = last = L.addByTwoPoints(q[0], q[1])
        for k in range(2, len(q)):
            last = L.addByTwoPoints(last.endSketchPoint, q[k])
        L.addByTwoPoints(last.endSketchPoint, first.startSketchPoint)
        ends = [first.startSketchPoint] + [L.item(L.count - len(q) + k).endSketchPoint for k in range(len(q) - 1)]
        for e, (x, y) in zip(ends, pts):
            self.pin(e, x, y)

    def text(self, x, y, width, height, string):
        """Centred text standing on a dimensioned line."""
        v = self.p.val
        a, b = self.pt(v(x) - v(width) / 2, v(y)), self.pt(v(x) + v(width) / 2, v(y))
        line = self.s.sketchCurves.sketchLines.addByTwoPoints(a, b)
        line.isConstruction = True
        self.pin(line.startSketchPoint, "%s - (%s) / 2" % (x, width), y)
        self.pin(line.endSketchPoint, "%s + (%s) / 2" % (x, width), y)
        i = self.s.sketchTexts.createInput2(string, v(height))
        i.setAsAlongPath(line, True, ac.HorizontalAlignments.CenterHorizontalAlignment, 0)
        i.fontName = "Arial"
        i.textStyle = af.TextStyles.TextStyleBold
        t = self.s.sketchTexts.add(i)
        t.name = string if hasattr(t, "name") else string
        return t

    @property
    def all(self):
        return [self.s.profiles.item(k) for k in range(self.s.profiles.count)]

    def smallest_inside(self, count):
        """The count smallest profiles (used where a ring and its core share a sketch)."""
        return sorted(self.all, key=lambda p: p.areaProperties().area)[:count]


def edges_of(faces):
    col, seen = ac.ObjectCollection.create(), set()
    for f in faces:
        for e in f.edges:
            if e.tempId not in seen:
                seen.add(e.tempId)
                col.add(e)
    return col


def slot_cut(p, body, extra, name):
    """Slot for the pole, open to the back."""
    sk = p.sketch(p.c.xYConstructionPlane, name)
    w = "slot_w + 2 * (%s)" % extra
    sk.circle("0 mm", "base_d / 2 - pole_y", w)
    p.extrude(sk.all, None, "h_rear + 20 mm", CUT, name, True, body)
    sk = p.sketch(p.c.xYConstructionPlane, name + " offen")
    sk.rect("0 mm", "base_d / 2 - pole_y / 2 + 5 mm", w, "pole_y + 10 mm")
    p.extrude(sk.all, None, "h_rear + 20 mm", CUT, name + " offen", True, body)


BOSSES = [("boss_x1", "-boss_y1"), ("-boss_x1", "-boss_y1"), ("boss_x2", "boss_y2"), ("-boss_x2", "boss_y2"),
          ("0 mm", "-boss_y3"), ("boss_x4", "boss_y4"), ("-boss_x4", "boss_y4")]
STANDOFFS = [("-mpcb_left + strip34 + %d * grid" % k, "-mpcb_y / 2 + %s * grid" % c) for k in (1, 25) for c in ("1.5", "30.5")]
KNOBS = ["-knob_dx", "0 mm", "knob_dx"]
POSTS = ["-post_x", "0 mm", "post_x"]
CAPS = ["-btn_dx", "btn_dx"]


def case(design):
    p = Part(design, "Gehaeuse")
    c = p.c
    sk = p.sketch(c.xYConstructionPlane, "Umriss")
    sk.rect("0 mm", "0 mm", "base_w", "base_d")
    f = p.extrude(sk.all, None, "h_rear + 10 mm", NEW, "Gehaeuse")
    body = f.bodies.item(0)
    p.round_sides(f, "corner_r", "Eckradius")
    top = p.sketch(p.panel(), "Schraege")
    top.rect("0 mm", "base_d / 2", "base_w + 40 mm", "base_d + 60 mm")
    p.extrude(top.all, None, "60 mm", CUT, "Schraege", True, body)
    slot_cut(p, body, "0 mm", "Schlitz Stange")
    # ease the entry of the slot
    y, hw = p.val("base_d / 2"), p.val("slot_w / 2")
    ent = ac.ObjectCollection.create()
    for e in body.edges:
        g = e.geometry
        if g.curveType == ac.Curve3DTypes.Line3DCurveType:
            a, b = g.startPoint, g.endPoint
            if abs(a.x - b.x) < 1e-4 and abs(a.y - y) < 1e-3 and abs(b.y - y) < 1e-3 and abs(abs(a.x) - hw) < 1e-3:
                ent.add(e)
    p.fillet(ent, "2.5 mm", "Einfuehrung Schlitz")
    bottom = ac.ObjectCollection.create()
    for face in body.faces:
        if face.geometry.surfaceType == ac.SurfaceTypes.PlaneSurfaceType and abs(face.centroid.z) < 1e-5:
            bottom.add(face)
    i = c.features.shellFeatures.createInput(bottom, False)
    i.insideThickness = real("wall")
    c.features.shellFeatures.add(i).name = "Wandstaerke"
    top_edge(p, body)

    # trough for the knobs: a tub below the top, then the pocket
    sk = p.sketch(p.panel(), "Mulde aussen")
    sk.rect("0 mm", "knob_s", "trough_w + 2 * wall", "trough_l + 2 * wall")
    f = p.extrude(sk.all, "wall / 2", "trough_t + wall / 2", NEW, "Wanne", False)
    p.round_sides(f, "trough_r + wall", "Wanne Ecken")
    tools = ac.ObjectCollection.create()
    tools.add(f.bodies.item(0))
    ci = c.features.combineFeatures.createInput(body, tools)
    ci.operation = JOIN
    c.features.combineFeatures.add(ci).name = "Wanne verbinden"
    sk = p.sketch(p.panel(), "Mulde innen")
    sk.rect("0 mm", "knob_s", "trough_w", "trough_l")
    p.pocket(sk.all, None, "trough_t", "trough_r", "Mulde", body)
    floor = [x for x in body.faces if x.geometry.surfaceType == ac.SurfaceTypes.PlaneSurfaceType and near_level(p, x, "trough_t")]
    p.fillet(edges_of(floor), "trough_t / 2", "Mulde Boden")
    sk = p.sketch(p.panel(), "Potiloecher")
    for x in KNOBS:
        sk.circle(x, "knob_s", "pot_hole")
    p.extrude(sk.all, None, "trough_t + 2 * wall", CUT, "Potiloecher", False, body)

    # display: window, frame, screw bosses
    sk = p.sketch(p.below("wall / 2"), "Displayrahmen")
    ow, ol = "disp_w + 2 * disp_gap", "disp_l + 2 * disp_gap"
    sk.rect("0 mm", "disp_s", ow + " + 2 * rib_t", ol + " + 2 * rib_t")
    sk.rect("0 mm", "disp_s", ow, ol)
    p.extrude(sk.smallest_inside(1), None, "rib_h + wall / 2", JOIN, "Displayrahmen", False, body)
    sk = p.sketch(p.below("wall / 2"), "Dome Display")
    for x in ("-clamp_x", "clamp_x"):
        sk.circle(x, "disp_s", "boss_d")
    p.extrude(sk.all, None, "rib_h + wall / 2", JOIN, "Dome Display", False, body)
    sk = p.sketch(p.below("wall"), "Ausschnitt Stiftleiste")
    sk.rect("0 mm", "disp_s + disp_l / 2", "12 mm", "2 * (rib_t + disp_gap) + 2 mm")
    p.extrude(sk.all, None, "rib_h + 1 mm", CUT, "Ausschnitt Stiftleiste", False, body)
    sk = p.sketch(p.below("wall + rib_h"), "Kernloecher Display")
    for x in ("-clamp_x", "clamp_x"):
        sk.circle(x, "disp_s", "scr_core")
    p.extrude(sk.all, None, "5 mm", CUT, "Kernloecher Display", True, body)
    sk = p.sketch(p.panel(), "Displayfenster")
    sk.rect("0 mm", "disp_s + win_off", "win_w", "win_l")
    p.pocket(sk.all, None, "wall", "1 mm", "Displayfenster", body)
    p.fillet(edges_on_top(p, body, lambda x, s: abs(x) < p.val("win_w / 2") + .01 and abs(s - p.val("disp_s + win_off")) < p.val("win_l / 2") + .01),
             "1.5 mm", "Fenster Fase", True)

    # buttons
    sk = p.sketch(p.panel(), "Tastenausschnitte")
    for x in CAPS:
        sk.rect(x, "btn_s", "cap_w + 2 * cap_gap", "cap_w + 2 * cap_gap")
    p.pocket(sk.all, None, "2 * wall", "cap_r + cap_gap", "Tastenausschnitte", body)
    p.fillet(edges_on_top(p, body, lambda x, s: abs(s - p.val("btn_s")) < p.val("cap_w / 2 + cap_gap") + .01 and abs(x) < 3),
             "0.6 mm", "Tasten Fase", True)
    sk = p.sketch(p.below("wall / 2"), "Dome Tasterplatine")
    for x in POSTS:
        sk.circle(x, "btn_s", "boss_d")
    p.extrude(sk.all, None, "post_l + wall / 2", JOIN, "Dome Tasterplatine", False, body)
    sk = p.sketch(p.below("wall + post_l"), "Kernloecher Tasterplatine")
    for x in POSTS:
        sk.circle(x, "btn_s", "scr_core")
    p.extrude(sk.all, None, "6 mm", CUT, "Kernloecher Tasterplatine", True, body)

    # bosses for the bottom plate, up into the top
    sk = p.sketch(p.level("plate_t"), "Dome Boden")
    for x, yy in BOSSES:
        sk.circle(x, yy, "boss_d")
    col = ac.ObjectCollection.create()
    for q in sk.all:
        col.add(q)
    i = c.features.extrudeFeatures.createInput(col, JOIN)
    i.setOneSideExtent(af.ToEntityExtentDefinition.create(p.below("wall / 2", "Mitte Oberseite"), False),
                       af.ExtentDirections.PositiveExtentDirection)
    i.participantBodies = [body]
    c.features.extrudeFeatures.add(i).name = "Dome Boden"
    sk = p.sketch(p.level("plate_t"), "Kernloecher Boden")
    for x, yy in BOSSES:
        sk.circle(x, yy, "scr_core")
    p.extrude(sk.all, None, "8 mm", CUT, "Kernloecher Boden", True, body)

    # USB opening in the left wall
    sk = p.sketch(p.level("usb_z - usb_h / 2"), "USB-Oeffnung")
    sk.rect("-base_w / 2", "-pico_y", "4 * wall", "usb_w")
    f = p.extrude(sk.all, None, "usb_h", CUT, "USB-Oeffnung", True, body)
    ed = ac.ObjectCollection.create()
    for e in body.edges:
        g = e.geometry
        if g.curveType == ac.Curve3DTypes.Line3DCurveType and abs(g.startPoint.y - g.endPoint.y) < 1e-5 and abs(g.startPoint.z - g.endPoint.z) < 1e-5 \
                and g.startPoint.x < -p.val("base_w / 2 - 2 * wall") and g.endPoint.x < -p.val("base_w / 2 - 2 * wall") \
                and abs(abs(g.startPoint.y + p.val("pico_y")) - p.val("usb_w / 2")) < 1e-3:
            ed.add(e)
    p.fillet(ed, "2.5 mm", "USB Ecken")

    # lettering
    lettering(p, body)
    case_details(p, body)
    return p


def lettering(p, body=None):
    """The words on the top: a pocket in body, or without body the letters that fill it flush."""
    sk = p.sketch(p.panel(), "Beschriftung")
    texts = [sk.text(x, "knob_s + trough_l / 2 + 4 mm", "44 mm", "4 mm", t) for x, t in zip(KNOBS, ("HELLIGKEIT", "FARBE", "FADE"))]
    texts += [sk.text(x, "btn_s + cap_w / 2 + 4 mm", "28 mm", "3.5 mm", t) for x, t in zip(CAPS, ("EIN/AUS", "SPEICHER"))]
    p.extrude(texts, None, "label_t", CUT if body else NEW, "Beschriftung", False, body)


def letters(design):
    """Second colour: one body per letter, exactly in the pockets of the case."""
    p = Part(design, "Beschriftung")
    lettering(p)
    for b in p.c.bRepBodies:
        b.name = "Schrift"
    return p


def top_edge(p, body):
    """Chamfer around the top. A rounding would need support when the case is printed on its top face.

    The walls stand up to 2.9 degrees off square to the top, so the chamfer is 25 % longer on the wall:
    seen from the print bed it is then 49 to 53 degrees, safe for slicers set to a threshold of 45.
    """
    a = p.val("slope / 1 rad * 1 mm") * 10
    tops = [f for f in body.faces if f.geometry.surfaceType == ac.SurfaceTypes.PlaneSurfaceType
            and abs(abs(f.geometry.normal.z) - math.cos(a)) < 1e-6 and abs(depth_of(p, f.pointOnFace)[0]) < 1e-4]
    i = p.c.features.chamferFeatures.createInput2()
    i.chamferEdgeSets.addTwoDistancesChamferEdgeSet(edges_of(tops), real("edge_c"), real("1.25 * edge_c"), True, True)
    p.c.features.chamferFeatures.add(i).name = "Kante oben"


def case_details(p, body):
    # the pin that stops the pot from turning; four slots; the lugs must point to the back, see pot_pockets. The knob hides them.
    sk = p.sketch(p.below("trough_t"), "Schlitze Haltestift")
    for x in KNOBS:
        for s in ("-", "+"):
            sk.rect("%s %s lug_r" % (x, s), "knob_s", "lug_t", "lug_w + lug_gap")
            sk.rect(x, "knob_s %s lug_r" % s, "lug_w + lug_gap", "lug_t")
    p.extrude(sk.all, None, "wall", CUT, "Schlitze Haltestift", False, body)
    sk = p.sketch(p.below("wall"), "Freiraum Loetstellen")
    sk.rect("0 mm", "disp_s + disp_l / 2 - 1.5 mm", "12 mm", "3 mm")
    p.extrude(sk.all, None, "solder_t", CUT, "Freiraum Loetstellen", True, body)


def depth_of(p, q):
    """Distance of a point below the sloped top, and its S coordinate (cm)."""
    a = p.val("slope / 1 rad * 1 mm") * 10
    dy, dz = q.y + p.val("base_d / 2"), q.z - p.val("h_front")
    return dy * math.sin(a) - dz * math.cos(a), dy * math.cos(a) + dz * math.sin(a)


def near_level(p, face, expr):
    """Faces that look up at a depth below the top (the underside of the top can have the same depth)."""
    ok, out = face.evaluator.getNormalAtPoint(face.pointOnFace)
    if not ok or out.z < 0:
        return False
    a = p.val("slope / 1 rad * 1 mm") * 10
    q = face.pointOnFace
    n = face.geometry.normal
    return abs(abs(n.z) - math.cos(a)) < 1e-6 and abs(depth_of(p, q)[0] - p.val(expr)) < 1e-4


def edges_on_top(p, body, accept):
    col = ac.ObjectCollection.create()
    for e in body.edges:
        ok = True
        q = [e.pointOnEdge, e.startVertex.geometry if e.startVertex else e.pointOnEdge, e.endVertex.geometry if e.endVertex else e.pointOnEdge]
        for k in q:
            d, s = depth_of(p, k)
            ok = ok and abs(d) < 1e-4 and accept(k.x, s)
        if ok:
            col.add(e)
    return col


def plate(design):
    p = Part(design, "Bodenplatte")
    sk = p.sketch(p.c.xYConstructionPlane, "Umriss")
    sk.rect("0 mm", "0 mm", "base_w - 2 * (wall + plate_gap)", "base_d - 2 * (wall + plate_gap)")
    f = p.extrude(sk.all, None, "plate_t", NEW, "Bodenplatte")
    body = f.bodies.item(0)
    p.round_sides(f, "corner_r - wall - plate_gap", "Eckradius")
    slot_cut(p, body, "wall + plate_gap", "Schlitz Stange")
    sk = p.sketch(p.level("plate_t"), "Abstandshalter")
    for x, y in STANDOFFS:
        sk.circle(x, y, "boss_d")
    p.extrude(sk.all, None, "so_h", JOIN, "Abstandshalter", True, body)
    sk = p.sketch(p.level("plate_t + so_h"), "Kernloecher Platine")
    for x, y in STANDOFFS:
        sk.circle(x, y, "scr_core")
    p.extrude(sk.all, None, "scr_l - pcb_t + 0.4 mm", CUT, "Kernloecher Platine", False, body)
    for name, dia, start, depth, pts in (
            ("Durchgang Schrauben", "scr_free", None, "plate_t", BOSSES),
            ("Senkung Schrauben", "scr_head_d + 0.6 mm", None, "plate_t - scr_seat", BOSSES),
            ("Mulden Klebefuesse", "foot_d", None, "foot_t", [(a + "foot_x", b + "foot_y") for a in ("-", "") for b in ("-", "")])):
        sk = p.sketch(p.c.xYConstructionPlane, name)
        for x, y in pts:
            sk.circle(x, y, dia)
        p.extrude(sk.all, start, depth, CUT, name, True, body)
    pot_pockets(p, body)
    return p


def pot_pockets(p, body):
    sk = p.sketch(p.level("plate_t"), "Taschen Potis")
    for x in KNOBS:
        sk.rect(x, "knob_s - base_d / 2 + 3 mm", "pot_d + 5 mm", "pot_d + 11 mm")
    p.pocket(sk.all, None, "pot_pocket", "4 mm", "Taschen Potis", body)


def caps(design):
    p = Part(design, "Tastenkappen")
    for k, x in enumerate(CAPS):
        name = ("Taste Ein-Aus", "Taste Speicher")[k]
        sk = p.sketch(p.below("wall + cap_ft"), name + " Kragen")
        sk.rect(x, "btn_s", "cap_w + 2 * cap_flange", "cap_w + 2 * cap_flange")
        f = p.extrude(sk.all, None, "cap_ft", NEW, name)
        body = f.bodies.item(0)
        p.round_sides(f, "cap_r + cap_flange", name + " Kragen Ecken")
        sk = p.sketch(p.below("wall"), name + " Kappe")
        sk.rect(x, "btn_s", "cap_w", "cap_w")
        f = p.extrude(sk.all, None, "wall + cap_proud", JOIN, name + " Kappe", True, body)
        p.round_sides(f, "cap_r", name + " Ecken")
        top = [q for q in body.faces if q.geometry.surfaceType == ac.SurfaceTypes.PlaneSurfaceType and near_level(p, q, "-cap_proud")]
        p.fillet(edges_of(top), "0.8 mm", name + " Kante")
        symbol(p, k, body)
    return p


def symbol(p, k, body=None):
    """The symbol of cap k: a pocket in body, or without body the inlay that fills it flush."""
    x, name = CAPS[k], ("Taste Ein-Aus", "Taste Speicher")[k] + " Symbol"
    sk = p.sketch(p.below("-cap_proud"), name)
    if k == 0:
        power_icon(sk, x)
    else:
        u = [("-2.8", "-4.2"), ("0", "-1.8"), ("2.8", "-4.2"), ("2.8", "4.2"), ("-2.8", "4.2")]
        sk.poly([("%s + (%s mm)" % (x, a), "btn_s + (%s mm)" % b) for a, b in u])
    f = p.extrude(sk.all, None, "label_t", CUT if body else NEW, name, False, body)
    if not body:
        for b in f.bodies:
            b.name = name


def symbols(design):
    """Second colour of the caps, exactly in their pockets."""
    p = Part(design, "Symbole")
    for k in range(len(CAPS)):
        symbol(p, k)
    return p


def power_icon(sk, x):
    v = sk.p.val
    arcs, lines = sk.s.sketchCurves.sketchArcs, sk.s.sketchCurves.sketchLines
    cx, cy = v(x), v("btn_s - 0.4 mm")
    ends = []
    for r in (.42, .32):
        q = [sk.pt(cx + r * math.sin(t), cy + r * math.cos(t)) for t in (math.radians(38), math.pi, math.radians(-38))]
        a = arcs.addByThreePoints(*q)
        g = lambda s: s.geometry.x
        ends.append(sorted([a.startSketchPoint, a.endSketchPoint], key=g))
        sk.pin(a.centerSketchPoint, x, "btn_s - 0.4 mm")
        sk.s.sketchDimensions.addRadialDimension(a, sk.pt(cx + .6, cy - .6)).parameter.expression = "%.1f mm" % (r * 10)
        for e in ends[-1]:
            sg = 1 if (e.geometry.x > a.centerSketchPoint.geometry.x) == (sk.s.xDirection.x > 0) else -1
            sk.pin(e, "%s + (%.4f mm)" % (x, sg * 10 * r * math.sin(math.radians(38))), None)
    for a, b in zip(*ends):
        lines.addByTwoPoints(a, b)
    sk.rect(x, "btn_s + 2.1 mm", "1 mm", "4.6 mm")


def clamp(design):
    p = Part(design, "Displayhalter")
    sk = p.sketch(p.below("wall + rib_h"), "Halter")
    sk.rect("0 mm", "disp_s", "2 * clamp_x + boss_d", "clamp_l")
    f = p.extrude(sk.all, None, "clamp_t", NEW, "Displayhalter", False)
    body = f.bodies.item(0)
    p.round_sides(f, "2 mm", "Ecken")
    sk = p.sketch(p.below("wall + rib_h"), "Druckpunkte")
    for s in ("-", ""):
        sk.rect(s + "(disp_w / 2 - 1.5 mm)", "disp_s", "2 mm", "clamp_l - 2 mm")
    p.extrude(sk.all, None, "rib_h - disp_glass - disp_pcb", JOIN, "Druckpunkte", True, body)
    sk = p.sketch(p.below("wall + rib_h"), "Loecher")
    for x in ("-clamp_x", "clamp_x"):
        sk.circle(x, "disp_s", "scr_free")
    p.extrude(sk.all, None, "clamp_t", CUT, "Loecher", False, body)
    return p


def main_board(design):
    p = Part(design, "Hauptplatine mit Pico W")
    cx = "-mpcb_left + mpcb_x / 2"
    px = "-mpcb_left + strip34 + 9.5 * grid"
    sk = p.sketch(p.level("plate_t + so_h"), "Platine")
    sk.rect(cx, "0 mm", "mpcb_x", "mpcb_y")
    b = p.extrude(sk.all, None, "pcb_t", NEW, "Lochrasterplatine").bodies.item(0)
    sk = p.sketch(p.level("plate_t + so_h"), "Loecher")
    for x, y in STANDOFFS:
        sk.circle(x, y, "scr_free")
    p.extrude(sk.all, None, "pcb_t", CUT, "Loecher", True, b)
    top = "plate_t + so_h + pcb_t"
    for k, s in enumerate(("- 3.5 * grid", "+ 3.5 * grid")):
        sk = p.sketch(p.level(top), "Stiftleiste %d" % (k + 1))
        sk.rect(px, "-pico_y " + s, "20 * grid", "2.5 mm")
        p.extrude(sk.all, None, "pin_h", NEW, "Stiftleiste %d" % (k + 1))
    sk = p.sketch(p.level("pico_z"), "Pico")
    sk.rect(px, "-pico_y", "51 mm", "21 mm")
    p.extrude(sk.all, None, "1 mm", NEW, "Pico W")
    for name, x, w, l, h in (("USB-Buchse", px + " - 51 mm / 2 + 1.55 mm", "5.7 mm", "7.5 mm", "2.7 mm"),
                             ("Funkmodul", px + " + 9 mm", "12 mm", "13 mm", "2 mm")):
        sk = p.sketch(p.level("pico_z + 1 mm"), name)
        sk.rect(x, "-pico_y", w, l)
        p.extrude(sk.all, None, h, NEW, name)
    return p


def display(design):
    p = Part(design, "Display 0.96 Zoll")
    sk = p.sketch(p.below("wall + disp_glass"), "Modul")
    sk.rect("0 mm", "disp_s", "disp_w", "disp_l")
    p.extrude(sk.all, None, "disp_pcb", NEW, "Modulplatine", False)
    sk = p.sketch(p.below("wall + disp_glass"), "Glas")
    sk.rect("0 mm", "disp_s + glass_off", "glass_w", "glass_l")
    p.extrude(sk.all, None, "disp_glass", NEW, "Glas")
    sk = p.sketch(p.below("wall"), "Bild")
    sk.rect("0 mm", "disp_s + win_off", "21.7 mm", "10.9 mm")
    p.extrude(sk.all, None, "0.05 mm", NEW, "Bild")
    sk = p.sketch(p.below("wall + disp_glass + disp_pcb"), "Stiftleiste")
    sk.rect("0 mm", "disp_s + disp_l / 2 - 1.8 mm", "4 * grid", "2.5 mm")
    p.extrude(sk.all, None, "2.5 mm", NEW, "Stiftleiste", False)
    back_parts(p)
    return p


def back_parts(p):
    sk = p.sketch(p.below("wall + disp_glass + disp_pcb"), "Bauteile hinten")
    sk.rect("0 mm", "disp_s - 2 mm", "18 mm", "14 mm")
    p.extrude(sk.all, None, "disp_total - disp_glass - disp_pcb", NEW, "Bauteile hinten", False)


def button_board(design):
    p = Part(design, "Tasterplatine")
    sk = p.sketch(p.below("wall + post_l"), "Platine")
    sk.rect("0 mm", "btn_s", "bpcb_w", "bpcb_l")
    b = p.extrude(sk.all, None, "pcb_t", NEW, "Tasterplatine", False).bodies.item(0)
    sk = p.sketch(p.below("wall + post_l"), "Loecher")
    for x in POSTS:
        sk.circle(x, "btn_s", "scr_free")
    p.extrude(sk.all, None, "pcb_t", CUT, "Loecher", False, b)
    for k, x in enumerate(CAPS):
        n = "Taster T%d" % (k + 1)
        sk = p.sketch(p.below("wall + post_l"), n)
        sk.rect(x, "btn_s", "6 mm", "6 mm")
        b = p.extrude(sk.all, None, "3.5 mm", NEW, n).bodies.item(0)
        sk = p.sketch(p.below("wall + post_l"), n + " Stoessel")
        sk.circle(x, "btn_s", "3.5 mm")
        p.extrude(sk.all, None, "sw_h", JOIN, n + " Stoessel", True, b)
    return p


def pots(design):
    p = Part(design, "Potis")
    under = "trough_t + wall"
    for k, x in enumerate(KNOBS):
        n = "Poti P%d" % (k + 1)
        for name, dia, up, h in ((n, "pot_d", False, "pot_h"), (n + " Gewinde", "pot_thread_d", True, "pot_thread"),
                                 (n + " Achse", "shaft_d", True, "pot_thread + shaft_l")):
            sk = p.sketch(p.below(under), name)
            sk.circle(x, "knob_s", dia)
            f = p.extrude(sk.all, None, h, NEW if name == n else JOIN, name, up, None if name == n else b)
            if name == n:
                b = f.bodies.item(0)
        sk = p.sketch(p.below(under + " + pot_h"), n + " Anschluesse")
        for d in ("- 5 mm", "+ 0 mm", "+ 5 mm"):
            sk.rect(x + d, "knob_s + pot_d / 2", "2 mm", "8 mm")
        p.extrude(sk.all, None, "0.8 mm", JOIN, n + " Anschluesse", False, b)
        sk = p.sketch(p.below("trough_t"), n + " Mutter")
        sk.circle(x, "knob_s", "pot_thread_d")
        sk.circle(x, "knob_s", "10 mm")
        ring = [q for q in sk.all if q.profileLoops.count == 2]
        p.extrude(ring, None, "2 mm", NEW, n + " Mutter")
    pot_pins(p)
    return p


def pot_pins(p):
    for k, x in enumerate(KNOBS):
        n = "Poti P%d" % (k + 1)
        body = [b for b in p.c.bRepBodies if b.name == n][0]
        sk = p.sketch(p.below("trough_t + wall"), n + " Haltestift")
        sk.rect(x + " - lug_r + 0.5 mm", "knob_s", "2 mm", "lug_w")
        p.extrude(sk.all, None, "2.5 mm", JOIN, n + " Haltestift", True, body)


def knobs(design):
    p = Part(design, "Drehknoepfe")
    for k, x in enumerate(KNOBS):
        n = "Knopf " + ("Helligkeit", "Farbe", "Fade")[k]
        dia, h, gap = ("knob2_d", "knob2_h", "knob2_gap") if k == 1 else ("knob_d", "knob_h", "knob_gap")
        low = "trough_t - " + gap
        sk = p.sketch(p.below(low), n)
        sk.circle(x, "knob_s", dia)
        f = p.extrude(sk.all, None, h, NEW, n)
        b = f.bodies.item(0)
        p.fillet(edges_of([f.endFaces.item(0)]), "1 mm", n + " Kante", True)
        for name, d, depth in (("Hohlraum", dia + " - 6 mm", "4 mm"), ("Bohrung", "shaft_d + 0.1 mm", h + " - knob_top")):
            sk = p.sketch(p.below(low), n + " " + name)
            sk.circle(x, "knob_s", d)
            p.extrude(sk.all, None, depth, CUT, n + " " + name, True, b)
        sk = p.sketch(p.below(low + " - " + h), n + " Strich")
        sk.rect(x, "knob_s + %s / 4 + 1.5 mm" % dia, "1.2 mm", dia + " / 2 - 5 mm")
        p.extrude(sk.all, None, "0.6 mm", CUT, n + " Strich", False, b)
    return p


def screws(design):
    p = Part(design, "Schrauben M2.5x6")
    groups = [
        ("Boden", lambda: p.level("plate_t - scr_seat"), BOSSES, True),
        ("Platine", lambda: p.level("plate_t + so_h + pcb_t"), STANDOFFS, False),
        ("Display", lambda: p.below("wall + rib_h + clamp_t"), [("-clamp_x", "disp_s"), ("clamp_x", "disp_s")], True),
        ("Taster", lambda: p.below("wall + post_l + pcb_t"), [(x, "btn_s") for x in POSTS], True),
    ]
    for name, plane, pts, up in groups:
        pl = plane()
        for x, y in pts:
            sk = p.sketch(pl, name)
            sk.circle(x, y, "scr_core")  # drawn with the core diameter, the thread cuts into the plastic
            b = p.extrude(sk.all, None, "scr_l", NEW, "M2.5x6 " + name, up).bodies.item(0)
            sk = p.sketch(pl, name + " Kopf")
            sk.circle(x, y, "scr_head_d")
            p.extrude(sk.all, None, "scr_head_h", JOIN, "Kopf " + name, not up, b)
    return p


def lamp(design):
    p = Part(design, "Lampe (Referenz)")
    sk = p.sketch(p.c.xYConstructionPlane, "Fuss")
    sk.rect("0 mm", "0 mm", "base_w", "base_d")
    f = p.extrude(sk.all, "foot_t", "8 mm", NEW, "Lampenfuss", False)
    p.round_sides(f, "corner_r", "Eckradius")
    sk = p.sketch(p.c.xYConstructionPlane, "Stange")
    sk.circle("0 mm", "base_d / 2 - pole_y", "pole_d")
    p.extrude(sk.all, None, "160 mm", NEW, "Stange")
    return p


LOOKS = {  # component, or body name where parts differ
    "Gehaeuse": "Kunststoff - matt (Schwarz)", "Bodenplatte": "Kunststoff - matt (Schwarz)",
    "Tastenkappen": "Kunststoff - matt (Grau)", "Displayhalter": "Kunststoff - matt (Gelb)",
    "Drehknoepfe": "Kunststoff - gl\u00e4nzend (Schwarz)", "Hauptplatine mit Pico W": "Kunststoff - gl\u00e4nzend (Schwarz)",
    "Lochrasterplatine": "Kunststoff - matt (Gelb)", "Pico W": "Kunststoff - matt (Gr\u00fcn)",
    "USB-Buchse": "Edelstahl - satiniert", "Funkmodul": "Edelstahl - satiniert",
    "Display 0.96 Zoll": "Kunststoff - gl\u00e4nzend (Schwarz)", "Bild": "Kunststoff - gl\u00e4nzend (Blau)",
    "Modulplatine": "Kunststoff - matt (Blau)", "Tasterplatine": "Kunststoff - matt (Gelb)",
    "Taster T1": "Kunststoff - gl\u00e4nzend (Schwarz)", "Taster T2": "Kunststoff - gl\u00e4nzend (Schwarz)",
    "Bauteile hinten": "Kunststoff - gl\u00e4nzend (Schwarz)", "Potis": "Edelstahl - satiniert", "Schrauben M2.5x6": "Edelstahl - satiniert",
    "Lampe (Referenz)": "Kunststoff - matt (Grau)", "Beschriftung": "Kunststoff - matt (Wei\u00df)",
    "Symbole": "Kunststoff - matt (Schwarz)",
}


def looks(design, app):
    lib = app.materialLibraries.itemById("BA5EE55E-9982-449B-9D66-9F036540E140")
    for o in design.rootComponent.occurrences:
        for b in o.component.bRepBodies:
            name = LOOKS.get(b.name, LOOKS.get(o.component.name))
            a = lib.appearances.itemByName(name)
            if a:
                b.appearance = a
            else:
                print("no appearance", name)


PARTS = [case, letters, plate, caps, symbols, clamp, main_board, display, button_board, pots, knobs, screws, lamp]


def start(app):
    # throw away earlier unsaved builds of this script, nothing else
    for d in [app.documents.item(k) for k in range(app.documents.count)]:
        if not d.isSaved and d.attributes.itemByName("DeskLamp", "build"):
            d.close(False)
    doc = app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    doc.attributes.add("DeskLamp", "build", "1")
    design = af.Design.cast(app.activeProduct)
    design.designType = af.DesignTypes.ParametricDesignType
    for name, expr, unit, note in PARAMS:
        design.userParameters.add(name, real(expr), unit, note)
    return doc, design


def run(_context: str):
    app = ac.Application.get()
    doc, design = start(app)
    for make in PARTS:
        make(design)
        print("ok", make.__name__)
    looks(design, app)
    report(design)


def report(design):
    bad = [t for t in (design.timeline.item(i) for i in range(design.timeline.count)) if t.healthState != af.FeatureHealthStates.HealthyFeatureHealthState]
    print("timeline", design.timeline.count, "problems", [(t.name, t.errorOrWarningMessage) for t in bad])
    n = loose = 0
    for c in design.allComponents:
        for s in c.sketches:
            n += 1
            loose += not s.isFullyConstrained
    print("sketches", n, "not fully constrained", loose)
