"""VacuPed rear shank, revision N proposal (knee moved outboard for a flat thigh plate; front version is the suction duct). Parametric CadQuery source.
Shank frame (mm): origin on the knee axis, y outboard, +z from ball to knee; ball centre at (0, 59, -240). Left leg; mirror y for right.
"""

import cadquery as cq
import math
from cadquery import Vector as V, Solid, Wire, Edge

P = dict(
    boss_r=16.2,
    bore_r=8.5,
    sleeve_r=7.0,
    y0=48.2,
    y1=82.0,
    # z, x0, x1, y0, y1, corner r, wall
    sec=[
        (18, -15.8, 15.8, 48.2, 82, 6, 3),
        (0, -15.8, 15.8, 48.2, 82, 6, 3),
        (-20, -14.8, 17.4, 48.1, 81.8, 8, 5.2),
        (-31, -13.1, 18.8, 47.0, 81.0, 8.5, 5.2),
        (-45, -12.0, 21.4, 43.2, 79.6, 9, 5.1),
        (-68, -11.0, 22.4, 38.0, 77.2, 9.5, 4.4),
        (-83, -10.8, 22.0, 38.6, 76, 9.5, 4.9),
        (-105, -9.8, 20.9, 41.5, 74.4, 10, 3.9),
        (-150, -11.6, 17.4, 44.6, 72.8, 11, 3.05),
        (-190, -13.0, 13.7, 45.6, 72.2, 12.6, 2.35),
        (-212, -12.7, 12.7, 46.2, 71.7, 12.2, 2.3),
        (-236, -12.2, 12.2, 46.7, 71.2, 11.8, 2.3),
    ],
    cav_top=-17.0,
    web=(-64.6, -62.2),
    dome=4.0,
    web_hole=(8.0, 64.0, 7.0),
    pin=(-8.3537, -63.4525),
    lug_r0=10.5,
    lug_r1=8.6,
    lug_y0=32.5,
    lug_y1=53.5,
    tail_r=4.5,
    tail_y=74.8,
    blend=(5.0, 4.0, 3.0, 2.0),
    spool_r=6.0,
    core_r=15.5,
    core_wall=2.6,
    ball_r=22.0,
    ball=(0.0, 59.0, -240.0),
    cap_deg=118.0,
    vent_d=10.0,
)
FRONT = dict(
    P,
    front=True,
    sec=P["sec"][:7]
    + [
        (-105, -11.4, 21.4, 41.0, 75.8, 10, 5.2),
        (-125, -15.0, 17.0, 41.6, 76.2, 11.5, 5.1),
        (-150, -22.4, 8.4, 43.0, 75.0, 13, 5.1),
        (-170, -29.4, -0.8, 44.8, 73.2, 13.4, 4.4),
        (-187, -33.0, -6.2, 45.6, 72.4, 13.0, 3.4),
    ],
    ball=(0.0, 59.0, -220.0),
    arm=[
        (-108, 12.4, 11.0, 12.0),
        (-130, 14.4, 15.0, 15.5),
        (-152, 15.4, 21.4, 17.0),
        (-170, 15.0, 28.4, 15.4),
        (-190, 13.4, 33.4, 11.4),
        (-207, 11.0, 32.2, 8.6),
        (-220, 10.4, 32.2, 8.6),
    ],
    arm_r=10.4,
    arm_in=28.2,
    throat=(-178.0, 18.6, 4.9),
    web_x=(-13.0, 8.0),
    arm_out=36.6,
    pin_r=4.0,
    stub=dict(o=(2.0, 59.0, -108.0), d=(0.60, 0.16, 0.78), L=57.0, r=11.0, t=1.7),
    spig=(12.0, 10.0, 31.5, 31.0),
    duct_r=41.0,
)


def rr(z, x0, x1, y0, y1, r, n=32):
    """One closed spline through a superellipse-like rounded rectangle; same parameters in every section, so lofts stay light."""
    a, b = (x1 - x0) / 2, (y1 - y0) / 2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    m = min(a, b)
    k = min(max(r / m, 0.2), 1.0)
    # exponent chosen so that the corner cut matches a radius r fillet
    c = 1 - k * (1 - math.sqrt(0.5))
    e = min(max(math.log(2) / -math.log(c), 2.0), 9.0)
    pts = []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        C, S = math.cos(t), math.sin(t)
        q = (abs(C) ** e + abs(S) ** e) ** (-1 / e)
        pts.append(V(cx + a * C * q, cy + b * S * q, z))
    return Wire.assembleEdges([Edge.makeSpline(pts, periodic=True, parameters=[i / n for i in range(n + 1)])])


def lerp(sec, z):
    "monotone cubic interpolation of the section table"
    from scipy.interpolate import PchipInterpolator
    import numpy as np

    q = np.array(sorted(sec))
    return (z, *[float(v) for v in PchipInterpolator(q[:, 0], q[:, 1:], extrapolate=True)(z)])


def even(z0, z1, step=18.0):
    n = max(3, round(abs(z1 - z0) / step))
    return [z0 + (z1 - z0) * i / n for i in range(n + 1)]


def cyl(r, x, z, y0, y1):
    return Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


SEAM = [37.0]


def cone(r0, r1, x, z, y0, y1):
    return Solid.makeCone(r0, r1, y1 - y0, V(x, y0, z), V(0, 1, 0)).rotate(
        V(x, 0, z), V(x, 1, z), SEAM[0]
    )  # keep the seam off the web plane


def fil(s, rs, es, name):
    for r in rs:
        try:
            n = s.fillet(r, es)
            if n.isValid() and n.Volume() > 0 and abs(n.Volume() / s.Volume() - 1) < 0.05:
                return n
        except Exception:
            pass
    if name == "socket":
        raise RuntimeError("socket blend")
    return s  # the ball core joint is covered by rubber, a sharp corner there is acceptable


def outer_loft(p):  # evenly spaced sections keep the smooth loft from rippling
    return Solid.makeLoft([rr(*lerp(p["sec"], z)[:6]) for z in even(p["sec"][0][0], p["sec"][-1][0])])


def beam(p=P):
    err = None
    for bl, dr in (
        (7.0, 0),
        (6.0, 0),
        (5.5, 0.1),
        (5.0, 0),
        (4.0, 0),
        (4.0, 0.13),
        (5.0, 0),
        (3.5, -0.11),
        (3.0, 0.21),
        (4.5, -0.17),
        (2.5, 0.07),
    ):
        for SEAM[0] in (37.0, 160.0, 215.0, 300.0):
            try:
                b = _beam(dict(p, blend=(bl,), lug_r1=p["lug_r1"] + dr, tail_r=p["tail_r"] + dr))
                v = b.val()
                if v.isValid() and len(v.Solids()) == 1:
                    b.blend = (bl, dr, SEAM[0])
                    return b
            except Exception as x:
                err = x
    raise RuntimeError(f"no valid build: {err}")


def _beam(p):
    W = lambda s: cq.Workplane(obj=s)
    b = p["ball"]
    fr = p.get("front")
    out = outer_loft(p)
    # the knee end is the same loft, turned round the axis, so neck and boss share one unbroken skin
    out = (
        W(out)
        .cut(
            cq.Workplane()
            .box(80, 80, 40, centered=(True, True, False))
            .translate((0, 59, 0))
            .cut(W(cyl(p["boss_r"], 0, 0, 0, 120)))
        )
        .val()
    )
    core = Solid.makeSphere(p["core_r"], V(*b), V(0, 0, 1), -90, 90, 360)
    px, pz = p["pin"]
    # rod socket: a tapered boss through the whole section, flared where it leaves the inner wall
    lug = (
        cone(p["lug_r0"], p["lug_r1"], px, pz, p["lug_y0"], p["lug_y1"])
        .fuse(cone(p["lug_r1"], p["tail_r"], px, pz, p["lug_y1"], p["tail_y"]))
        .clean()
    )
    body = W(out).union(W(lug)).val()
    # blend the socket and the ball core into the skin
    es = [
        e
        for e in body.Edges()
        if e.geomType() != "LINE"
        and p["lug_y0"] + 2 < e.Center().y < 52
        and abs(e.Center().z - pz) < 14
        and not (e.geomType() == "CIRCLE" and abs(e.radius() - p["lug_r0"]) < 0.01)
    ]
    body = fil(body, p["blend"], es, "socket")
    if fr:
        return _front(p, body, lug, W)
    body = W(body).union(W(core)).val()
    es = [e for e in body.Edges() if -234 < e.Center().z < -224 and e.Length() > 30]
    body = W(fil(body, p["blend"], es, "core"))
    return _finish(p, body, lug, W)


def _finish(p, body, lug, W):
    b = p["ball"]
    fr = p.get("front")
    px, pz = p["pin"]

    # two hollow cells with domed ends (built-in fillets), split by a shear web in the plane of the rod force
    def cell(zt, zb, db=True):
        ins = []
        for z in even(zt, zb):
            _, x0, x1, y0, y1, r, t = lerp(p["sec"], z)
            ins.append(rr(z, x0 + t, x1 - t, y0 + t, y1 - t, max(r - 0.4 * t, 4.0)))
        s = Solid.makeLoft(ins)
        es = [
            e
            for e in s.Edges()
            if e.IsClosed() and (abs(e.Center().z - zt) < 0.01 or (db and abs(e.Center().z - zb) < 0.01))
        ]
        for r in (p["dome"], 3.0, 2.0, 1.2):
            try:
                n = s.fillet(r, es)
                if n.isValid() and 0 < n.Volume() < s.Volume():
                    return W(n)
            except Exception:
                pass
        raise RuntimeError("cell end fillet")

    up = cell(p["cav_top"], p["web"][1])
    lo = cell(p["web"][0], p["sec"][-1][0], False)
    lo = (
        lo.union(_spig(p, p["spig"][1], p["spig"][2] - 2, 48.0)).union(stub_in(p))
        if fr
        else lo.union(W(Solid.makeSphere(p["core_r"] - p["core_wall"], V(*b), V(0, 0, 1), -90, 90, 360)))
    )
    inner = W(lug).intersect(up.union(lo)).val().Volume()
    v0 = body.val().Volume()
    exp = v0 - up.val().Volume() - body.intersect(lo).val().Volume() + inner
    body = body.cut(up).cut(lo).union(W(lug))
    c = body.val()
    if not c.isValid() or abs(c.Volume() - exp) > 0.012 * v0:
        raise RuntimeError(f"cavity {c.Volume():.0f} expected {exp:.0f} valid {c.isValid()}")
    body = (
        body.cut(W(cyl(p["bore_r"], 0, 0, 30, 90)))
        .cut(W(cyl(p["spool_r"], px, pz, 30, p["lug_y1"] - 0.4)))
        .cut(W(cone(p["spool_r"], 2.5, px, pz, p["lug_y1"] - 0.4, p["lug_y1"] + 2.4)))
    )  # relief behind the bushing: no butt joint
    if p.get("tail_bore"):
        body = body.cut(W(cyl(p["tail_bore"], px, pz, p["lug_y1"] + 2, p["tail_y"] - 3)))
    body = body.cut(cq.Workplane().box(60, 8, 40, centered=(True, False, False)).translate((0, p["y1"], -11))).cut(
        cq.Workplane().box(60, 8, 40, centered=(True, False, False)).translate((0, p["y0"] - 8, -11))
    )  # face for the bushing flange and washer
    if fr:
        for sg in (-1, 1):
            body = body.cut(W(cyl(p["pin_r"], 0, b[2], *sorted((59 + sg * 20, 59 + sg * 45)))))
        return body
    if p["web_hole"]:
        x, y, r = p["web_hole"]
        body = body.cut(W(Solid.makeCylinder(r, 8, V(x, y, pz - 4), V(0, 0, 1))))
    if p["vent_d"]:
        body = body.cut(W(Solid.makeCylinder(p["vent_d"] / 2, 8, V(0, 59, b[2] - p["core_r"] - 1), V(0, 0, 1))))
    return body


def stub_in(p):
    q = p["stub"]
    return cq.Workplane(cq.Plane(origin=q["o"], normal=q["d"])).circle(q["r"] - q["t"]).extrude(q["L"] + 1)


def _spig(p, r, a, b):
    "bellows spigot on an axis through the ankle centre, canted toward the vertical of the standing pose"
    c = math.radians(p["spig"][3])
    d = (-math.sin(c), 0, math.cos(c))
    o = V(*p["ball"]) + V(*d) * a
    return cq.Workplane(cq.Plane(origin=o.toTuple(), normal=d)).circle(r).extrude(b - a)


def _front(p, body, lug, W):
    "suction duct lower half: hose stub, bellows spigot and the two fork arms of the ankle joint"
    b = p["ball"]
    q = p["stub"]
    for sg in (-1, 1):
        a = Solid.makeLoft([rr(*z4) for z4 in _arm(p, sg)])
        body = W(body).union(W(a)).val()
    done = []
    body = body.val() if hasattr(body, "val") else body
    for sg in (-1, 1):  # web with a round throat between each arm and the duct
        zc, yc, rc = p["throat"]
        w = (
            cq.Workplane("YZ")
            .polyline([(59 + sg * 10, -140), (59 + sg * 20, -140), (59 + sg * (yc + rc + 2.5), zc), (59 + sg * 10, zc)])
            .close()
            .extrude(p["web_x"][1] - p["web_x"][0])
            .translate((p["web_x"][0], 0, 0))
            .edges("|Z or |Y")
            .fillet(2.0)
            if 0
            else cq.Workplane("YZ")
            .polyline([(59 + sg * 10, -140), (59 + sg * 20, -140), (59 + sg * (yc + rc + 2.5), zc), (59 + sg * 10, zc)])
            .close()
            .extrude(p["web_x"][1] - p["web_x"][0])
            .translate((p["web_x"][0], 0, 0))
        )
        w = w.cut(cq.Workplane("YZ").center(59 + sg * yc, zc).circle(rc).extrude(80).translate((-40, 0, 0)))
        body = W(body).union(w).val()
    for sg in (-1, 1):
        body = (
            W(body).union(W(cyl(p["arm_r"], 0, b[2], *sorted((59 + sg * p["arm_in"], 59 + sg * p["arm_out"]))))).val()
        )
    body = W(body).union(cq.Workplane(cq.Plane(origin=q["o"], normal=q["d"])).circle(q["r"]).extrude(q["L"]))
    v = body.val()
    o = V(*q["o"])
    d = V(*q["d"]).normalized()
    es = [
        e
        for e in v.Edges()
        if e.geomType() != "LINE"
        and 4 < (e.Center() - o).dot(d) < 45
        and ((e.Center() - o) - d * ((e.Center() - o).dot(d))).Length < 12
        and e.Length() > 30
    ]
    for r in (4.0, 3.0, 2.0, 1.5):
        try:
            n = v.fillet(r, es)
            if n.isValid() and n.Volume() > 0 and abs(n.Volume() / v.Volume() - 1) < 0.03:
                body = W(n)
                done.append(("stub", r))
                break
        except Exception:
            pass
    _front.done = done
    body = body.union(_spig(p, p["spig"][0], p["spig"][2], 48.0))
    # keep the space the ring and the foot sweep free
    k = cq.Workplane("XZ").circle(34.6).extrude(-2 * p["arm_in"]).translate((0, 59 - p["arm_in"], b[2]))
    keep = _spig(p, p["spig"][0], p["spig"][2], 40.0)
    k2 = (
        cq.Workplane("XZ")
        .circle(p["duct_r"])
        .extrude(-33.0)
        .translate((0, 59 - 16.5, b[2]))
        .intersect(cq.Workplane().box(200, 60, 200).translate((0, 59, b[2] + 90)))
    )
    body = body.cut(k.cut(keep)).cut(k2.cut(keep))
    return _finish(p, body, lug, W)


def _arm(p, sg):
    out = []
    import numpy as np
    from scipy.interpolate import PchipInterpolator

    q = np.array(sorted(p["arm"]))
    f = PchipInterpolator(q[:, 0], q[:, 1:])
    for z in even(q[-1, 0], q[0, 0], 12.0):
        xh, yc, yt = [float(v) for v in f(z)]
        out.append((z, -xh, xh, 59 + sg * yc - yt / 2, 59 + sg * yc + yt / 2, min(xh, yt / 2) * 0.8))
    return out


def ball(p=P):
    "moulded elastomer tread: outside unchanged (R22), 6.5 mm over the hollow core, keyed through the core's drain hole"
    b = p["ball"]
    W = lambda s: cq.Workplane(obj=s)
    top = b[2] + p["ball_r"] * math.cos(math.radians(180 - p["cap_deg"]))
    s = W(Solid.makeSphere(p["ball_r"], V(*b), V(0, 0, 1), -90, 90, 360)).cut(
        W(Solid.makeSphere(p["core_r"], V(*b), V(0, 0, 1), -90, 90, 360))
    )
    s = s.cut(W(Solid.makeCylinder(40, 40, V(0, 59, top), V(0, 0, 1)))).cut(W(outer_loft(p)))
    k = W(Solid.makeCylinder(p["vent_d"] / 2, 6, V(0, 59, b[2] - p["core_r"] - 1.5), V(0, 0, 1))).union(
        W(
            Solid.makeCylinder(
                p["vent_d"] / 2 + 1.5,
                2,
                V(0, 59, b[2] - math.sqrt((p["core_r"] - p["core_wall"]) ** 2 - (p["vent_d"] / 2 + 1.5) ** 2) + 0.05),
                V(0, 0, 1),
            )
        )
    )
    return s.union(k)


def heel(p=P):
    "parking pad, same outside as L, refitted to the new skin"
    s = (
        cq.Workplane()
        .box(26.3, 16, 16)
        .translate((18.15, 59, -120))
        .union(cq.Workplane(obj=cyl(8.0, 31.3, -120.0, 51.0, 67.0)))
    )
    return s.cut(cq.Workplane(obj=outer_loft(p)))


def bush(p=P, far=False):
    "flanged polymer bearing 12/14 x 15, flange 20 x 1"
    y = p["y0"]
    s = cyl(p["sleeve_r"], 0, 0, y, y + 15).fuse(cyl(10.0, 0, 0, y - 1, y)).cut(cyl(6.03, 0, 0, y - 2, y + 17))
    return cq.Workplane(obj=s.mirror("XZ", V(0, (p["y0"] + p["y1"]) / 2, 0)) if far else s)


def spacer(p=P):
    return cq.Workplane(obj=cyl(8.5, 0, 0, p["y1"] + 1.2, 92.0).cut(cyl(6.05, 0, 0, 70.0, 93.0)))


def sleeve(p=P):
    "7075 knee sleeve, bonded in the shank; the polymer bushings press into it"
    return cq.Workplane(
        obj=cyl(p["bore_r"], 0, 0, p["y0"], p["y1"]).cut(cyl(p["sleeve_r"], 0, 0, p["y0"] - 1, p["y1"] + 1))
    )


def spool(p=P):
    "7075 rod-pin bushing: flange 18 mm with two flats, 8 mm shoulder seat, M6 thread, blind end lightened"
    x, z = p["pin"]
    e = p["lug_y1"] - 1.7
    s = (
        cyl(p["spool_r"], x, z, p["lug_y0"], e)
        .fuse(cyl(9.0, x, z, 31.0, p["lug_y0"]))
        .cut(cyl(4.01, x, z, 30.0, 34.0))
        .cut(cyl(2.5, x, z, 33.9, e + 1))
    )
    return cq.Workplane(obj=s)
