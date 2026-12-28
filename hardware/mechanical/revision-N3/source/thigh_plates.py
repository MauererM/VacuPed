"""VacuPed thigh, revision N: two flat laser or waterjet cut plates and one turned hip spacer. Thigh frame as in thigh_common.py."""

from thigh_common import P as PM, cyl, poly, hull2, tangent, HIPB, KB, NUB, ext, soften, window, frame
import cadquery as cq
import math

P = dict(PM)
P.update(
    in0=40.0,
    in1=46.0,
    hip0=13.2,
    neck_w=19.5,
    neck_z=(176.0,),
    hip_r=20.5,
    sp_ro=20.0,
    sp_ri=11.7,
    strut=10.0,
    rear_strut=9.5,
    apex=10.0,
    boss_r=11.5,
    front_x=(-8.0, 31.0),
    waist=0,
    win2=None,
    neck2=5.0,
    shaft_len0=40.4,
)


def inner(p=P):
    y0, y1 = p["in0"], p["in1"]
    q = dict(p)
    s, _, _ = frame(q, y0, y1, p["front_x"], p["strut"])
    w = (
        poly(window(q, p["front_x"], p["strut"], 5.0), y0 - 1, y1 + 1)
        .edges("|Y")
        .fillet(p["apex"] * 0.48)
        .cut(cyl(0, 114, p["ring_r"] - 0.2, y0 - 2, y1 + 2))
    )
    s = s.cut(w)
    s = s.union(
        cyl(0, 114, 39.8, y0, y1).intersect(cq.Workplane().box(30, 40, 54).translate((-15 - 23.7, 43, 109)))
    )  # skid seat
    s = s.union(
        poly(
            [(p["front_x"][0], 56), (p["front_x"][0] + 2, 82), (-19, 82), (-19, 79.0), (-12.5, 72.0), (-9.3, 64.5)],
            y0,
            y1,
        )
    )
    s = soften(s, p, (66, 92), (y0, y1), (3.0, 2.0, 1.2))
    n = p["neck_w"]
    s = s.union(cyl(0, 220, p["hip_r"], y0, y1))
    # neck: waisted by two big circles so it blends into ring and hip disc
    nk = poly([(-36, 130), (-n, 165), (-n, 185), (-20.4, 219), (20.4, 219), (n, 185), (n, 165), (36, 130)], y0, y1)
    s = s.union(nk.cut(cyl(0, 114, 30, y0 - 1, y1 + 1)))
    for z in (0,):
        for sg in (1, -1):
            for pt in ((sg * n, 165), (sg * n, 185)):
                try:
                    t = (
                        s.edges("|Y")
                        .edges(cq.selectors.NearestToPointSelector((pt[0], (y0 + y1) / 2, pt[1])))
                        .fillet(12.0)
                    )
                    if t.val().isValid():
                        s = t
                except Exception:
                    pass
    s = s.cut(cyl(0, 114, p["ring_ri"], 0, 60)).cut(cyl(0, 220, p["sp_ri"], 0, 60))
    if p["win2"]:
        a, zc, h = p["win2"]
        s = s.cut(
            poly([(-a, zc - h), (a, zc - h), (a, zc + h), (-a, zc + h)], y0 - 1, y1 + 1)
            .edges("|Y")
            .fillet(min(a, h) * 0.7)
        )
    for x, z in KB:
        s = s.cut(cyl(x, z, p["bolt_r"], 30, 60))
    for x, z in HIPB:
        s = s.cut(cyl(x, z, p["bolt_r"], 30, 60))
    s = s.cut(cyl(-31.3, 114, 1.5, 30, 60))
    return s.cut(cyl(0, 0, p["neck_r"], 0, 60))


def spacer_hip(p=P, y1=None):
    y1 = y1 or p["in0"]
    s = cyl(0, 220, p["sp_ro"], p["hip0"], y1).cut(cyl(0, 220, p["sp_ri"], 0, 60))
    if p["waist"]:
        for x, z in HIPB:
            a = math.atan2(x, z - 220) + math.radians(22.5)
            s = s.cut(
                cyl(
                    (p["sp_ro"] + p["waist"] - 3.6) * math.sin(a),
                    220 + (p["sp_ro"] + p["waist"] - 3.6) * math.cos(a),
                    p["waist"],
                    0,
                    60,
                )
            )
    for x, z in HIPB:
        s = s.cut(cyl(x, z, p["bolt_r"], 0, 60))
    return s


def outer(p=P):
    import thigh_common as T

    q = dict(p)
    n = T.NUB
    y0, y1 = p["rear_y0"], p["rear_y1"]
    s = T.rear(dict(PM, **{k: p[k] for k in ("rear_y1", "rear_strut")}))
    for x, z in NUB:
        s = s.cut(cyl(x, z, 4.0, y0 - 1, y1 + 1))
    return s


def shaft(p=P, bore=2.1):
    return (
        cyl(0, 0, p["shaft_r"], p["in1"], p["rear_y0"])
        .union(cyl(0, 0, p["neck_r"], p["in0"] + 0.3, p["rear_y1"] - 0.3))
        .cut(cyl(0, 0, bore, 0, 120))
    )
