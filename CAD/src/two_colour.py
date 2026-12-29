"""Join the printed parts with their second colour: one object with two parts each, lying ready on the bed.

export/gehaeuse-mit-schrift.3mf (top face down) and export/tasten-mit-symbol.3mf (both caps, symbol up).
export/kleinteile.3mf is one plate with everything except case and bottom plate: both caps and the display retainer.

    python CAD/src/two_colour.py        after console_export.py
Give the second part of each object the second filament in the slicer. Checks the meshes before writing.
"""
import pathlib
import zipfile

import numpy as np

EXPORT = pathlib.Path(__file__).resolve().parents[1] / "export"


def load(path):
    """Binary STL as unique points and triangles."""
    raw = path.read_bytes()
    n = int.from_bytes(raw[80:84], "little")
    t = np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)["v"].astype(float)
    pts, idx = np.unique(np.round(t.reshape(-1, 3), 4), axis=0, return_inverse=True)
    tri = idx.reshape(-1, 3)
    return pts, tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]


def is_closed(tri):
    e = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    a, b = {tuple(q) for q in e}, {tuple(q[::-1]) for q in e}
    return len(a) == len(e) and a == b


def top_normal(pts, tri):
    """Normal of the sloped top: the largest group of upward faces of the letters."""
    c = np.cross(pts[tri[:, 1]] - pts[tri[:, 0]], pts[tri[:, 2]] - pts[tri[:, 0]])
    area = np.linalg.norm(c, axis=1)
    up = c[:, 2] > .9 * area
    s = c[up].sum(axis=0)
    return s / np.linalg.norm(s)


def side(pts, tri, sign):
    """Only the triangles left (-1) or right (1) of the middle."""
    tri = tri[(pts[tri][:, :, 0] * sign > 0).all(axis=1)]
    used, idx = np.unique(tri, return_inverse=True)
    return pts[used], idx.reshape(-1, 3)


def place(body, inlay, face_down):
    """Turn both about X until the top is level, looking down or up, and put them on the bed at the origin."""
    _, ny, nz = top_normal(*inlay)
    s = -1 if face_down else 1
    turn = np.array([[1, 0, 0], [0, s * nz, -s * ny], [0, s * ny, s * nz]])
    body, inlay = (body[0] @ turn.T, body[1]), (inlay[0] @ turn.T, inlay[1])
    low = body[0].min(axis=0)
    body, inlay = (body[0] - low, body[1]), (inlay[0] - low, inlay[1])
    assert is_closed(body[1]) and is_closed(inlay[1]), "mesh is open"
    f = min if face_down else max
    assert abs(f(body[0][:, 2]) - f(inlay[0][:, 2])) < .002, "inlay is not flush"
    return body, inlay


def lay_flat(pts, tri):
    """A part of one colour, turned like the caps and put on the bed at the origin."""
    _, ny, nz = top_normal(pts, tri)
    pts = pts @ np.array([[1, 0, 0], [0, nz, -ny], [0, ny, nz]]).T
    pts = pts - pts.min(axis=0)
    assert is_closed(tri), "mesh is open"
    return pts, tri


def write(file, objects):
    """objects: (name, body, inlay name, inlay, x, y on the bed); inlay None for one colour"""
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="de" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<resources>\n'
           '<basematerials id="100"><base name="Grundfarbe" displaycolor="#808080FF"/><base name="Zweite Farbe" displaycolor="#FFFFFFFF"/></basematerials>\n']
    items, num = [], 0
    for name, body, inlay_name, inlay, x, y in objects:
        parts = [(name, body)] + ([(inlay_name, inlay)] if inlay else [])
        for k, (part, (p, t)) in enumerate(parts):
            num += 1
            out.append('<object id="%d" name="%s" type="model" pid="100" pindex="%d"><mesh><vertices>' % (num, part, k))
            out += ['<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(q) for q in p]
            out.append("</vertices><triangles>")
            out += ['<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in t]
            out.append("</triangles></mesh></object>\n")
            print(file, part, len(t), "triangles, z %.2f to %.2f" % (p[:, 2].min(), p[:, 2].max()))
        if inlay:
            num += 1
            out.append('<object id="%d" name="%s" type="model"><components><component objectid="%d"/><component objectid="%d"/></components></object>\n' % (num, name, num - 2, num - 1))
        items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0"/>' % (num, x, y))
    out.append("</resources>\n<build>%s</build>\n</model>\n" % "".join(items))
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        "3D/3dmodel.model": "".join(out)}
    with zipfile.ZipFile(EXPORT / file, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), text, zipfile.ZIP_DEFLATED)


def main():
    case, letters = place(load(EXPORT / "gehaeuse.stl"), load(EXPORT / "beschriftung.stl"), True)
    write("gehaeuse-mit-schrift.3mf", [("Gehaeuse", case, "Beschriftung", letters, 28, 28)])
    signs, caps = load(EXPORT / "symbole.stl"), []
    for name, file, sign in (("Taste Ein-Aus", "taste-ein-aus.stl", -1), ("Taste Speicher", "taste-speicher.stl", 1)):
        cap, inlay = place(load(EXPORT / file), side(*signs, sign), False)
        caps.append((name, cap, name + " Symbol", inlay, 117.5 + 17.5 * sign, 117.5))
    write("tasten-mit-symbol.3mf", caps)
    holder = lay_flat(*load(EXPORT / "displayhalter.stl"))
    write("kleinteile.3mf", caps + [("Displayhalter", holder, None, None, 104.5, 95)])


if __name__ == "__main__":
    main()
