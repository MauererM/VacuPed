"""VacuPed front shank, foot iteration 3. One PA12 print: a single open suction duct from the ankle past the rod socket to a hose outlet near the knee, and a fork for the ankle ring.
Shank frame (mm): origin on the knee axis, y outboard, z from ankle to knee, flexion side -x. Ankle centre (0,59,-227.4).
"""

import cadquery as cq
import math
import numpy as np
from cadquery import Vector as V, Solid
import shank as S
from shank import rr, cyl, cone, fil, even

W = lambda s: cq.Workplane(obj=s)
LF = 227.4
c_ = math.radians(1.7298)  # shank 7.4 mm longer than before: ankle sits 40 mm above the floor instead of 50


def rotpin(a):
    x, z = S.P["pin"]
    c, s = math.cos(a), math.sin(a)
    return (x * c + z * s, -x * s + z * c)


PIN = rotpin(c_)
P = dict(
    S.P,
    cant=25.0,
    ball=(0.0, 59.0, -LF),
    # z, centre x, tilt deg, half x, half y, centre y, corner r, wall
    row=[
        (18, 0, 0, 15.8, 16.9, 65.1, 6, 4),
        (0, 0, 0, 15.8, 16.9, 65.1, 6, 4),
        (-20, 1.3, 0, 16.7, 16.9, 64.9, 8, 5.9),
        (-31, 2.9, 0, 17.0, 17.4, 64.0, 8.5, 6.0),
        (-45, 4.7, 0, 17.7, 18.7, 61.4, 9, 5.9),
        (-68, 5.7, 0, 17.3, 19.8, 57.6, 9.5, 5.0),
        (-85, 4.6, -4, 16.6, 18.6, 57.6, 10, 4.9),
        (-108, 1.2, -10, 15.9, 17.2, 58.4, 11, 4.9),
        (-130, -4.6, -15, 15.0, 15.8, 59, 12.5, 4.7),
        (-150, -11.8, -15, 14.4, 14.7, 59, 13.5, 4.1),
        (-168, -18.2, -7, 13.9, 14.0, 59, 13.6, 3.6),
        (-181, -20.8, 9, 13.6, 13.6, 59, 13.5, 3.5),
        (-190, -18.0, 25, 13.4, 13.4, 59, 13.4, 3.3),
    ],
    cav_top=-27.0,
    spig=(13.4, 10.1, 31.5, 8.0, 11.7),  # outer r, bore r, start distance from ankle, glue depth, glue socket r
    stub=dict(e=(31.0, 67.0, -45.0), d=(0.42, 0.05, 0.91), L=62.0, r=11.0, t=1.7),
    arm=[
        (-103, -1.0, 8.0, 8.0, 8.0),
        (-120, -4.0, 12.0, 12.6, 11.0),
        (-140, -6.0, 14.6, 17.6, 15.0),
        (-160, -5.6, 15.2, 24.6, 16.0),
        (-178, -4.0, 14.4, 31.2, 13.6),
        (-194, -2.0, 12.4, 33.4, 10.8),
        (-212, -0.4, 10.0, 32.2, 8.4),
        (-LF, 0, 9.0, 32.2, 8.4),
    ],
    arm_r=9.0,
    arm_in=28.2,
    arm_out=36.6,
    pin_r=4.0,
    throat=(-186.0, 18.8, 4.8),
    web_x=(-19.0, 5.0),
    web_r=5.0,
)


def wire(z, cx, t, hx, hy, cy, r):
    w = rr(0, -hx, hx, -hy, hy, min(r, hx, hy))
    return w.rotate(V(0, 0, 0), V(0, 1, 0), -t).translate(V(cx, cy, z))


def table(p):
    from scipy.interpolate import PchipInterpolator

    q = np.array(sorted(p["row"]))
    return PchipInterpolator(q[:, 0], q[:, 1:])


def loft(p, za, zb, off=False, step=14.0):
    f = table(p)
    w = []
    for z in even(za, zb, step):
        cx, t, hx, hy, cy, r, wl = [float(v) for v in f(z)]
        d = wl if off else 0
        w.append(wire(z, cx, t, hx - d, hy - d, cy, max(r - 0.5 * d, 4.0)))
    return Solid.makeLoft(w)


def spig(p, r, a, b):
    c = math.radians(p["cant"])
    d = (-math.sin(c), 0, math.cos(c))
    o = V(*p["ball"]) + V(*d) * a
    return cq.Workplane(cq.Plane(origin=o.toTuple(), normal=d)).circle(r).extrude(b - a)


def tube(p, r, L0=0.0, L1=0.0):
    q = p["stub"]
    d = V(*q["d"]).normalized()
    o = V(*q["e"]) - d * (q["L"] - L0)
    return cq.Workplane(cq.Plane(origin=o.toTuple(), normal=d.toTuple())).circle(r).extrude(q["L"] - L0 + L1)


def build(p=P, blend=5.0, verbose=True):
    b = p["ball"]
    px, pz = PIN
    bottom = p["row"][-1][0]
    log = []
    out = W(loft(p, p["row"][0][0], bottom))
    out = out.cut(
        cq.Workplane()
        .box(80, 80, 40, centered=(True, True, False))
        .translate((0, 65, 0))
        .cut(W(cyl(p["boss_r"], 0, 0, 0, 130)))
    )
    S.SEAM[0] = 37.0
    lug = (
        cone(p["lug_r0"], p["lug_r1"], px, pz, p["lug_y0"], p["lug_y1"])
        .fuse(cone(p["lug_r1"], p["tail_r"], px, pz, p["lug_y1"], p["tail_y"]))
        .clean()
    )
    body = out.union(W(lug)).val()
    es = [
        e
        for e in body.Edges()
        if e.geomType() != "LINE"
        and p["lug_y0"] + 2 < e.Center().y < 52
        and abs(e.Center().z - pz) < 14
        and not (e.geomType() == "CIRCLE" and abs(e.radius() - p["lug_r0"]) < 0.01)
    ]
    body = fil(body, (blend, 4.0, 3.0), es, "socket")
    # hose outlet, blended into the neck
    body = W(body).union(tube(p, p["stub"]["r"])).val()
    q = p["stub"]
    d = V(*q["d"]).normalized()
    e_ = V(*q["e"])
    es = [
        e
        for e in body.Edges()
        if e.geomType() != "LINE"
        and -48 < (e.Center() - e_).dot(d) < -4
        and ((e.Center() - e_) - d * ((e.Center() - e_).dot(d))).Length < 13
        and 40 < e.Length() < 140
    ]
    for r in (5.0, 4.0, 3.0, 2.0):
        try:
            n = body.fillet(r, es)
            if es and n.isValid() and abs(n.Volume() / body.Volume() - 1) < 0.03 and n.Volume() > 0:
                body = n
                log.append(("outlet blend", r))
                break
        except Exception:
            pass
    # fork
    f = None
    from scipy.interpolate import PchipInterpolator

    a = np.array(sorted(p["arm"]))
    g = PchipInterpolator(a[:, 0], a[:, 1:])
    for sg in (-1, 1):
        ws = []
        for z in even(a[-1, 0], a[0, 0], 12.0):
            cx, xh, yc, yt = [float(v) for v in g(z)]
            ws.append(rr(z, cx - xh, cx + xh, 59 + sg * yc - yt / 2, 59 + sg * yc + yt / 2, min(xh, yt / 2) * 0.85))
        body = (
            W(body)
            .union(W(Solid.makeLoft(ws)))
            .union(W(cyl(p["arm_r"], 0, b[2], *sorted((59 + sg * p["arm_in"], 59 + sg * p["arm_out"])))))
        )
        zc, yc, rc = p["throat"]
        w = (
            cq.Workplane("YZ")
            .polyline([(59 + sg * 9, -132), (59 + sg * 13, -132), (59 + sg * (yc + rc + 2.5), zc), (59 + sg * 9, zc)])
            .close()
            .extrude(p["web_x"][1] - p["web_x"][0])
            .translate((p["web_x"][0], 0, 0))
            .cut(cq.Workplane("YZ").center(59 + sg * yc, zc).circle(rc).extrude(90).translate((-45, 0, 0)))
        )
        body = body.union(w).val()
    so, bo, a0, gd, gr = p["spig"]
    body = W(body).union(spig(p, so, a0, a0 + 16.0))
    # space swept by ring, ears and foot
    k = cq.Workplane("XZ").circle(34.4).extrude(-2 * p["arm_in"]).translate((0, 59 - p["arm_in"], b[2]))
    body = body.cut(k.cut(spig(p, so, a0, a0 + 30.0)))
    # one open duct
    cell = loft(p, p["cav_top"], bottom, True)
    ce = [e for e in cell.Edges() if e.IsClosed() and abs(e.Center().z - p["cav_top"]) < 0.05]
    for r in (4.5, 3.5, 2.5):
        try:
            n = cell.fillet(r, ce)
            if n.isValid() and n.Volume() > 0:
                cell = n
                break
        except Exception:
            pass
    duct = W(cell).union(tube(p, q["r"] - q["t"], 0, 1.0)).union(spig(p, bo, a0 - 1, a0 + 22.0))
    v0 = body.val().Volume()
    cv = body.intersect(duct).val().Volume()
    lin = W(lug).intersect(duct).val().Volume()
    body = body.cut(duct).union(W(lug))
    body = body.cut(spig(p, gr, a0 - 1, a0 + gd))
    v = body.val()
    exp = v0 - cv + lin
    if not v.isValid() or abs(v.Volume() - exp) > 0.02 * v0:
        raise RuntimeError(f"cavity {v.Volume():.0f} expected {exp:.0f} {v.isValid()}")
    body = (
        body.cut(W(cyl(p["bore_r"], 0, 0, 30, 90)))
        .cut(W(cyl(p["spool_r"], px, pz, 30, p["lug_y1"] - 0.4)))
        .cut(W(cone(p["spool_r"], 2.5, px, pz, p["lug_y1"] - 0.4, p["lug_y1"] + 2.4)))
    )
    for y, s in ((p["y1"], 0), (p["y0"] - 8, 0)):
        body = body.cut(cq.Workplane().box(60, 8, 44, centered=(True, False, False)).translate((0, y, -13)))
    for sg in (-1, 1):
        body = body.cut(W(cyl(p["pin_r"], 0, b[2], *sorted((59 + sg * 20, 59 + sg * 45)))))
    so_ = body.solids().vals()
    if len(so_) > 1:
        log.append(("loose bits", [round(s.Volume(), 1) for s in so_]))
        body = W(max(so_, key=lambda s: s.Volume()))
    build.log = log
    build.duct = duct.cut(W(lug))
    return body
