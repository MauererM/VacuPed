"""VacuPed vacuum foot, iteration 3. Foot frame: origin at the ankle centre, x fore-aft, y lateral, z up, floor at z -40. One flat replaceable sole, same part on both sides."""

import cadquery as cq
import math
from cadquery import Vector as V, Solid
from shank import rr

W = lambda s: cq.Workplane(obj=s)
P = dict(
    floor=-40.0,
    zb=-37.0,
    bot=2.4,
    roof=2.3,
    wall=2.4,
    sec=[
        (-37, 33.4, 54.2, 8.5),
        (-33.5, 33.4, 54.0, 9),
        (-30.5, 32.2, 49.5, 11),
        (-28, 29.0, 41, 13),
        (-25.6, 24.5, 31, 14),
        (-23, 18.6, 21, 14.5),
        (-20, 14.6, 15.2, 14.4),
        (-15, 13.4, 13.4, 13.4),
    ],
    slot_x=(25.6, 31.0),
    fingers=(0.0, 14.0, -14.0, 28.0, -28.0),
    finger=4.2,
    slot_y=42.0,
    half=(36.0, 55.0),
    corner=9.0,
    ear_x=(26.9, 32.9),
    ear_r=6.8,
    ear_w=21.0,
    pin=4.0,
    bore=10.1,
    glue=(11.7, 8.0),
    ring=dict(ri=22.4, ro=26.3, h=5.2),
)


def loft(sec, ruled=False):
    return Solid.makeLoft([rr(z, -a, a, -b, b, min(r, a, b)) for z, a, b, r in sec], ruled)


def shape(p, n=11):
    import numpy as np
    from scipy.interpolate import PchipInterpolator

    q = np.array(p["sec"])
    f = PchipInterpolator(q[:, 0], q[:, 1:])
    return f, [(float(z), *map(float, f(z))) for z in np.linspace(q[0, 0], q[-1, 0], n)]


def cx(r, y, z, a, b):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(b - a).translate((a, 0, 0))


def cy(r, x, z, a, b):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(-(b - a)).translate((0, a, 0))


def body(p=P):
    import numpy as np

    f, sec = shape(p)
    s = W(loft(sec))
    zb = p["zb"]
    gr, gd = p["glue"]
    bt = p["sec"][0]
    for sg in (-1, 1):  # ears for the roll pins, rooted wide on the roof
        x0, x1 = p["ear_x"]
        r = p["ear_r"]
        w = p["ear_w"]
        e = (
            cq.Workplane("YZ")
            .polyline([(-w, zb), (w, zb), (w, -29.0), (r * 0.99, -1.4), (-r * 0.99, -1.4), (-w, -29.0)])
            .close()
            .extrude(22)
            .translate((14, 0, 0))
            .union(cx(r, 0, 0, 14, 36))
        )
        k = (
            cq.Workplane("XZ")
            .polyline(
                [(x0, 20), (x1, 20), (x1, -20), (bt[1], -30), (bt[1], zb), (17.0, zb), (17.0, -24.0), (x0, -11.5)]
            )
            .close()
            .extrude(30, both=True)
            .edges(cq.selectors.NearestToPointSelector((x0, 0, -11.5)))
            .fillet(5.0)
        )
        e = e.intersect(k)
        s = s.union(e if sg > 0 else e.mirror("YZ"))
    # inside: the roof shape again, moved down by the roof thickness, ending in the bellows bore
    zi = -15.0 - gd
    inn = []
    for z in np.linspace(zb + p["bot"], zi, 9):
        a, b, r = map(float, f(min(z + p["roof"], -15.0)))
        a0, b0, _ = map(float, f(z))
        a, b = min(a, a0 - p["wall"]), min(b, b0 - p["wall"])
        t = max(0.0, (z - (zi - 3.0)) / 3.0)
        a, b = a + (p["bore"] - a) * t, b + (p["bore"] - b) * t
        inn.append((float(z), a, b, max(min(r, a, b) - 0.3, 4.0)))
    inn[-1] = (zi, p["bore"], p["bore"], p["bore"])
    s = s.cut(W(loft(inn)))
    full = W(loft(sec))
    s = s.cut(cq.Workplane("XY").circle(p["bore"]).extrude(2).translate((0, 0, zi - 1))).cut(
        cq.Workplane("XY").circle(gr).extrude(gd + 2).translate((0, 0, zi))
    )  # glue socket for the bellows cuff
    a, b = p["slot_x"]
    for sx in (-1, 1):
        s = s.cut(
            cq.Workplane()
            .box(b - a, 2 * p["slot_y"], 8)
            .edges("|Z")
            .fillet(2.0)
            .translate((sx * (a + b) / 2, 0, zb + 1))
        )
        for y in (
            *p["fingers"],
            p["slot_y"] + 1.6,
            -p["slot_y"] - 1.6,
        ):  # ribs over the sole fingers tie bottom, wall and roof together
            q = (
                cq.Workplane("XZ")
                .polyline(
                    [
                        (b + 1.6, zb),
                        (6.0, zb),
                        (6.0, zb + p["bot"] + 0.2),
                        (a - 9, zb + 7.0),
                        (a - 13, -20),
                        (b + 1.6, -20),
                    ]
                )
                .close()
                .extrude(p["finger"] / 2, both=True)
                .translate((0, y, 0))
            )
            q = q if sx > 0 else q.mirror("YZ")
            s = s.union(
                q.intersect(full).cut(cq.Workplane("XY").circle(p["bore"] + 1.0).extrude(40).translate((0, 0, -26)))
            )
    for sg in (-1, 1):
        s = s.cut(cx(p["pin"], 0, 0, *sorted((sg * 20, sg * 40))))
    return s


def sole(p=P):
    "3 mm polyurethane sheet, one flat underside, bonded to the body. Mouths open to the front and rear edge; fingers between them keep the edge supported"
    a, b = p["half"]
    f, z = p["floor"], p["zb"]
    r = p["corner"]
    s = W(loft([(f, a - 1.0, b - 1.0, r - 1), (f + 1.0, a, b, r), (z, a, b, r)], True))
    ys = sorted(p["fingers"])
    h = p["finger"] / 2
    e = p["slot_y"]
    ed = [-e] + [v for y in ys for v in (y - h, y + h)] + [e]
    for i in range(0, len(ed), 2):
        y0, y1 = ed[i], ed[i + 1]
        for sx in (-1, 1):
            q = (
                cq.Workplane()
                .box(30, y1 - y0, 8, centered=(False, False, True))
                .translate((p["slot_x"][0] - 0.6, y0, (f + z) / 2))
                .edges("|Z and <X")
                .fillet(2.0)
            )
            s = s.cut(q if sx > 0 else q.mirror("YZ"))
    return s


pads = sole


def ring(p=P):
    "gimbal ring 7075, turned; inner edges rounded where the bellows can come close"
    q = p["ring"]
    h = q["h"]
    s = (
        cq.Workplane("XY")
        .circle(q["ro"])
        .circle(q["ri"])
        .extrude(2 * h)
        .translate((0, 0, -h))
        .edges("%CIRCLE")
        .edges(cq.selectors.RadiusNthSelector(0))
        .fillet(1.4)
    )
    for a in (45, 135, 225, 315):
        for z0 in (h - 0.9, -h - 1.1):
            s = s.cut(
                cq.Workplane()
                .box(60, 20.0, 2.0, centered=(False, True, False))
                .translate((0, 0, z0))
                .rotate((0, 0, 0), (0, 0, 1), a)
            )
    s = s.union(cy(5.2, 0, 0, 26.0, 27.2).union(cy(5.2, 0, 0, -27.2, -26.0)))
    for f in (cx, cy):
        s = s.cut(f(3.0, 0, 0, -40, 40)).cut(f(4.6, 0, 0, -(q["ri"] + 1.6), q["ri"] + 1.6))
    return s


def bushes(p=P):
    "flanged polymer bearing 6/8 x 6, pressed into the foot ears and the fork ends"
    o = []
    for sg in (-1, 1):
        for f, a, b in ((cx, p["ear_x"][0], p["ear_x"][1] - 0.2), (cy, 28.2, 34.2)):
            g = lambda r, u, v: f(r, 0, 0, *sorted((sg * u, sg * v)))
            fl = 0.45 if f is cx else 0.8
            o.append(g(4.0, a, b).union(g(5.4, a - fl, a)).cut(g(3.02, 0, 40)))
    return o


def pins(p=P):
    "headed hardened pins, 6 mm, pressed outward through the ring"
    o = []
    q = p["ring"]
    for sg in (-1, 1):
        for f, b in ((cx, p["ear_x"][1] - 0.3), (cy, 34.0)):
            g = lambda r, u, v: f(r, 0, 0, *sorted((sg * u, sg * v)))
            o.append(g(3.0, q["ri"] + 1.6, b).union(g(4.5, q["ri"] + 0.35, q["ri"] + 1.6)))
    return o, []


def bellows(ax, z0, m=8, d1=31.5, gd=8.0):
    "moulded bellows, 20 mm bore: plain cuffs glued 8 mm deep into the foot neck and the shank outlet, convolutions between; drawn at the standing bend"
    ax = V(*ax).normalized()
    A, B = V(0, 0, z0), ax * d1
    e = cq.Edge.makeBezier([A, A + V(0, 0, 16.0), ax * (d1 - 20.0), B])
    n = 2 * m
    sh = lambda a, b: W(
        Solid.makeLoft(
            [cq.Wire.makeCircle(b if i % 2 else a, e.positionAt(i / n), e.tangentAt(i / n)) for i in range(n + 1)], True
        )
    )
    o = sh(11.5, 13.6).cut(sh(10.3, 12.4))
    c = (
        lambda P0, d: cq.Workplane(cq.Plane(origin=P0.toTuple(), normal=d.toTuple()))
        .circle(11.55)
        .circle(10.1)
        .extrude(gd + 0.3)
    )
    return o.union(c(A - V(0, 0, gd - 0.1), V(0, 0, 1))).union(c(B - ax * 0.3, ax))
