"""Minimal 2.5D solid modeller: rectilinear slabs + through-thickness convex holes -> watertight STL."""
import numpy as np, math, struct
from collections import defaultdict

EPS = 1e-9

def cross2(ax, ay, bx, by):
    return ax * by - ay * bx

def poly_area(p):
    p = np.asarray(p)
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))

def pt_in_poly(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside

def _seg_blocked(a, b, E0, E1, V):
    """True if open segment a-b properly crosses any edge E0->E1 or passes through any vertex in V."""
    a = np.asarray(a); b = np.asarray(b)
    d = b - a
    def orient(p):
        return d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])
    o1 = orient(E0); o2 = orient(E1)
    e = E1 - E0
    o3 = e[:, 0] * (a[1] - E0[:, 1]) - e[:, 1] * (a[0] - E0[:, 0])
    o4 = e[:, 0] * (b[1] - E0[:, 1]) - e[:, 1] * (b[0] - E0[:, 0])
    tol = 1e-7
    proper = (o1 * o2 < -tol) & (o3 * o4 < -tol)
    if proper.any():
        return True
    # vertices lying on the open segment
    ov = orient(V)
    tt = ((V[:, 0] - a[0]) * d[0] + (V[:, 1] - a[1]) * d[1]) / (d @ d)
    on = (np.abs(ov) < 1e-6) & (tt > 1e-6) & (tt < 1 - 1e-6)
    return bool(on.any())

def earclip(outer, holes):
    """outer CCW list of (x,y); holes CW lists. Returns list of triangles (3 pts each), CCW."""
    pts = [tuple(p) for p in outer]
    holes = [[tuple(p) for p in h] for h in holes]
    expected = poly_area(pts) + sum(poly_area(h) for h in holes)
    holes.sort(key=lambda h: -max(p[0] for p in h))
    for hn, h in enumerate(holes):
        hi = max(range(len(h)), key=lambda i: (h[i][0], -abs(h[i][1])))
        a = h[hi]
        P = np.array(pts)
        E0 = np.vstack([P, np.array(h)]); E1 = np.vstack([np.roll(P, -1, axis=0), np.roll(np.array(h), -1, axis=0)])
        V = E0
        counts = defaultdict(int)
        for p in pts: counts[p] += 1
        cand = [i for i, p in enumerate(pts) if p[0] > a[0] + 1e-9 and counts[p] == 1]
        cand.sort(key=lambda i: (pts[i][0] - a[0]) ** 2 + (pts[i][1] - a[1]) ** 2)
        chosen = None
        for c in cand:
            if not _seg_blocked(a, pts[c], E0, E1, V):
                chosen = c; break
        if chosen is None:
            raise RuntimeError("no bridge found")
        c = chosen
        pts = pts[:c + 1] + h[hi:] + h[:hi + 1] + pts[c:]
    n = len(pts)
    P = np.array(pts, dtype=float)
    prv = list(range(-1, n - 1)); prv[0] = n - 1
    nxt = list(range(1, n + 1)); nxt[-1] = 0
    active = np.ones(n, bool)
    tris = []
    remaining = n
    i = 0
    stall = 0
    while remaining > 3:
        a, b, c = prv[i], i, nxt[i]
        ax, ay = P[a]; bx, by = P[b]; cx, cy = P[c]
        cr = cross2(bx - ax, by - ay, cx - bx, cy - by)
        ok = False
        if cr > 1e-9:
            m = active.copy(); m[[a, b, c]] = False
            Q = P[m]
            d1 = (bx - ax) * (Q[:, 1] - ay) - (by - ay) * (Q[:, 0] - ax)
            d2 = (cx - bx) * (Q[:, 1] - by) - (cy - by) * (Q[:, 0] - bx)
            d3 = (ax - cx) * (Q[:, 1] - cy) - (ay - cy) * (Q[:, 0] - cx)
            inside = (d1 > -1e-9) & (d2 > -1e-9) & (d3 > -1e-9)
            if inside.any():
                # ignore points coincident with the triangle corners
                Qi = Q[inside]
                same = np.zeros(len(Qi), bool)
                for (px, py) in ((ax, ay), (bx, by), (cx, cy)):
                    same |= (np.abs(Qi[:, 0] - px) < 1e-9) & (np.abs(Qi[:, 1] - py) < 1e-9)
                ok = bool(same.all())
            else:
                ok = True
        if ok:
            tris.append((pts[a], pts[b], pts[c]))
            active[b] = False
            nxt[a] = c; prv[c] = a
            remaining -= 1
            i = a
            stall = 0
        else:
            i = nxt[i]
            stall += 1
            if stall > remaining + 2:
                break
    if remaining == 3:
        a, b, c = prv[i], i, nxt[i]
        if cross2(P[b][0] - P[a][0], P[b][1] - P[a][1], P[c][0] - P[b][0], P[c][1] - P[b][1]) > 1e-9:
            tris.append((pts[a], pts[b], pts[c]))
    got = sum(poly_area(t) for t in tris)
    if abs(got - expected) > 1e-4 * max(1, abs(expected)):
        raise RuntimeError(f"earclip area mismatch {got} vs {expected}")
    return tris

def circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def stadium(cx, cy, length, width, ang, n=18):
    """Stadium (slot) of total length, width, axis angle ang (rad). CCW."""
    r = width / 2; h = length / 2 - r
    pts = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n
        pts.append((h + r * math.cos(t), r * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 + math.pi * i / n
        pts.append((-h + r * math.cos(t), r * math.sin(t)))
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

class Part:
    def __init__(self, name):
        self.name = name; self.ops = []; self.holes = []; self.extra = [set(), set(), set()]
    def add(self, x0, x1, y0, y1, t0, t1): self.ops.append((True, x0, x1, y0, y1, t0, t1))
    def cut(self, x0, x1, y0, y1, t0, t1): self.ops.append((False, x0, x1, y0, y1, t0, t1))
    def hole(self, poly):
        assert poly_area(poly) > 0
        self.holes.append([(round(x, 6), round(y, 6)) for x, y in poly])
    def lines(self, axis, *vals): self.extra[axis].update(vals)

    def grid(self):
        xs = set(self.extra[0]); ys = set(self.extra[1]); ts = set(self.extra[2])
        for _, x0, x1, y0, y1, t0, t1 in self.ops:
            xs.update((x0, x1)); ys.update((y0, y1)); ts.update((t0, t1))
        r = lambda s: np.array(sorted(set(round(v, 6) for v in s)))
        self.xs, self.ys, self.ts = r(xs), r(ys), r(ts)
        occ = np.zeros((len(self.xs) - 1, len(self.ys) - 1, len(self.ts) - 1), bool)
        ix = lambda arr, v: int(np.searchsorted(arr, round(v, 6)))
        for a, x0, x1, y0, y1, t0, t1 in self.ops:
            occ[ix(self.xs, x0):ix(self.xs, x1), ix(self.ys, y0):ix(self.ys, y1), ix(self.ts, t0):ix(self.ts, t1)] = a
        self.occ = occ
        self.XC = (self.xs[:-1] + self.xs[1:]) / 2
        self.YC = (self.ys[:-1] + self.ys[1:]) / 2
        self.TC = (self.ts[:-1] + self.ts[1:]) / 2
        return occ

    def build(self, mask=None):
        """Return triangle array (n,3,3) for occupancy & mask."""
        occ = self.grid()
        if mask is not None:
            occ = occ & mask(self.XC[:, None, None], self.YC[None, :, None], self.TC[None, None, :])
        xs, ys, ts = self.xs, self.ys, self.ts
        nx, ny, nt = occ.shape
        T = []
        def quad(a, b, c, d):
            T.append((a, b, c)); T.append((a, c, d))
        pad = np.zeros((nx + 2, ny + 2, nt + 2), bool); pad[1:-1, 1:-1, 1:-1] = occ
        # side faces
        for i in range(nx):
            for j in range(ny):
                for k in range(nt):
                    if not occ[i, j, k]: continue
                    x0, x1, y0, y1, t0, t1 = xs[i], xs[i + 1], ys[j], ys[j + 1], ts[k], ts[k + 1]
                    if not pad[i, j + 1, k + 1]:  # -x
                        quad((x0, y0, t0), (x0, y0, t1), (x0, y1, t1), (x0, y1, t0))
                    if not pad[i + 2, j + 1, k + 1]:  # +x
                        quad((x1, y0, t0), (x1, y1, t0), (x1, y1, t1), (x1, y0, t1))
                    if not pad[i + 1, j, k + 1]:  # -y
                        quad((x0, y0, t0), (x1, y0, t0), (x1, y0, t1), (x0, y0, t1))
                    if not pad[i + 1, j + 2, k + 1]:  # +y
                        quad((x0, y1, t0), (x0, y1, t1), (x1, y1, t1), (x1, y1, t0))
        # holes -> dirty cells
        dirty = np.zeros((nx, ny), bool)
        hinfo = []
        for h in self.holes:
            hx = [p[0] for p in h]; hy = [p[1] for p in h]
            i0 = int(np.searchsorted(xs, min(hx) - 0.5, 'right')) - 1; i1 = int(np.searchsorted(xs, max(hx) + 0.5, 'left'))
            j0 = int(np.searchsorted(ys, min(hy) - 0.5, 'right')) - 1; j1 = int(np.searchsorted(ys, max(hy) + 0.5, 'left'))
            assert i0 >= 0 and j0 >= 0 and i1 <= nx and j1 <= ny, "hole outside part"
            prof = occ[i0, j0, :]
            blk = occ[i0:i1, j0:j1, :]
            assert (blk == prof[None, None, :]).all(), f"{self.name}: hole straddles a feature edge at {h[0]}"
            if not prof.any(): continue
            dirty[i0:i1, j0:j1] = True
            hinfo.append((h, i0, j0, prof))
            for k in range(nt):
                if prof[k]:
                    t0, t1 = ts[k], ts[k + 1]
                    n = len(h)
                    for q in range(n):
                        p, r = h[q], h[(q + 1) % n]
                        quad((p[0], p[1], t0), (p[0], p[1], t1), (r[0], r[1], t1), (r[0], r[1], t0))
        # caps
        for k in range(nt + 1):
            below = pad[1:-1, 1:-1, k]; above = pad[1:-1, 1:-1, k + 1]
            t = ts[k]
            for S, up in ((below & ~above, True), (above & ~below, False)):
                if not S.any(): continue
                tris2 = []
                clean = S & ~dirty
                for i, j in zip(*np.nonzero(clean)):
                    a, b, c, d = (xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])
                    tris2.append((a, b, c)); tris2.append((a, c, d))
                D = S & dirty
                if D.any():
                    loops = trace_loops(D, xs, ys)
                    outers = [l for l in loops if poly_area(l) > 0]
                    inners = [l for l in loops if poly_area(l) < 0]
                    hs = [h[::-1] for (h, i0, j0, prof) in hinfo if D[i0, j0]]
                    groups = [[] for _ in outers]
                    for l in inners + hs:
                        # test a point slightly inside: use the midpoint of first edge nudged is overkill; use vertex
                        px = (l[0][0] + l[1][0]) / 2; py = (l[0][1] + l[1][1]) / 2
                        for gi, o in enumerate(outers):
                            if pt_in_poly((px, py), o) or len(outers) == 1:
                                groups[gi].append(l); break
                        else:
                            raise RuntimeError("orphan hole")
                    for o, g in zip(outers, groups):
                        tris2 += earclip(o, g)
                for a, b, c in tris2:
                    if up: T.append(((a[0], a[1], t), (b[0], b[1], t), (c[0], c[1], t)))
                    else: T.append(((a[0], a[1], t), (c[0], c[1], t), (b[0], b[1], t)))
        return np.array(T, dtype=float)

def trace_loops(D, xs, ys):
    nx, ny = D.shape
    P = np.zeros((nx + 2, ny + 2), bool); P[1:-1, 1:-1] = D
    out = defaultdict(list)
    for i, j in zip(*np.nonzero(D)):
        a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
        if not P[i + 1, j]: out[a].append(b)
        if not P[i + 2, j + 1]: out[b].append(c)
        if not P[i + 1, j + 2]: out[c].append(d)
        if not P[i, j + 1]: out[d].append(a)
    loops = []
    while out:
        start = next(iter(out))
        cur = start; prev = None; loop = []
        while True:
            loop.append(cur)
            cands = out[cur]
            if len(cands) == 1 or prev is None:
                nx_ = cands[0]
            else:
                din = (cur[0] - prev[0], cur[1] - prev[1])
                nx_ = max(cands, key=lambda q: cross2(din[0], din[1], q[0] - cur[0], q[1] - cur[1]))
            cands.remove(nx_)
            if not cands: del out[cur]
            prev, cur = cur, nx_
            if cur == start and (start not in out or True):
                break
        loops.append([(float(xs[i]), float(ys[j])) for i, j in loop])
    return loops

def prism(outer, holes, h):
    """Extrude polygon (CCW outer, CCW holes list) along z by h. Returns triangles."""
    T = []
    cap = earclip(outer, [hh[::-1] for hh in holes])
    for a, b, c in cap:
        T.append(((a[0], a[1], h), (b[0], b[1], h), (c[0], c[1], h)))
        T.append(((a[0], a[1], 0), (c[0], c[1], 0), (b[0], b[1], 0)))
    def wall(loop):
        n = len(loop)
        for q in range(n):
            p, r = loop[q], loop[(q + 1) % n]
            a, b, c, d = (p[0], p[1], 0), (r[0], r[1], 0), (r[0], r[1], h), (p[0], p[1], h)
            T.append((a, b, c)); T.append((a, c, d))
    wall(outer)
    for hh in holes: wall(hh[::-1])
    return np.array(T, dtype=float)

def check(T, name):
    """Watertight + orientation check. Returns volume (mm^3)."""
    V = np.round(T, 5)
    edges = defaultdict(int)
    for tri in V:
        k = [tuple(p) for p in tri]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edges[(k[a], k[b])] += 1
    bad = 0
    for (a, b), n in edges.items():
        if n != 1 or edges.get((b, a), 0) != 1: bad += 1
    vol = float(np.sum(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2]))) / 6)
    if bad or vol <= 0:
        raise RuntimeError(f"{name}: {bad} bad edges, volume {vol}")
    return vol

def flip(T):
    """Rotate 180 deg about X so the other face is down."""
    T = T.copy(); T[:, :, 1] *= -1; T[:, :, 2] *= -1
    return T

def write_stl(T, path):
    T = T - T.reshape(-1, 3).min(axis=0)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1
    n = n / ln[:, None]
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'] = n; rec['v'] = T
    with open(path, 'wb') as f:
        f.write(b'feeder box'.ljust(80, b' ')); f.write(struct.pack('<I', len(T))); f.write(rec.tobytes())
    return T.reshape(-1, 3).max(axis=0)
