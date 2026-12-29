"""Export the printed parts (STL, mm) and the whole console (STEP) from the active Fusion document."""
import adsk.core as ac
import adsk.fusion as af

OUT = "C:/Entwicklung/Projekte/DeskLamp/CAD/export/"
PRINTED = {"Gehaeuse": "gehaeuse", "Bodenplatte": "bodenplatte", "Taste Ein-Aus": "taste-ein-aus",
           "Taste Speicher": "taste-speicher", "Displayhalter": "displayhalter"}


def run(_context: str):
    design = af.Design.cast(ac.Application.get().activeProduct)
    m = design.exportManager
    for c in design.allComponents:
        for b in c.bRepBodies:
            if b.name in PRINTED:
                o = m.createSTLExportOptions(b, OUT + PRINTED[b.name] + ".stl")
                o.meshRefinement = af.MeshRefinementSettings.MeshRefinementHigh
                o.isBinaryFormat = True
                o.sendToPrintUtility = False
                box = b.boundingBox
                print(b.name, m.execute(o), [round((q - p) * 10, 2) for p, q in zip(box.minPoint.asArray(), box.maxPoint.asArray())], "mm", round(b.volume * 1000, 1), "mm3")
    print("step", m.execute(m.createSTEPExportOptions(OUT + "schaltpult.step", design.rootComponent)))
