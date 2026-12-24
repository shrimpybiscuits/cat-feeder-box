import math, os, numpy as np
from geom import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stl'); os.makedirs(OUT, exist_ok=True)
L, W, H = 420.0, 260.0, 300.0      # outer box
TH = 10.0                          # wall thickness
C = 0.2                            # groove clearance per side
GD = 5.2                           # groove depth
LAP = 16.0
WL, WHT = 400.0, 290.0             # side wall length / wall height
FW = 250.0                         # front/back wall width

def split1(s0, axis='x'):
    """Two-piece half-lap split at s0..s0+LAP. Returns (maskA outer-extended, maskB)."""
    def A(x, y, t):
        v = x if axis == 'x' else y
        return np.where(t < TH / 2, v < s0 + LAP, v < s0) & (y == y) & (x == x)
    return A, (lambda x, y, t: ~A(x, y, t))

# ---------------- plates ----------------
def plate(name):
    p = Part(name)
    p.add(0, L, 0, W, 0, TH)
    g0 = TH - GD
    p.cut(5 - C, 15 + C, 5 - C, 255 + C, g0, TH)          # back wall groove
    p.cut(405 - C, 415 + C, 5 - C, 255 + C, g0, TH)       # front wall groove
    p.cut(10 - C, 410 + C, 10 - C, 20 + C, g0, TH)        # side grooves
    p.cut(10 - C, 410 + C, 240 - C, 250 + C, g0, TH)
    p.lines(2, TH / 2)
    return p

bottom = plate('bottom')
bottom.cut(0, 240, 35, 225, 1, TH)                         # 1 mm skin under feed tray + RFID pad
BS = 245.0
bottom.lines(0, BS, BS + LAP)

top = plate('top')
TS = 202.0
top.lines(0, TS, TS + LAP)
bar = 8.0
for x0, x1 in ((25, 195), (225, 395)):
    w = (x1 - x0 - 3 * bar) / 4
    hh = (210 - 4 * bar) / 5
    for a in range(4):
        for b in range(5):
            xa = x0 + a * (w + bar); ya = 25 + b * (hh + bar)
            top.cut(xa, xa + w, ya, ya + hh, 0, TH)

# ---------------- front / back walls (u = width, v = height, t=0 outer face) ----------------
VS = 240.0
def endwall(name):
    p = Part(name)
    p.add(0, FW, 0, WHT, 0, TH)
    p.cut(5 - C, 15 + C, 0, WHT, TH - GD, TH)
    p.cut(235 - C, 245 + C, 0, WHT, TH - GD, TH)
    p.lines(1, VS, VS + LAP); p.lines(2, TH / 2)
    return p

# Wall height v = height above the ground - 5 mm (the walls sit 5 mm down in the floor groove).
DO_V1 = 285.0                      # top of both openings: 290 mm above the ground, level with the lid's underside
EX_V0 = 35.0                       # bottom of the side exit (wall stays below it)
AX = DO_V1 - 6.0                   # exit hinge axis height
ROD_SLOT, ROD_IN = 3.4, 15.0       # hinge bar slot width (3 mm rod) and length into the wall on each side
front = endwall('front')
front.cut(55, 195, 0, DO_V1, 0, TH)                        # open entry: two legs, joined by a 5 mm strip in the lid groove
back = endwall('back')
back.cut(30, 220, 0, 140, 0, TH)                           # feeder opening

# ---------------- side walls ----------------
US = 135.0
EX_U0, EX_U1 = 160.0, 300.0

def pattern(p, keepouts, area=(0, WL, 0, WHT), border=16.0, origin=(WL / 2, WHT / 2)):
    """Circle-and-oval pattern inside area (u0, u1, v0, v1); origin is the pattern centre."""
    ax0, ax1, ay0, ay1 = area
    d = (math.cos(-math.pi / 4), math.sin(-math.pi / 4))   # oval axis "\"
    nrm = (-d[1], d[0])
    def ok(poly):
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        if x0 < ax0 + border or x1 > ax1 - border or y0 < ay0 + border or y1 > ay1 - border: return False
        for (a, b, c, e) in keepouts:
            if x1 > a and x0 < b and y1 > c and y0 < e: return False
        return True
    n = 0
    for row in range(-12, 13):
        for k in range(-12, 13):
            for kind in (0, 1):
                s = row * 55.0 + k * 110.0 + kind * 55.0
                cx = origin[0] + s * d[0] + row * 40.0 * nrm[0]
                cy = origin[1] + s * d[1] + row * 40.0 * nrm[1]
                if not (ax0 - 40 < cx < ax1 + 40 and ay0 - 40 < cy < ay1 + 40): continue
                opts = ([stadium(cx, cy, 60, 30, -math.pi / 4)] if kind == 0 else []) + [circle(cx, cy, 15), circle(cx, cy, 9, 28)]
                for poly in opts:
                    if ok(poly):
                        p.hole(poly); n += 1; break
    return n

def sidewall(name, exit_):
    p = Part(name)
    p.add(0, WL, 0, WHT, 0, TH)
    p.lines(0, US, US + LAP); p.lines(1, VS, VS + LAP); p.lines(2, TH / 2)
    keep = [(US - 5, US + LAP + 5, 0, WHT), (0, WL, VS - 5, VS + LAP + 5)]
    if exit_:
        p.cut(EX_U0, EX_U1, EX_V0, DO_V1, 0, TH)
        # hinge bar slots, open on the inside face so the bar goes in with the walls already up
        p.cut(EX_U0 - ROD_IN, EX_U0, AX - ROD_SLOT / 2, AX + ROD_SLOT / 2, TH / 2 - ROD_SLOT / 2, TH)
        p.cut(EX_U1, EX_U1 + ROD_IN, AX - ROD_SLOT / 2, AX + ROD_SLOT / 2, TH / 2 - ROD_SLOT / 2, TH)
        p.add(200, 260, 23, 45, TH, TH + 5)                     # inward-swing stop on inside face
        keep += [(EX_U0 - 10, EX_U1 + 10, EX_V0 - 10, DO_V1 + 10), (195, 265, 15, 50), (EX_U0 - ROD_IN - 7, EX_U1 + ROD_IN + 7, AX - 7, AX + 7)]
    n = pattern(p, keep)
    print(name, 'pattern holes:', n)
    return p

side_exit = sidewall('side_exit', True)
side_plain = sidewall('side_plain', False)

def side_masks():
    s0, s1, v0, v1 = US, US + LAP, VS, VS + LAP
    def mk(fo, fi):
        return lambda x, y, t: np.where(t < TH / 2, fo(x, y), fi(x, y)) & (t == t)
    ctr = lambda x, y: (x > s0) & (x < s1) & (y > v0) & (y < v1)
    LT = mk(lambda x, y: (x < s1) & (y > v0), lambda x, y: (x < s0) & (y > v1))
    RB = mk(lambda x, y: (x > s0) & (y < v1) & ~ctr(x, y), lambda x, y: (x > s1) & (y < v0))
    LB = mk(lambda x, y: (x < s0) & (y < v0), lambda x, y: (x < s1) & (y < v1))
    RT = mk(lambda x, y: (x > s1) & (y > v1), lambda x, y: (x > s0) & (y > v0) & ~ctr(x, y))
    return {'back-bottom': (LB, True), 'back-top': (LT, False), 'front-bottom': (RB, False), 'front-top': (RT, True)}

# ---------------- side exit flap ----------------
FL_W, FL_GAP = 136.0, 2.0          # flap width, gap under it and at each side
FL_BORDER = 12.0                   # solid edge around the flap
def door():
    """Slotted panel (Part) joined to a hinge barrel (extruded profile) along the line v = vj."""
    hgt = AX - (EX_V0 + FL_GAP)     # axis above door bottom
    vj = hgt - 10.0
    # hinge barrel: (t, v) profile extruded across the width
    prof = [(0, vj), (TH, vj), (TH, hgt)]
    for i in range(1, 24):
        a = math.pi * i / 24
        prof.append((TH / 2 + 5 * math.cos(a), hgt + 5 * math.sin(a)))
    prof.append((0, hgt))
    B = prism(prof, [circle(TH / 2, hgt, 1.9, 24)], FL_W)
    B = np.stack([B[:, :, 2], B[:, :, 1], B[:, :, 0]], axis=2)[:, ::-1, :]   # (t, v, w) -> (w, v, t)
    # panel: same pattern as the walls, lined up with the wall around it
    p = Part('flap')
    p.add(0, FL_W, 0, vj, 0, TH)
    n = pattern(p, [], area=(0, FL_W, 0, hgt), border=FL_BORDER,
                origin=(WL / 2 - (EX_U0 + FL_GAP), WHT / 2 - (EX_V0 + FL_GAP)))
    print('flap pattern holes:', n)
    P = p.build()
    # drop the face the two pieces share, so the result is one closed solid
    keep = lambda T: T[~(np.abs(T[:, :, 1] - vj) < 1e-6).all(axis=1)]
    assert len(P) - len(keep(P)) == 2 and len(B) - len(keep(B)) == 2
    return np.concatenate([keep(P), keep(B)])

def porch():
    # profile: x = distance out from front wall face, z = height above the ground
    outer = [(5.3, 0), (59, 0), (59, 6), (25, 40), (0, 40), (0, 10.3), (5.3, 10.3)]
    k = 65 - 2 * math.sqrt(2)
    inner = [(7.3, 2), (57, 2), (57, k - 57), (k - 38, 38), (3, 38), (3, 12.3), (7.3, 12.3)]
    return prism(outer, [inner], 150.0)

# ---------------- export ----------------
report = []
def export(T, fname, flipit=False):
    vol = check(T, fname)
    if flipit: T = flip(T)
    size = write_stl(T, os.path.join(OUT, fname))
    assert size[0] <= 268 and size[1] <= 268, (fname, size)
    report.append((fname, size, vol, len(T)))

def export_split(p, fname, s0, axis):
    A, B = split1(s0, axis)
    full = check(p.build(), p.name)
    TA = p.build(A); TB = p.build(B)
    va = check(TA, fname + 'A'); vb = check(TB, fname + 'B')
    assert abs(va + vb - full) < 1e-3 * full, (va, vb, full)
    return TA, TB

if __name__ == '__main__':
    a, b = export_split(bottom, 'bottom', BS, 'x'); export(a, '01_bottom_back-half.stl'); export(b, '02_bottom_front-half.stl', True)
    a, b = export_split(top, 'top', TS, 'x'); export(a, '03_top_back-half.stl'); export(b, '04_top_front-half.stl', True)
    a, b = export_split(front, 'front', VS, 'y'); export(a, '05_front-wall_legs.stl'); export(b, '06_front-wall_upper.stl', True)
    a, b = export_split(back, 'back', VS, 'y'); export(a, '07_back-wall_lower.stl'); export(b, '08_back-wall_upper.stl', True)
    n = 9
    for p, lab in ((side_exit, 'side-wall-with-exit'), (side_plain, 'side-wall-plain')):
        full = check(p.build(), p.name); tot = 0
        occ = p.grid(); cnt = np.zeros(occ.shape, int)
        for nm, (m, fl) in side_masks().items():
            cnt += m(p.XC[:, None, None], p.YC[None, :, None], p.TC[None, None, :]) & (p.TC[None, None, :] < TH)
            T = p.build(m); tot += check(T, nm)
            export(T, f'{n:02d}_{lab}_{nm}.stl', fl); n += 1
        assert (cnt[:, :, p.TC < TH] == 1).all()
        assert abs(tot - full) < 1e-3 * full, (tot, full)
    export(door(), f'{n:02d}_side-exit-flap_print-1.stl')
    export(porch(), f'{n+1:02d}_porch_coil-housing.stl')
    tv = 0
    for f, s, v, nt in report:
        tv += v
        print(f"{f:48s} {s[0]:6.1f} x {s[1]:6.1f} x {s[2]:5.1f} mm  {v/1000:7.1f} cm3  {nt} tris")
    print('total cm3', tv / 1000)
