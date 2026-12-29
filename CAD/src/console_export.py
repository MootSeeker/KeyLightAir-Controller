"""Export every printed part (STL in mm and STEP) and the whole console (STEP) from the active Fusion document."""
import adsk.core as ac
import adsk.fusion as af

OUT = "C:/Entwicklung/Projekte/DeskLamp/CAD/export/"
PRINTED = {"Gehaeuse": "gehaeuse", "Bodenplatte": "bodenplatte", "Taste Ein-Aus": "taste-ein-aus",
           "Taste Speicher": "taste-speicher", "Displayhalter": "displayhalter"}

SECOND_COLOUR = {"Beschriftung": "beschriftung", "Symbole": "symbole"}  # components, one file each


def step(app, bodies, path):
    """STEP of some bodies: Fusion exports components only, so copy them into a throw-away document."""
    copies = [(b.name, af.TemporaryBRepManager.get().copy(b)) for b in bodies]
    doc = app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    try:
        design = af.Design.cast(app.activeProduct)
        design.designType = af.DesignTypes.DirectDesignType
        for name, copy in copies:
            design.rootComponent.bRepBodies.add(copy).name = name
        return design.exportManager.execute(design.exportManager.createSTEPExportOptions(path, design.rootComponent))
    finally:
        doc.close(False)


def run(_context: str):
    app = ac.Application.get()
    main = app.activeDocument
    design = af.Design.cast(app.activeProduct)
    assert main.name.startswith("DeskLamp Schaltpult"), main.name
    parts = []
    m = design.exportManager
    for c in design.allComponents:
        if c.name in SECOND_COLOUR:  # in the position they have in the case and the caps
            parts.append((list(c.bRepBodies), SECOND_COLOUR[c.name]))
        for b in c.bRepBodies:
            if b.name in PRINTED:
                parts.append(([b], PRINTED[b.name]))
    for bodies, file in parts:
        b = bodies[0].parentComponent if len(bodies) > 1 else bodies[0]
        o = m.createSTLExportOptions(b, OUT + file + ".stl")
        o.meshRefinement = af.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        o.sendToPrintUtility = False
        box = b.boundingBox
        print(b.name, m.execute(o), [round((q - p) * 10, 2) for p, q in zip(box.minPoint.asArray(), box.maxPoint.asArray())], "mm", round(sum(x.volume for x in bodies) * 1000, 1), "mm3")
    print("step whole", m.execute(m.createSTEPExportOptions(OUT + "schaltpult.step", design.rootComponent)))
    for bodies, file in parts:
        print("step", file, step(app, bodies, OUT + file + ".step"))
    main.activate()
