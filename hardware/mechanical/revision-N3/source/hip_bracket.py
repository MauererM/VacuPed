"""Hip bracket, revision N: one laser-cut blank, two 90 degree bends. Origin at the HFE point, x toward the leg's outer end, y outboard, z up (front-left)."""

import cadquery as cq
import math

P = dict(
    t=5.0,
    ri=12.0,
    x0=-45.8,
    rear=-46.2,
    haa=(-36.0, 60.0),
    disc=21.0,
    ring_o=37.6,
    ring_i=28.0,
    ring_ir=28.8,
    ztop=70.0,
    zrear=31.0,
    zlo=-27.0,
    neck=17.0,
    scal=5.0,
    hole=11.0,
    rel=6.0,
    dbl=4.0,
    ins=3.0,
    dr=1.0,
    dz=13.0,
)


def cyl(ax, r, c, a, b):
    pl = {"x": "YZ", "y": "XZ"}[ax]
    w = cq.Workplane(pl).center(*c).circle(r)
    return w.extrude(b - a).translate((a, 0, 0)) if ax == "x" else w.extrude(-(b - a)).translate((0, a, 0))


def prism(ax, pts, a, b):
    w = cq.Workplane({"x": "YZ", "y": "XZ"}[ax]).polyline(pts).close()
    return w.extrude(b - a).translate((a, 0, 0)) if ax == "x" else w.extrude(-(b - a)).translate((0, a, 0))


def u(p, z0=-60, z1=100):
    "constant U section with bend radii"
    t, r, x0, yr = p["t"], p["ri"], p["x0"], p["rear"]
    L = 60.0
    o = cq.Workplane("XY").box(L - x0, (t * 2 - yr), z1 - z0, centered=False).translate((x0, yr - t, z0))
    i = cq.Workplane("XY").box(L - x0, -yr, z1 - z0, centered=False).translate((x0 + t, yr, z0))
    o = o.edges("|Z and <X").fillet(r + t)
    i = i.edges("|Z and <X").fillet(r)
    return o.cut(i)


def ring(p, ri):
    s = cyl("y", p["ring_o"], (0, 0), -80, 30)
    if p["scal"]:
        for k in range(6):
            a = math.radians(30 + 60 * k)
            if math.sin(a) > -0.3:
                s = s.cut(
                    cyl(
                        "y",
                        60,
                        (math.sin(a) * (p["ring_o"] + 60 - p["scal"]), math.cos(a) * (p["ring_o"] + 60 - p["scal"])),
                        -81,
                        31,
                    )
                )
    return s


def bracket(p=P):
    t = p["t"]
    x0 = p["x0"]
    yh, zh = p["haa"]
    Y1 = t
    Y0 = p["rear"] - t
    w = x0 + t + p["ri"] + 1.5
    # side outlines of the two flanges
    fr = ring(p, 0).union(
        prism(
            "y",
            [
                (x0 - 1, p["zlo"]),
                (-18, -32.5),
                (-18, 32.5),
                (x0 + p["neck"] + 6, 40),
                (x0 + p["neck"], p["ztop"] - 12),
                (x0 + p["neck"] - 6, p["ztop"]),
                (x0 - 1, p["ztop"]),
            ],
            -20,
            30,
        )
    )
    re = ring(p, 0).union(
        prism(
            "y",
            [(x0 - 1, p["zlo"]), (-18, -32.5), (-18, 32.5), (x0 + p["neck"] + 6, p["zrear"] - 1), (x0 - 1, p["zrear"])],
            -80,
            -20,
        )
    )
    side = fr.intersect(cq.Workplane().box(300, 60, 300).translate((0, 10, 0))).union(
        re.intersect(cq.Workplane().box(300, 60, 300).translate((0, -50, 0)))
    )
    web = prism(
        "x",
        [
            (Y0, p["zlo"]),
            (Y1, p["zlo"]),
            (Y1, p["ztop"]),
            (Y1 - p["ri"] - t, p["ztop"] + 2),
            (yh + 6, zh + 20),
            (yh, zh + 10),
            (Y0, p["zrear"]),
        ],
        x0 - 1,
        40,
    ).union(
        cyl("x", p["disc"], (yh, zh), x0 - 1, x0 + t + 0.01).union(
            prism(
                "x",
                [(yh - 21, zh), (yh + 21, zh), (yh + 21, 20), (Y0, 20), (Y0, p["zrear"] - 6)],
                x0 - 1,
                x0 + t + 0.01,
            )
        )
    )
    # the disc side of the web may reach past the rear bend line: flat tab above the bend
    plate = (
        cq.Workplane()
        .box(t, 120, 200, centered=(False, True, True))
        .translate((x0, -20, 20))
        .intersect(
            cyl("x", p["disc"], (yh, zh), x0 - 1, x0 + t).union(
                prism(
                    "x",
                    [
                        (yh - 20.9, zh - 2),
                        (yh + 21, zh),
                        (yh + 21, p["zrear"] - 8),
                        (p["rear"] + p["ri"], p["zrear"] - 8),
                        (p["rear"] + p["ri"], p["zrear"] + 1.5),
                    ],
                    x0 - 1,
                    x0 + t,
                )
            )
        )
    )
    s = (
        u(p)
        .intersect(side)
        .intersect(
            web.union(
                cq.Workplane().box(200, Y1 - Y0, 200, centered=(False, False, True)).translate((x0 + t + 0.01, Y0, 0))
            )
        )
        .union(plate)
    )
    s = s.cut(cyl("y", p["ring_i"], (0, 0), -1, 20)).cut(cyl("y", p["ring_ir"], (0, 0), -80, p["rear"] + 1))
    for k in range(6):
        a = math.radians(60 * k)
        s = s.cut(cyl("y", 2.25, (32 * math.sin(a), 32 * math.cos(a)), -80, 30))
    s = s.cut(cyl("x", 9.0, (yh, zh), x0 - 5, x0 + 10))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        s = s.cut(cyl("x", 2.25, (yh + 15.5 * math.sin(a), zh + 15.5 * math.cos(a)), x0 - 5, x0 + 8))
    if p["rel"]:
        s = s.cut(
            cyl("x", p["rel"], (p["rear"] + p["ri"] - 0.5, p["zrear"] - p["rel"] * 0.2), x0 - 5, x0 + t + p["ri"] + 3)
        ).cut(
            cq.Workplane()
            .box(p["ri"] + t + 12, p["ri"] + t + 20 - 0.5 + 20, 20, centered=False)
            .translate((x0 - 1, p["rear"] + p["ri"] - 0.5 - (p["ri"] + t + 39.5), p["zrear"] - p["rel"] * 0.2))
            .cut(cyl("x", p["disc"], (yh, zh), x0 - 5, x0 + 40))
            .intersect(cyl("x", 1, (0, 0), -90, -89) if 0 else cq.Workplane().box(300, 300, 300))
        )
    if p["hole"]:
        s = s.cut(cyl("x", p["hole"], (-23, -2), x0 - 5, x0 + 10))
    return s


def doubler(p=P):
    t = p["t"]
    a = p["x0"] + t
    b = a + p["dbl"]
    yh, zh = p["haa"]
    yr = p["rear"] + p["ri"] + 0.6 + p["ins"]
    yf = -p["ri"] - 0.6
    pts = [
        (yr, p["dz"]),
        (yf, p["dz"]),
        (yf, zh + 6),
        (yh + 18, zh + 10.8),
        (yh, zh),
        (yh - 20.9, zh - 2),
        (yr, p["zrear"] - 4),
    ]
    s = cyl("x", p["disc"], (yh, zh), a, b).union(prism("x", pts, a, b)).cut(cyl("x", 9.0, (yh, zh), a - 1, b + 1))
    if p["rel"]:
        s = s.cut(cyl("x", p["rel"] + p["dr"], (p["rear"] + p["ri"] - 0.5, p["zrear"] - p["rel"] * 0.2), a - 1, b + 1))
    for k in range(8):
        q = math.radians(22.5 + 45 * k)
        s = s.cut(cyl("x", 2.25, (yh + 15.5 * math.sin(q), zh + 15.5 * math.cos(q)), a - 1, b + 1))
    return s
