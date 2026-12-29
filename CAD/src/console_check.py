"""Checks for the console in the active Fusion document: bodies, collisions, change of parameters."""
import adsk.core as ac
import adsk.fusion as af

# pairs that overlap on purpose: screw threads cut into their 2.25 mm core holes (drawn flush, no overlap)
TESTS = [
    {"h_front": "20 mm", "h_rear": "38 mm"},
    {"pole_y": "45 mm", "pole_d": "30 mm"},
    {"corner_r": "60 mm"},
    {"corner_r": "70 mm"},
    {"knob_s": "42 mm", "disp_s": "89 mm", "btn_s": "123 mm"},
    {"sw_h": "6 mm", "disp_w": "28 mm", "pot_d": "20 mm", "knob_d": "30 mm", "knob_h": "16 mm"},
]


def bodies(design):
    return [(o.component.name, b) for o in design.rootComponent.occurrences for b in o.bRepBodies]


def overlaps(design):
    col = ac.ObjectCollection.create()
    for _, b in bodies(design):
        col.add(b)
    i = design.createInterferenceInput(col)
    i.areCoincidentFacesIncluded = False
    r = design.analyzeInterference(i)
    out = {}
    for k in range(r.count):
        x = r.item(k)
        v = x.interferenceBody.volume * 1000
        if v > 0.01:
            n = " x ".join(sorted((x.entityOne.name, x.entityTwo.name)))
            out[n] = round(out.get(n, 0) + v, 2)
    return out


def sick(design):
    t = design.timeline
    return [t.item(k).name for k in range(t.count) if t.item(k).healthState != af.FeatureHealthStates.HealthyFeatureHealthState]


def run(_context: str):
    design = af.Design.cast(ac.Application.get().activeProduct)
    for o in design.rootComponent.occurrences:
        c = o.component
        print(c.name, [(b.name, round(b.volume, 2)) for b in c.bRepBodies] if c.bRepBodies.count < 5 else c.bRepBodies.count)
    print("overlap mm3:", overlaps(design))
    loose = {}
    for c in design.allComponents:
        for s in c.sketches:
            if not s.isFullyConstrained:
                loose.setdefault(c.name, []).append(s.name)
    print("not fully constrained:", loose)
    par = design.userParameters
    for test in TESTS:
        old = {n: par.itemByName(n).expression for n in test}
        for n, e in test.items():
            par.itemByName(n).expression = e
        adsk_events()
        print(test, "sick", sick(design), "case bodies", design.rootComponent.occurrences.item(0).component.bRepBodies.count, "overlap", overlaps(design))
        for n, e in old.items():
            par.itemByName(n).expression = e
    adsk_events()
    print("restored, sick", sick(design))


def adsk_events():
    import adsk
    adsk.doEvents()
