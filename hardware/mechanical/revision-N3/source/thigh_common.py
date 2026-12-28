"""VacuPed thigh and knee joint, first drawn in revision M, reused by N3. CadQuery source, mm.
Thigh frame: origin on the knee axis in the leg plane, z to the hip axis (0,y,220), y outboard, flexion toward -x. Rear-left leg as drawn;
front legs mirror x, right legs mirror y. Knee drive (KFE) axis at (0,y,114), its mounting faces at y 46 (front) and 92.2 (rear).
"""

import cadquery as cq
import math

P = dict(
    knee_y0=32.8,
    knee_y1=38.8,
    jog=(34.0, 34.0),
    jog_len=16.0,
    mid_y0=35.2,
    bend_r=4.0,
    flare=30.0,
    flare_z=172.0,
    ring_y0=41.0,
    ring_y1=46.0,
    hip_y0=13.2,
    hip_y1=20.6,
    rear_y0=92.2,
    rear_y1=97.2,
    hip_r=20.5,
    hip_bore=9.0,
    bolt_r=2.25,
    hip_bolt_r=15.53,
    arm=(-11.0, 16.0),
    arm_in=((13.2, 196.0), (35.4, 161.0)),
    arm_out=((20.6, 210.0), (46.0, 173.0)),
    over=49.0,
    over_z=174.0,
    root_r=4.0,
    apex=8.0,
    guss=69.0,
    pad_y0=35.4,
    pad_deg=52.0,
    pad_ro=38.6,
    ring_r=39.0,
    ring_ri=28.0,
    rear_ri=28.8,
    kfe_z=114.0,
    kfe_bolt_r=32.0,
    lobe_r=6.2,
    scallop=2.6,
    boss_r=11.0,
    shaft_r=6.0,
    neck_r=5.0,
    strut=9.5,
    rear_strut=8.0,
    front_x=(-6.0, 31.0),
    rear_x=(-31.0, 25.0),
    arm_window=None,
)
HIPB = [
    (-14.1, 213.7),
    (-14.5, 225.5),
    (-5.5, 205.5),
    (-6.3, 234.1),
    (14.1, 226.3),
    (14.5, 214.5),
    (5.5, 234.5),
    (6.3, 205.9),
]
KB = [(32 * math.sin(math.radians(60 * i)), 114 + 32 * math.cos(math.radians(60 * i))) for i in range(6)]
NUB = [(32 * math.sin(math.radians(30 + 60 * i)), 114 + 32 * math.cos(math.radians(30 + 60 * i))) for i in range(6)]


def ext(w, y0, y1):
    return w.extrude(-(y1 - y0)).translate((0, y0, 0))  # XZ workplane extrudes toward -y


def cyl(x, z, r, y0, y1):
    return ext(cq.Workplane("XZ").center(x, z).circle(r), y0, y1)


def poly(pts, y0, y1):
    return ext(cq.Workplane("XZ").polyline(pts).close(), y0, y1)


def tangent(c0, r0, c1, r1, side):
    "outer tangent segment of two circles, side +1 right / -1 left when looking from c0 to c1"
    dx, dz = c1[0] - c0[0], c1[1] - c0[1]
    d = math.hypot(dx, dz)
    a = math.atan2(dz, dx)
    b = math.acos((r0 - r1) / d)
    t = a - side * b
    return (c0[0] + r0 * math.cos(t), c0[1] + r0 * math.sin(t)), (c1[0] + r1 * math.cos(t), c1[1] + r1 * math.sin(t))


def hull2(c0, r0, c1, r1, y0, y1):
    a, b = tangent(c0, r0, c1, r1, 1), tangent(c0, r0, c1, r1, -1)
    return poly([a[0], a[1], b[1], b[0]], y0, y1).union(cyl(*c0, r0, y0, y1)).union(cyl(*c1, r1, y0, y1))


def ring(p, y0, y1, ri, ro, skid=False):
    s = cyl(0, 114, ro, y0, y1)
    n = p["scallop"]  # shave the rim between bolts
    if n:
        for i in range(6):
            an = math.radians(30 + 60 * i)
            if skid and math.sin(an) < -0.2:
                continue
            if abs(math.sin(an)) < 0.6 and math.cos(an) * (1) < 0:
                pass
            c = (math.sin(an) * (ro + 60 - n), 114 + math.cos(an) * (ro + 60 - n))
            s = s.cut(cyl(c[0], c[1], 60, y0 - 1, y1 + 1))
    return s.cut(cyl(0, 114, ri, y0 - 1, y1 + 1))


def frame(p, y0, y1, xs, w, skid=False):
    "A-frame from the drive ring to the knee boss"
    s = hull2((0, 0), p["boss_r"], (0, 114), p["ring_r"], y0, y1)
    s = s.intersect(
        cq.Workplane()
        .box(xs[1] - xs[0], 400, 300, centered=(False, True, True))
        .translate((xs[0], 60, 0))
        .union(cyl(0, 0, p["boss_r"], y0, y1))
        .union(cyl(0, 114, p["ring_r"], y0, y1))
    )
    # window: offset inside the struts
    a, b = tangent((0, 0), p["boss_r"], (0, 114), p["ring_r"], 1), tangent(
        (0, 0), p["boss_r"], (0, 114), p["ring_r"], -1
    )
    return s, a, b


def window(p, xs, w, rin):
    "triangular opening between boss, ring and struts, with round corners"
    (R0, R1), (L0, L1) = sorted(
        [
            tangent((0, 0), p["boss_r"], (0, 114), p["ring_r"], 1),
            tangent((0, 0), p["boss_r"], (0, 114), p["ring_r"], -1),
        ],
        key=lambda q: -q[1][0],
    )

    def off(A, B, d):
        dx, dz = B[0] - A[0], B[1] - A[1]
        l = math.hypot(dx, dz)
        return (A[0] - d * dz / l, A[1] + d * dx / l), (B[0] - d * dz / l, B[1] + d * dx / l)

    r = off(R0, R1, w)
    lx = xs[0] + w if xs[0] > -20 else None
    l = off(L0, L1, -w) if lx is None else ((lx, 0), (lx, 100))
    X = lambda ln, z: ln[0][0] + (ln[1][0] - ln[0][0]) * (z - ln[0][1]) / (ln[1][1] - ln[0][1])
    z0, z1 = p["boss_r"] + rin, 114 - p["ring_r"] + 1.5 + rin * 0
    pts = [(X(l, z0), z0), (X(r, z0), z0), (X(r, z1 + 18), z1 + 18), (X(l, z1 + 18), z1 + 18)]
    if pts[1][0] - pts[0][0] < p["apex"]:  # struts meet above the boss
        import numpy as np

        for z0 in [z0 + 0.5 * i for i in range(80)]:
            if X(r, z0) - X(l, z0) >= p["apex"]:
                break
        pts = [(X(l, z0), z0), (X(r, z0), z0), (X(r, z1 + 18), z1 + 18), (X(l, z1 + 18), z1 + 18)]
    lim = xs[1] - w  # keep full strut width where the outline is trimmed
    if xs[1] < 30 and pts[2][0] > lim:
        zc = r[0][1] + (lim - r[0][0]) * (r[1][1] - r[0][1]) / (r[1][0] - r[0][0])
        pts = [pts[0], pts[1], (lim, zc), (lim, pts[2][1]), pts[3]]
    return pts


def soften(s, p, zr, yr, rs, xr=(-34, 34)):
    "round the inside corners where struts meet the drive ring, one at a time"
    k = 0
    pts = []
    for e in s.edges("|Y").vals():
        c = e.Center()
        if zr[0] < c.z < zr[1] and yr[0] < c.y < yr[1] and xr[0] < c.x < xr[1] and e.Length() > 2:
            pts.append((c.x, c.y, c.z))
    for c in pts:
        for r in rs:
            try:
                t = s.edges(cq.selectors.NearestToPointSelector(c)).fillet(r)
                v = t.val()
                if v.isValid() and len(t.solids().vals()) == 1 and v.Volume() > 0:
                    s = t
                    k += 1
                    break
            except Exception:
                pass
    soften.n = (k, len(pts))
    return s


def rear(p=P):
    y0, y1 = p["rear_y0"], p["rear_y1"]
    s, _, _ = frame(p, y0, y1, p["rear_x"], p["rear_strut"])
    w = (
        poly(window(p, p["rear_x"], p["rear_strut"], 5.0), y0 - 1, y1 + 1)
        .edges("|Y")
        .fillet(p["apex"] * 0.48)
        .cut(cyl(0, 114, p["ring_r"] - 0.2, y0 - 2, y1 + 2))
    )
    s = soften(s.cut(w), p, (70, 92), (y0, y1), (3.0, 2.0, 1.2)).cut(cyl(0, 114, p["rear_ri"], y0 - 1, y1 + 1))
    n = p["scallop"]
    if n:
        for i in (0, 1, 4, 5):
            an = math.radians(30 + 60 * i)
            s = s.cut(
                cyl(
                    math.sin(an) * (p["ring_r"] + 60 - n),
                    114 + math.cos(an) * (p["ring_r"] + 60 - n),
                    60,
                    y0 - 1,
                    y1 + 1,
                )
            )
    for x, z in KB:
        s = s.cut(cyl(x, z, p["bolt_r"], y0 - 1, y1 + 1))
    for x, z in NUB:
        s = s.cut(cyl(x, z, 4.0, y0 - 0.01, y0 + 2))
    return s.cut(cyl(0, 0, p["neck_r"], y0 - 1, y1 + 1))


def front(p=P):
    lo, hi = p["hip_y0"], p["ring_y1"]
    ax0, ax1 = p["arm"]
    # side profile (y,z) as one band, extruded across x
    (a, b), (c, d) = p["arm_in"], p["arm_out"]
    k0, k1, y0, y1 = p["knee_y0"], p["knee_y1"], p["ring_y0"], p["ring_y1"]
    zi, zo = p["jog"]
    prof = [
        (p["hip_y0"], 245),
        (p["hip_y1"], 245),
        c,
        (p["over"], p["over_z"]),
        (p["over"], 151.2),
        (y1, 151.2),
        (y1, zo + p["jog_len"]),
        (k1, zo),
        (k1, -30),
        (k0, -30),
        (k0, zi),
        (p["mid_y0"], zi + 8),
        (p["mid_y0"], 68),
        (y0, 78),
        (y0, 148),
        (p["pad_y0"], 150),
        b,
        a,
    ]
    band = cq.Workplane("YZ").polyline(prof).close().extrude(200).translate((-100, 0, 0))
    out, _, _ = frame(p, lo - 5, hi + 5, p["front_x"], p["strut"], True)
    out = out.union(cyl(0, 220, p["hip_r"], lo - 5, hi + 5))
    th = math.sqrt(p["ring_r"] ** 2 - 1)
    hipw = p["hip_r"] * 0.98
    out = out.union(
        poly(
            [(-19.5, 214), (ax0, 188), (ax0, 130), (ax1 + 8, 130), (ax1, 165), (ax1, 190), (19.5, 214)], lo - 5, hi + 5
        ).cut(cyl(0, 114, 30, lo - 6, hi + 6))
    )
    fl = p["flare"]
    flare = poly([(-fl, 128), (ax0 - 1, p["flare_z"]), (ax1, p["flare_z"]), (fl, 128)], p["ring_y0"], p["ring_y1"])
    if p["front_x"][0] > -20:
        w = (
            poly(window(p, p["front_x"], p["strut"], 5.0), lo - 6, hi + 6)
            .edges("|Y")
            .fillet(p["apex"] * 0.48)
            .cut(cyl(0, 114, p["ring_r"] - 0.2, lo - 7, hi + 7))
        )
        out = out.cut(w)
    # skid seat keeps the full rim on the flexion side
    s = (
        band.intersect(out)
        .union(flare)
        .union(
            cyl(0, 114, 39.8, p["ring_y0"], p["ring_y1"]).intersect(
                cq.Workplane().box(30, 40, 54).translate((-15 - 23.7, 43, 109))
            )
        )
    )
    s = s.union(
        poly(
            [(p["front_x"][0], p["guss"]), (p["front_x"][0] + 2, 82), (-15, 82), (-15, 78.5)],
            p["ring_y0"],
            p["ring_y1"],
        )
    )
    s = soften(s, p, (66, 92), (34, 47), (3.0, 2.0, 1.2))
    # thicker crown where the arm bends the drive ring (clears the crank at y 33)
    A = math.radians(p["pad_deg"])
    r_ = 80
    crown = cyl(0, 114, p["pad_ro"], p["pad_y0"], y0 + 0.5).intersect(
        poly(
            [
                (0, 114),
                (-r_ * math.sin(A), 114 + r_ * math.cos(A)),
                (0, 114 + r_),
                (r_ * math.sin(A), 114 + r_ * math.cos(A)),
            ],
            0,
            60,
        )
    )
    s = s.union(crown)
    # blend the arm into the ring flange
    ok = 0
    for x in (ax0, ax1):
        for y in (p["ring_y0"], p["ring_y1"]):
            for rr in (p["root_r"], 2.5, 1.5):
                try:
                    q = s.edges(
                        cq.selectors.BoxSelector(
                            (x - 0.6, y - 0.4, 150), (x + 0.6, y + 0.4, p["flare_z"] + 1), boundingbox=True
                        )
                    )
                    if q.size() == 0:
                        q = s.edges(
                            cq.selectors.BoxSelector((x - 0.6, y - 0.4, 150), (x + 0.6, y + 0.4, p["flare_z"] + 1))
                        )
                    t = q.fillet(rr)
                    if t.val().isValid() and len(t.solids().vals()) == 1:
                        s = t
                        ok += 1
                        break
                except Exception:
                    pass
    front.blends = ok
    s = s.cut(cyl(0, 114, p["ring_ri"], 0, 60)).cut(cyl(0, 220, p["hip_bore"], 0, 60))
    for x, z in KB:
        s = s.cut(cyl(x, z, p["bolt_r"], 30, 60)).cut(cyl(x, z, 4.2, 20, 39.6 if z > 145 else p["ring_y0"]))
    for x, z in HIPB:
        s = s.cut(cyl(x, z, p["bolt_r"], 0, 30)).cut(cyl(x, z, 4.4, p["hip_y1"], 40).edges("<Y").fillet(0.6))
    s = s.cut(cyl(-31.3, 114, 1.5, 30, 60)).cut(cyl(-11.8, 231.2, 1.5, 0, 30))
    return s.cut(cyl(0, 0, p["neck_r"], 0, 60))


def shaft(p=P, bore=2.1):
    "7075 knee shaft, hard anodised: 12 mm journal, 10 mm ends seated in both cheeks, M5 thread each end"
    s = cyl(0, 0, p["shaft_r"], p["knee_y1"], p["rear_y0"]).union(
        cyl(0, 0, p["neck_r"], p["knee_y0"] + 0.3, p["rear_y1"] - 0.3)
    )
    return s.cut(cyl(0, 0, bore, 0, 120))


def screws(p=P):
    def one(y, d):  # M5 x 12 button head with washer, head pointing to -d
        a = lambda r, u, v: cyl(0, 0, r, min(y + d * u, y + d * v), max(y + d * u, y + d * v))
        return (
            a(7.5, 0, 1.2)
            .union(a(4.75, 1.2, 3.95))
            .union(a(2.1, -10.8, 1.2))
            .cut(cyl(0, 0, 1.5, *sorted((y + d * 4.0, y + d * 2.4))))
        )

    return one(p["knee_y0"], -1), one(p["rear_y1"], 1)


def spacer(y0, p=P):
    return cyl(0, 0, 8.5, y0, p["rear_y0"] - 0.2).cut(cyl(0, 0, 6.05, 0, 120))


def washer():
    return cyl(0, 0, 10, 38.8, 40).cut(cyl(0, 0, 6.15, 0, 120))


def bushes(y0, y1):
    f = lambda a, b, c, d: cyl(0, 0, 7.0, a, b).union(cyl(0, 0, 10.0, c, d)).cut(cyl(0, 0, 6.03, 0, 120))
    return f(y0, y0 + 12, y0 - 1, y0), f(y1 - 12, y1, y1, y1 + 1)


def front_sleeve():
    return cyl(0, 0, 8.05, 41, 66).cut(cyl(0, 0, 7.0, 0, 120))


def bumper(p=P):
    "knee parking pad: same outside arc as L, now a cap round the outer knee boss"
    import math as m

    y0, y1 = p["rear_y0"], p["rear_y1"]
    a0, a1 = m.radians(46), m.radians(163)  # from +z toward the flexion side
    s = cyl(0, 0, 26, y0, y1 + 0.8).cut(cyl(0, 0, 18, 0, 120))
    pts = [(0, 0)] + [
        (-60 * m.sin(a0 + (a1 - a0) * i / 8 - m.radians(43) * 0), 60 * m.cos(a0 + (a1 - a0) * i / 8)) for i in range(9)
    ]
    s = cyl(0, 0, 26, y0, y1 + 0.8).intersect(poly(pts, y0 - 1, y1 + 2))
    cap = cyl(0, 0, p["boss_r"] + 2.2, y0, y1)
    return s.union(cap).cut(cyl(0, 0, p["boss_r"] + 0.05, 0, 120)).cut(rear(p))


CABLE = [
    (-35.8, -59.5, 208.0),
    (-47, -58, 216),
    (-60, -47, 228),
    (-67, -27, 237),
    (-66, -3, 237),
    (-55, 21, 224),
    (-33, 46, 207),
    (-12, 70, 200),
    (-3, 90, 194),
    (-1.5, 103.5, 181),
    (-1.5, 108, 166),
    (-1.5, 108, 156),
]


def cable(r=3.5):
    "one guided service loop, returned as (hip side, thigh side), and its length"
    e = cq.Edge.makeSpline([cq.Vector(*q) for q in CABLE])
    N = 40
    p = [e.positionAt(i / N) for i in range(N + 1)]
    t = [e.tangentAt(i / N) for i in range(N + 1)]
    k = min(range(N + 1), key=lambda i: abs(p[i].y))

    def run(a, b):
        m = 8
        q = cq.Edge.makeSpline([e.positionAt((a + (b - a) * i / m) / N) for i in range(m + 1)])
        return (
            cq.Workplane(cq.Plane(origin=p[a].toTuple(), normal=q.tangentAt(0).toTuple()))
            .circle(r)
            .sweep(cq.Workplane(obj=cq.Wire.assembleEdges([q])))
        )

    return (run(0, k), run(k, N)), e.Length()
