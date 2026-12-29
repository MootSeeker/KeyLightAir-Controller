"""Write meshes, edges and three sections of the active Fusion document to build/cad.json for guide.py (read only)."""
import json

import adsk.core as ac
import adsk.fusion as af

OUT = "C:/Entwicklung/Projekte/DeskLamp/build/cad.json"
SECTIONS = {"A": ("x", -5.0), "B": ("x", 0.0), "C": ("y", -1.052)}  # cm: pot 1 and board, middle, Pico and USB


def strokes(body):
    out = []
    for e in body.edges:
        ok, a, b = e.evaluator.getParameterExtents()
        ok, pts = e.evaluator.getStrokes(a, b, 0.003)
        out.append([[round(v * 10, 3) for v in p.asArray()] for p in pts])
    return out


def run(_context: str):
    design = af.Design.cast(ac.Application.get().activeProduct)
    brep = af.TemporaryBRepManager.get()
    data = {"params": {p.name: p.value * (10 if p.unit == "mm" else 1) for p in design.userParameters}, "bodies": []}
    for o in design.rootComponent.occurrences:
        for b in o.component.bRepBodies:
            c = b.meshManager.createMeshCalculator()
            c.surfaceTolerance = 0.005
            m = c.calculate()
            item = {"part": o.component.name, "name": b.name, "xyz": [round(v * 10, 3) for v in m.nodeCoordinatesAsDouble],
                    "tri": list(m.nodeIndices), "edges": strokes(b), "cut": {}}
            for key, (axis, at) in SECTIONS.items():
                box = b.boundingBox
                if getattr(box.minPoint, axis) < at < getattr(box.maxPoint, axis):
                    n = ac.Vector3D.create(axis == "x", axis == "y", 0)
                    q = ac.Point3D.create(at if axis == "x" else 0, at if axis == "y" else 0, 0)
                    w = brep.planeIntersection(brep.copy(b), ac.Plane.create(q, n))
                    if w:
                        item["cut"][key] = strokes(w)
            data["bodies"].append(item)
    with open(OUT, "w") as f:
        json.dump(data, f)
    print(len(data["bodies"]), "bodies", {k: sum(k in b["cut"] for b in data["bodies"]) for k in SECTIONS})
