"""Line drawings with hidden lines removed, from the geometry in build/cad.json. All lengths in mm."""
import numpy as np


def basis(look, up):
    d = np.array(look, float) / np.linalg.norm(look)
    r = np.cross(d, up)
    r /= np.linalg.norm(r)
    return np.array([r, np.cross(r, d), d])  # right, up, away from the viewer


def render(items, look, up=(0, 0, 1), px=0.2):
    """items: (body, offset, colour or None). Return image, extent and visible lines in view coordinates."""
    m = basis(look, up)
    meshes = []
    for body, off, col in items:
        p = (np.array(body["xyz"]).reshape(-1, 3) + off) @ m.T
        meshes.append((p, np.array(body["tri"]).reshape(-1, 3), col))
    allp = np.vstack([q[0] for q in meshes])
    lo, hi = allp.min(0)[:2] - 1, allp.max(0)[:2] + 1
    w, h = np.ceil((hi - lo) / px).astype(int)
    z = np.full((h, w), np.inf)
    img = np.ones((h, w, 3))
    owner = np.full((h, w), -1)
    light = np.array([-.35, .5, -.8]) / np.linalg.norm([-.35, .5, -.8])
    for k, (p, tri, col) in enumerate(meshes):
        q = p.copy()
        q[:, :2] = (q[:, :2] - lo) / px - .5
        t = q[tri]
        n = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        shade = .62 + .38 * np.abs(n @ light)
        a0 = np.maximum(np.floor(t[:, :, :2].min(1)), 0).astype(int)
        a1 = np.minimum(np.ceil(t[:, :, :2].max(1)), [w - 1, h - 1]).astype(int)
        for i in range(len(t)):
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t[i]
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            x, y = np.arange(a0[i, 0], a1[i, 0] + 1), np.arange(a0[i, 1], a1[i, 1] + 1)[:, None]
            u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det
            v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
            d = az + u * (bz - az) + v * (cz - az)
            win = (slice(a0[i, 1], a1[i, 1] + 1), slice(a0[i, 0], a1[i, 0] + 1))
            hit = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (d < z[win])
            z[win][hit] = d[hit]
            owner[win][hit] = k
            if col is not None:
                img[win][hit] = np.array(col) * shade[i]
    # outline where the depth jumps (cylinders have no edges there)
    f = np.where(np.isinf(z), 1e4, z)
    jump = np.zeros_like(z, bool)
    for axis in (0, 1):
        g = np.abs(np.diff(f, 2, axis=axis))
        hit = g > max(.5, 6 * px)
        if axis == 0:
            jump[1:-1] |= hit
        else:
            jump[:, 1:-1] |= hit
    img[jump] = .15
    # visible parts of the edges
    pad = np.pad(z, 1, mode="edge")
    far = np.max([pad[1 + i:h + 1 + i, 1 + j:w + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)
    lines = []
    for body, off, _ in items:
        for e in body["edges"]:
            p = (np.array(e) + off) @ m.T
            seg = [p[:1]]
            for a, b in zip(p[:-1], p[1:]):
                k = max(1, int(np.ceil(np.linalg.norm(b - a) / .6)))
                seg.append(a + (b - a) * (np.arange(1, k + 1) / k)[:, None])
            p = np.vstack(seg)
            ij = np.clip(np.round((p[:, :2] - lo) / px - .5).astype(int), 0, [w - 1, h - 1])
            see = p[:, 2] <= far[ij[:, 1], ij[:, 0]] + .15
            start = None
            for k, s in enumerate(np.append(see, False)):
                if s and start is None:
                    start = k
                elif not s and start is not None:
                    if k - start > 1:
                        lines.append(p[start:k, :2])
                    start = None
    alpha = np.where(np.isinf(z) & ~jump, 0., 1.)
    return dict(img=np.dstack([img, alpha]), ext=(lo[0], hi[0], lo[1], hi[1]), lines=lines, m=m)


def loops(strokes, axes):
    """Chain the curves of a section into closed polygons."""
    left = [np.array(s)[:, axes] for s in strokes]
    out = []
    while left:
        p = left.pop()
        go = True
        while go and np.linalg.norm(p[0] - p[-1]) > .02:
            go = False
            for k, q in enumerate(left):
                for r in (q, q[::-1]):
                    if np.linalg.norm(p[-1] - r[0]) < .02:
                        p, go = np.vstack([p, r[1:]]), True
                        left.pop(k)
                        break
                if go:
                    break
        out.append(p)
    return out
