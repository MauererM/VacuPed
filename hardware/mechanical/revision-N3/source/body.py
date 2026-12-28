"""VacuPed main body and camera pods, revision N3. Standing frame, mm. One folded aluminium tray that carries the hip-roll drives directly, one folded cover, no internal reinforcement. Camera pods tilt in a folded bracket."""

import cadquery as cq
import math

B = lambda x0, x1, y0, y1, z0, z1: cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cx(r, y, z, a, b):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(b - a).translate((a, 0, 0))


def cy(r, x, z, a, b):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(-(b - a)).translate((0, a, 0))


def cz(r, x, y, a, b):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(b - a).translate((0, 0, a))


P = dict(
    X0=206.0,
    te=2.0,
    t=2.0,
    Y=105.0,
    Z0=385.0,
    Z1=501.7,
    tl=0.8,
    ri=4.0,
    ret=16.0,
    low=22.0,
    cov0=391.5,
    px=97.5,
    py=80.0,
)
HAA = [(60.0 + 32 * math.sin(math.radians(60 * k)), 430.0 + 32 * math.cos(math.radians(60 * k))) for k in range(6)]
CAMZ = (478.0, 494.0)
CAMY = 17.0
RIM = (-72, -42, 42, 72)
LOWX = (-160, -80, 0, 80, 160)
LOWZ = 399.5
RETX = 196.0
RETZ = (406.0, 474.0)
TAB = (112.0, 132.0)
STRAP = 40.0


def tray(p=P):
    """The main body: ONE 2 mm 5083-H32 blank, laser cut, 8 main bends (radius 4). Floor, two end walls that carry the four hip-roll drives directly,
    a return flange on each end-wall edge and a low flange along each side. Four small tabs lanced out of the floor locate the battery. No frames, ribs or doublers.
    """
    X = p["X0"] + p["t"]
    Y = p["Y"]
    t = p["t"]
    Z0 = p["Z0"]
    Z1 = p["Z1"]
    r = p["ri"]
    R = r + t
    o = B(-X, X, -Y, Y, Z0, Z1 + 20).edges("|X and <Z").fillet(R) if False else None
    # end walls with floor: U profile along x
    u = (
        cq.Workplane("XZ")
        .rect(2 * X, 2 * (Z1 - Z0))
        .extrude(-2 * Y)
        .translate((0, -Y, Z1))
        .edges("|Y")
        .edges("<Z")
        .fillet(R)
        .cut(
            cq.Workplane("XZ")
            .rect(2 * (X - t), 2 * (Z1 - Z0 - t))
            .extrude(-2 * Y - 2)
            .translate((0, -Y - 1, Z1))
            .edges("|Y")
            .edges("<Z")
            .fillet(r)
        )
        .intersect(B(-X, X, -Y, Y, Z0, Z1 - 0.1))
    )
    c = R + 0.6  # corner relief: bends stop short of each other
    for f in (1, -1):
        for g in (1, -1):
            x0, x1 = sorted((f * (X - R - 1.0), f * (X + 1)))
            y0, y1 = sorted((g * (Y - R), g * (Y + 1)))
            u = u.cut(B(x0, x1, y0, y1, Z0 - 1, Z0 + R + 4.0))
            u = u.cut(
                B(*sorted((f * (X - R - 1.0), f * (X + 1))), *sorted((g * (Y - R), g * (Y + 1))), Z0 + R + 3.0, Z1 + 1)
            )
    s = u
    for g in (1, -1):  # low side flanges
        x = p["X0"] - p["ret"] - 3.0
        w = (
            cq.Workplane("YZ")
            .polyline([(0, Z0), (Y, Z0), (Y, Z0 + p["low"]), (Y - t, Z0 + p["low"]), (Y - t, Z0 + t), (0, Z0 + t)])
            .close()
            .extrude(2 * x)
            .translate((-x, 0, 0))
        )
        w = (
            w.edges("|X")
            .edges(cq.selectors.NearestToPointSelector((0, Y, Z0)))
            .fillet(R)
            .edges("|X")
            .edges(cq.selectors.NearestToPointSelector((0, Y - t, Z0 + t)))
            .fillet(r)
            .intersect(B(-x, x, Y - R - 1, Y + 1, Z0 - 1, Z0 + 99))
        )
        w = w if g > 0 else w.mirror("XZ")
        s = s.cut(
            B(-400, 400, *sorted((g * (Y - R), g * (Y + 1))), Z0 - 1, Z0 + t + 1.0).intersect(
                B(-X + R + 1.0, X - R - 1.0, -Y - 2, Y + 2, Z0 - 2, Z0 + 9)
            )
        ).union(w)
        s = s.cut(B(x, X - R - 1.0, *sorted((g * (Y - R), g * (Y + 1))), Z0 - 1, Z0 + 9)).cut(
            B(-X + R + 1.0, -x, *sorted((g * (Y - R), g * (Y + 1))), Z0 - 1, Z0 + 9)
        )
    for f in (1, -1):  # return flanges of the end walls
        for g in (1, -1):
            z0 = Z0 + R + 4.0
            w = (
                cq.Workplane("XY")
                .polyline(
                    [
                        (X - R - 2, Y - R - 2.0),
                        (X - t, Y - R - 2.0),
                        (X - t, Y - t),
                        (X - t - p["ret"], Y - t),
                        (X - t - p["ret"], Y),
                        (X, Y),
                        (X, Y - R - 2.0),
                    ]
                )
                .close()
                .extrude(Z1 - 1.6 - z0)
                .translate((0, 0, z0))
            )
            w = (
                cq.Workplane("XY")
                .polyline(
                    [
                        (X - t, Y - R - 2.0),
                        (X - t, Y - t),
                        (X - t - p["ret"], Y - t),
                        (X - t - p["ret"], Y),
                        (X, Y),
                        (X, Y - R - 2.0),
                    ]
                )
                .close()
                .extrude(Z1 - 1.6 - z0)
                .translate((0, 0, z0))
            )
            w = (
                w.edges("|Z")
                .edges(cq.selectors.NearestToPointSelector((X, Y, z0 + 50)))
                .fillet(R)
                .edges("|Z")
                .edges(cq.selectors.NearestToPointSelector((X - t, Y - t, z0 + 50)))
                .fillet(r)
            )
            if g < 0:
                w = w.mirror("XZ")
            if f < 0:
                w = w.mirror("YZ")
            s = s.union(w)
    s = s.clean()
    for f in (1, -1):
        a, b = sorted((f * (p["X0"] - 1), f * (X + 1)))
        for g in (1, -1):
            s = s.cut(cx(28.2, g * 60, 430, a, b)).cut(cx(8.1, g * 11, 448, a, b)).cut(cx(1.6, g * 28.7, 430.0, a, b))
            for yy, zz in HAA:
                s = s.cut(cx(2.25, g * yy, zz, a, b))
            for z in CAMZ:
                s = s.cut(cx(1.65, g * CAMY, z, a, b))
            for z in RETZ:
                s = s.cut(cy(2.5, f * RETX, z, *sorted((g * (Y - t - 1), g * (Y + 1)))))
        for yy in RIM:
            s = s.cut(cx(2.5, yy, Z1 - 6.0, a, b))
    s = s.cut(B(-56, 56, -26, 26, Z0 - 1, Z0 + t + 1).edges("|Z").fillet(8.0))  # window under the battery
    for g in (1, -1):
        for x in LOWX:
            s = s.cut(cy(2.5, x, LOWZ, *sorted((g * (Y - t - 1), g * (Y + 1)))))
        for f in (1, -1):
            s = s.cut(cz(1.65, f * p["px"], g * p["py"], Z0 - 1, Z0 + t + 1)).cut(
                B(*sorted((f * (STRAP - 11), f * (STRAP + 11))), *sorted((g * 35.4, g * 38.6)), Z0 - 1, Z0 + t + 1)
            )
            xa, xb = sorted((f * TAB[0], f * TAB[1]))
            yi = 34.6
            w = (
                cq.Workplane("YZ")
                .polyline(
                    [
                        (yi - r - 1, Z0),
                        (yi + t, Z0),
                        (yi + t, Z0 + 18),
                        (yi, Z0 + 18),
                        (yi, Z0 + t),
                        (yi - r - 1, Z0 + t),
                    ]
                )
                .close()
                .extrude(xb - xa)
                .translate((xa, 0, 0))
            )
            w = (
                w.edges("|X")
                .edges(cq.selectors.NearestToPointSelector((0, yi + t, Z0)))
                .fillet(R)
                .edges("|X")
                .edges(cq.selectors.NearestToPointSelector((0, yi, Z0 + t)))
                .fillet(r)
            )
            w = w if g > 0 else w.mirror("XZ")
            s = s.cut(
                B(xa - 1.5, xb + 1.5, *sorted((g * (yi + t - R), g * (yi + t + 15.5))), Z0 - 1, Z0 + t + 1)
            ).union(w)
    return s


BA = math.pi / 2 * (P["ri"] + 0.44 * P["t"])  # bend allowance, K 0.44: 7.67 mm per 90 degree bend


def flat(p=P):
    "flat blank of the tray and its bend lines"
    X = p["X0"] + p["t"]
    Y = p["Y"]
    R = p["ri"] + p["t"]
    Z0 = p["Z0"]
    T = Z0 + R
    ux = X - R
    uy = Y - R
    zu = lambda z: ux + BA + z - T
    vz = lambda z: uy + BA + z - T
    box = lambda x0, x1, y0, y1: B(*sorted((x0, x1)), *sorted((y0, y1)), 0, p["t"])
    z1 = p["Z1"] - 0.1
    s = box(-ux, ux, -uy, uy)
    xs = p["X0"] - p["ret"] - 3.0
    L = []
    for f in (1, -1):
        s = s.union(box(f * (ux - 1), f * zu(z1), -uy, uy))
        L += [((f * (ux + BA / 2), -uy), (f * (ux + BA / 2), uy))]
        for g in (1, -1):
            vr = uy + BA + (ux - (X - p["t"] - p["ret"]))
            s = s.union(box(f * zu(T + 4.0), f * zu(p["Z1"] - 1.6), g * (uy - 1), g * vr))
            L += [((f * zu(T + 4.0), g * (uy + BA / 2)), (f * zu(p["Z1"] - 1.6), g * (uy + BA / 2)))]
    for g in (1, -1):
        s = s.union(box(-xs, xs, g * (uy - 1), g * vz(Z0 + p["low"])))
        L += [((-xs, g * (uy + BA / 2)), (xs, g * (uy + BA / 2)))]
    s = s.clean()
    hole = lambda r, x, y: cz(r, x, y, -1, p["t"] + 1)
    for f in (1, -1):
        for g in (1, -1):
            for r, y, z in (
                [(28.2, 60, 430), (8.1, 11, 448), (1.6, 28.7, 430)]
                + [(2.25, yy, zz) for yy, zz in HAA]
                + [(1.65, CAMY, z) for z in CAMZ]
                + [(2.5, yy, p["Z1"] - 6.0) for yy in (42, 72)]
            ):
                s = s.cut(hole(r, f * zu(z), g * y))
            for z in RETZ:
                s = s.cut(hole(2.5, f * zu(z), g * (uy + BA + ux - RETX)))
            s = s.cut(hole(1.65, f * p["px"], g * p["py"])).cut(
                box(f * (STRAP - 11), f * (STRAP + 11), g * 35.4, g * 38.6)
            )
            yi = 34.6
            r = p["ri"]
            t = p["t"]
            xa, xb = f * TAB[0], f * TAB[1]
            s = s.cut(box(xa - f * 1.5, xb + f * 1.5, g * (yi + t - R), g * (yi + t + 15.5))).union(
                box(xa, xb, g * (yi - r - 0.5), g * (yi - r + BA + Z0 + 18 - T))
            )
            L.append(((xa, g * (yi - r + BA / 2)), (xb, g * (yi - r + BA / 2))))
    for g in (1, -1):
        for x in LOWX:
            s = s.cut(hole(2.5, x, g * vz(LOWZ)))
    return s.cut(B(-56, 56, -26, 26, -1, 9).edges("|Z").fillet(8.0)), L


def lid(p=P):
    "cover: 0.8 mm 5754-H22, top and two deep sides in one blank, short rims over the end walls. Screws to the tray all round, so tray and cover act as one closed box"
    X = p["X0"] + p["te"]
    Y = p["Y"] + 0.1
    t = p["tl"]
    z = p["Z1"]
    c0 = p["cov0"]
    U = (
        lambda a, b, r: cq.Workplane("YZ")
        .rect(2 * a, 2 * b)
        .extrude(2 * X - 6)
        .translate((-X + 3, 0, c0))
        .edges("|X")
        .edges(">Z")
        .fillet(r)
    )
    s = (
        U(Y + t, z + t - c0, 2.0)
        .cut(
            cq.Workplane("YZ")
            .rect(2 * Y, 2 * (z - c0))
            .extrude(2 * X)
            .translate((-X, 0, c0))
            .edges("|X")
            .edges(">Z")
            .fillet(1.2)
        )
        .intersect(B(-X, X, -Y - 9, Y + 9, c0, z + 9))
        .union(B(-X - 0.1 - t, X + 0.1 + t, -Y + 3, Y - 3, z, z + t))
    )
    for f in (1, -1):
        xa, xb = sorted((f * (X + 0.1), f * (X + 0.1 + t)))
        s = s.union(B(xa, xb, -78, 78, z - 13, z + 0.1))
        [s := s.cut(cx(1.65, yy, z - 6.0, xa - 1, xb + 1)) for yy in RIM]
    for g in (1, -1):
        a, b = sorted((g * (Y - 1), g * (Y + t + 1)))
        for x in LOWX:
            s = s.cut(cy(1.65, x, LOWZ, a, b))
        for f in (1, -1):
            for zz in RETZ:
                s = s.cut(cy(1.65, f * RETX, zz, a, b))
    for x in (-82, 82):
        for y in (-60, 60):
            s = s.cut(cz(2.2, x, y, z - 1, z + 2))
    s = s.cut(
        B(-72, 72, -52, 52, z - 1, z + 2).edges("|Z").fillet(8.0)
    )  # opening under the vacuum box, which closes it
    for f in (1, -1):
        xa, xb = sorted((f * (X - 0.05), f * (X + 5)))
        s = s.cut(B(xa, xb, -28, 28, z - 20, z + 2))
    return s


def standoffs(p=P):
    "board posts, 6 mm round aluminium, M3 from below"
    o = []
    for f in (1, -1):
        for g in (1, -1):
            x, y = f * p["px"], g * p["py"]
            o.append(cz(3.0, x, y, p["Z0"] + p["t"], 472.0).cut(cz(1.25, x, y, p["Z0"], 473)).val())
    return cq.Compound.makeCompound(o)


def screwspots(p=P):
    "position, outward axis"
    o = []
    for g in (1, -1):
        for x in LOWX:
            o.append(("y", g, x, LOWZ))
        for f in (1, -1):
            for z in RETZ:
                o.append(("y", g, f * RETX, z))
    for f in (1, -1):
        for yy in RIM:
            o.append(("x", f, yy, p["Z1"] - 6.0))
    return o


def lidscrews(p=P):
    o = []
    t = p["tl"]
    for ax, g, a, z in screwspots():
        w = (p["Y"] if ax == "y" else p["X0"] + p["te"]) + 0.1 + t
        q = lambda r, u, v: (cy if ax == "y" else cx)(r, a, z, *sorted((g * (w - u), g * (w - v))))
        o.append(q(1.5, 7.0, 0).union(q(2.85, 0, -1.7)).val())
    for f in (1, -1):
        for g in (1, -1):
            x, y = f * p["px"], g * p["py"]
            o.append(cz(1.45, x, y, p["Z0"], p["Z0"] + 9).union(cz(2.85, x, y, p["Z0"] - 1.7, p["Z0"])).val())
    return cq.Compound.makeCompound(o)


def rivnuts(p=P):
    o = []
    for ax, g, a, z in screwspots():
        w = p["Y"] if ax == "y" else p["X0"] + p["te"]
        q = lambda r, u, v: (cy if ax == "y" else cx)(r, a, z, *sorted((g * (w - u), g * (w - v))))
        o.append(q(2.5, 8.0, 0.0).union(q(3.4, 4.2, 2.0)).cut(q(1.5, 9, -1)).val())
    return cq.Compound.makeCompound(o)


def straps(p=P):
    o = []
    Z0 = p["Z0"]
    for f in (1, -1):
        s = B(f * STRAP - 10, f * STRAP + 10, -38.2, 38.2, Z0 - 1.4, 467.9).cut(
            B(f * STRAP - 11, f * STRAP + 11, -36.8, 36.8, Z0, 466.5)
        )
        o.append(s.val())
    return cq.Compound.makeCompound(o)


def haascrews(leg):
    "M4 x 8 low head through the 2 mm end wall into the drive"
    f, s = {"FL": (1, 1), "FR": (1, -1), "RL": (-1, 1), "RR": (-1, -1)}[leg]
    b = P["X0"] + P["te"]
    return cq.Compound.makeCompound(
        [
            cx(1.98, s * y, z, *sorted((f * (b - 8.0), f * b)))
            .union(cx(3.5, s * y, z, *sorted((f * b, f * (b + 2.8)))))
            .cut(cx(1.25, s * y, z, *sorted((f * (b + 1.2), f * (b + 3)))))
            .val()
            for y, z in HAA
        ]
    )


# ---- camera pod: local frame, lens looks along +x
C = dict(piv=(252.0, 0.0, 541.0), tilt=36.0, tiltr=16.0, w=46.0, h=44.0, d0=-17.0, d1=15.0, t=1.8, ear=1.5)


def place(s, front=True, tilt=None):
    x, y, z = C["piv"]
    t = tilt if tilt is not None else (C["tilt"] if front else C["tiltr"])
    s = (
        (s.val() if hasattr(s, "val") else s)
        .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), t)
        .translate(cq.Vector(x, y, z))
    )
    return s if front else s.mirror("YZ", cq.Vector(0, 0, 0))


def pod():
    c = C
    w, h, t = c["w"], c["h"], c["t"]
    s = B(c["d0"], c["d1"], -w / 2, w / 2, -h / 2, h / 2).edges("|X").fillet(6.0)
    s = s.faces(">X").edges().fillet(2.0)
    s = s.cut(B(c["d0"] - 1, c["d1"] - t - 3, -w / 2 + t, w / 2 - t, -h / 2 + t, h / 2 - t).edges("|X").fillet(4.2))
    s = s.cut(B(c["d1"] - 3.0, c["d1"] + 3, -17, 17, -10, 17).edges("|X").fillet(3.0)).cut(
        cx(12.5, 0, 3.0, 0, 30)
    )  # window recess and lens opening
    s = s.cut(B(c["d1"] - 3.0, c["d1"] + 3, -19, 19, -18.6, -11.6).edges("|X").fillet(1.0)).cut(
        B(0, 30, -16, 16, -17.2, -13.0)
    )  # light bar under the window
    for a in (1, -1):
        for b in (1, -1):
            s = s.union(
                cx(3.1, a * 15.5, b * 15.5, c["d1"] - t - 13, c["d1"] - t - 2).cut(
                    cx(1.05, a * 15.5, b * 15.5, -20, c["d1"] - t - 4)
                )
            )
    s = s.cut(cy(2.1, 0, 0, -40, 40))
    [s := s.cut(cy(1.6, -10.0, 0, -40, 40))]
    hood = B(c["d1"] - 1, c["d1"] + 8, -19, 19, h / 2 - 5.6, h / 2 - 3.6)
    return s.union(hood)


def cover():
    c = C
    return (
        B(c["d0"] - 1.8, c["d0"], -c["w"] / 2, c["w"] / 2, -c["h"] / 2, c["h"] / 2)
        .edges("|X")
        .fillet(6.0)
        .union(
            B(c["d0"], c["d0"] + 2.5, -c["w"] / 2 + 2.1, c["w"] / 2 - 2.1, -c["h"] / 2 + 2.1, c["h"] / 2 - 2.1)
            .edges("|X")
            .fillet(4.0)
            .cut(B(c["d0"] - 1, c["d0"] + 4, -c["w"] / 2 + 3.6, c["w"] / 2 - 3.6, -c["h"] / 2 + 3.6, c["h"] / 2 - 3.6))
        )
        .cut(cx(4.0, 0, -14, -30, 0))
    )


def window():
    c = C
    return B(c["d1"] - 2.9, c["d1"] - 1.4, -16.8, 16.8, -9.8, 16.8).edges("|X").fillet(2.8)


def light():
    c = C
    return B(c["d1"] - 2.9, c["d1"] - 1.3, -18.8, 18.8, -18.4, -11.8)


def camera():
    c = C
    return (
        B(-7.0, -5.4, -19, 19, -16, 19.6)
        .union(B(-5.4, 3.0, -8, 8, -5, 11))
        .union(cx(7.0, 0, 3.0, 3.0, 11.0))
        .union(B(-11, -7, -9, 9, -10, 4))
    )


def bracket(front=True):
    "folded 1.5 mm bracket, two bends; pivot screw plus one lock screw in an arc slot"
    c = C
    x0 = P["X0"] + P["te"]
    px, _, pz = c["piv"]
    t = c["ear"]
    yi = c["w"] / 2 + 0.4
    s = B(x0, x0 + t, -yi - t, yi + t, 470.0, 500.0).union(B(x0, x0 + t, -yi - t, yi + t, 500.0, 503.0))
    ear = (
        cq.Workplane("XZ")
        .polyline(
            [
                (x0, 470),
                (x0 + 9, 470),
                (px + 7, pz - 15),
                (px + 9, pz + 2),
                (px + 4, pz + 8),
                (px - 20, pz + 9),
                (px - 24, pz - 8),
                (x0, 503),
            ]
        )
        .close()
        .extrude(-t)
        .edges("|Y")
        .fillet(3.0)
    )
    slot = None
    for g in (1, -1):
        e = ear.translate((0, yi if g > 0 else -yi - t, 0))
        e = e.cut(cy(2.1, px, pz, -40, 40))
        [
            e := e.cut(cy(1.65, px - 10 * math.cos(math.radians(a)), pz + 10 * math.sin(math.radians(a)), -40, 40))
            for a in range(4, 54, 4)
        ]
        s = s.union(e)
    for g in (1, -1):
        for z in CAMZ:
            s = s.cut(cx(1.65, g * CAMY, z, x0 - 1, x0 + 3))
    s = s.cut(B(x0 - 1, x0 + 3, -10, 10, 482, 490))
    s = s.val()
    return s if front else s.mirror("YZ", cq.Vector(0, 0, 0))


def camscrews(front=True):
    c = C
    px, _, pz = c["piv"]
    x0 = P["X0"] + P["te"]
    yo = c["w"] / 2 + 0.4 + c["ear"]
    a = math.radians(c["tilt"] if front else c["tiltr"])
    o = []
    for g in (1, -1):
        for r, x, z in ((1.95, px, pz), (1.45, px - 10 * math.cos(a), pz + 10 * math.sin(a))):
            o.append(
                cy(r, x, z, *sorted((g * (yo - 7), g * yo)))
                .union(cy(r * 1.85, x, z, *sorted((g * yo, g * (yo + 2.0)))))
                .val()
            )
        for z in CAMZ:
            o.append(cx(1.45, g * CAMY, z, x0 - 6, x0 + 1.5).union(cx(2.8, g * CAMY, z, x0 + 1.5, x0 + 3.2)).val())
    s = cq.Compound.makeCompound(o)
    return s if front else s.mirror("YZ", cq.Vector(0, 0, 0))


def parts():
    "name: (shape, density or fixed g, material, body)"
    D = {
        "Tub": (tray(), 2.66, "5083-H32 sheet 2 mm, one folded blank"),
        "Deck": (lid(), 2.66, "5754-H22 sheet 0.8 mm"),
        "BodyRivnuts": (rivnuts(), 2.8, "aluminium M3 rivet nuts"),
        "LidScrews": (lidscrews(), 7.85, "steel"),
        "BoardStandoffs": (standoffs(), 2.7, "aluminium posts"),
        "BatteryStraps": (straps(), 0.9, "hook and loop strap"),
    }
    for n, f in (("Front", True), ("Rear", False)):
        D["CameraPod" + n] = (place(pod(), f), 1.01, "PA12")
        D["CameraCover" + n] = (place(cover(), f), 1.01, "PA12")
        D["CameraWindow" + n] = (place(window(), f), 1.19, "PMMA")
        D["Camera" + n] = (place(camera(), f), None, "purchased, 30 g allowance")
        D["CameraBracket" + n] = (bracket(f), 2.70, "5754-H22 sheet 1.5 mm")
        D["CameraScrews" + n] = (camscrews(f), 7.85, "steel")
    D["LightFront"] = (place(light(), True), None, "purchased, 15 g allowance")
    return D
