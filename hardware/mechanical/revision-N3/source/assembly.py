"""Build every N3 part in the standing frame and write BReps and structure.json to build/N3. Run from any directory."""

import math
import cadquery as cq
import numpy as np
from archive import *
import body as BD
import foot as FT
import front_shank as FS
import hip_bracket as HB
import hose as HS
import shank as SN
import thigh_common as T
import thigh_plates as PL

PN = dict(PL.P)
angf = -41.61155
ANK = V(265.0, 155.0, 40.0)


def shF(s):
    s = s.val() if hasattr(s, "val") else s
    return s.mirror("YZ", V(0, 0, 0)).rotate(*Y, angf).translate(V(*Kf))  # front shank frame -> standing, front left


def shR(s):
    return sh2g(s.val() if hasattr(s, "val") else s)


def hip(leg, s):
    s = (s.val() if hasattr(s, "val") else s).translate(V(265.0, 96.0, 370.0))
    return s if leg == "F" else s.mirror("YZ", V(0, 0, 0))


def hoses(ro=12.0, ri=11.0, LT=530.0):
    "hose shape solved as an elastic rod in the standing pose; split where the shank half ends"
    q = FS.P["stub"]
    X, R, g, w, st = HS.solve(HS.frames(0, -43.342, 84.95), q["e"], q["d"], LT)
    print("hose tightest bend", round(R), "mm, gap", round(g, 1), w)
    fr = HS.frames(0, -43.342, 84.95)
    d = HS.SD(fr, q["d"])
    d /= np.linalg.norm(d)
    P = np.vstack([X[0] - d * 14, X[0], X[2::2] if len(X) % 2 == 0 else X[2::2]])
    P = np.vstack([P[:-1], X[-1]]) if np.linalg.norm(P[-1] - X[-1]) < 8 else np.vstack([P, X[-1]])
    k = 10
    out = []
    for a, b in ((0, k), (k, len(P) - 1)):
        ed = cq.Edge.makeSpline(
            [V(*v) for v in P[a : b + 1]],
            tangents=[
                V(*(P[a + 1] - P[max(a - 1, 0)])).normalized(),
                V(*(P[min(b + 1, len(P) - 1)] - P[b - 1])).normalized(),
            ],
        )
        t0 = ed.tangentAt(0)
        f = (
            lambda r: cq.Workplane(cq.Plane(origin=ed.startPoint().toTuple(), normal=t0.toTuple()))
            .circle(r)
            .sweep(cq.Workplane(obj=cq.Wire.assembleEdges([ed])), transition="round")
        )
        out.append(f(ro).cut(f(ri)))
    return out


def bolts40():
    o = []
    for x, z in PL.HIPB:
        o.append(T.cyl(x, z, 1.98, 7.2, 46).union(T.cyl(x, z, 3.5, 46, 50.0)).cut(T.cyl(x, z, 1.5, 48, 51)).val())
    return cq.Compound.makeCompound(o)


def bumper(r=48.0, a0=99.0, a1=147.0, y0=92.2, y1=104.2, hole=7.0):
    "knee rest pad: holds the folded knee 48 mm above the floor so the front hose passes underneath"
    c = T.cyl
    b = T.P["boss_r"]
    q = [(0, 0)] + [
        (-80 * math.sin(math.radians(a)), 80 * math.cos(math.radians(a))) for a in (a0 - 6, (a0 + a1) / 2, a1 + 6)
    ]
    s = (
        c(0, 0, r, y0, y1)
        .intersect(
            cq.Workplane(obj=T.poly(q, y0 - 1, y1 + 1))
            if not hasattr(T.poly(q, y0 - 1, y1 + 1), "val")
            else T.poly(q, y0 - 1, y1 + 1)
        )
        .union(c(0, 0, b + 2.2, 92.2, y1 - 4))
    )
    for a in (a0 + 11, a1 - 11):
        s = s.cut(c(-(r - 14) * math.sin(math.radians(a)), (r - 14) * math.cos(math.radians(a)), hole, 0, 120))
    s = s.cut(c(0, 0, b + 0.05, 0, 120)).cut(c(0, 0, 13.0, 97.2, 120)).cut(PL.outer(PN))
    return s


def yokebolts():
    o = []
    yh, zh = HB.P["haa"]
    a = HB.P["x0"]
    b = a + HB.P["t"] + HB.P["dbl"]
    for k in range(8):
        q = math.radians(22.5 + 45 * k)
        y, z = yh + 15.5 * math.sin(q), zh + 15.5 * math.cos(q)
        o.append(
            HB.cyl("x", 1.98, (y, z), a - 6, b)
            .union(HB.cyl("x", 3.5, (y, z), b, b + 2.8))
            .cut(HB.cyl("x", 1.25, (y, z), b + 1.2, b + 3))
            .val()
        )
    return cq.Compound.makeCompound(o)


def replaced():
    P = SN.P
    F = dict(SN.P, pin=FS.PIN)
    H0, H1 = hoses()
    t = lambda n: th(rd("RL_" + n)).rotate(V(0, 0, 114), V(0, 1, 114), 120)
    c0, c1 = T.cable()[0]
    D = {}
    for n, (s_, r, m) in BD.parts().items():
        s_ = s_.val() if hasattr(s_, "val") else s_
        g = 30.0 if n.startswith("Camera") else 15.0
        D[n] = (s_, r if r else g / (s_.Volume() * 1e-3), m, "Chassis")
    for l in ("FL", "FR", "RL", "RR"):
        D[l + "_BoltHAA"] = (BD.haascrews(l), 7.85, "steel", "Chassis")
    TH = dict(
        Thigh=(PL.inner(PN), 2.81, "7075-T6 sheet 6 mm"),
        HipSpacer=(PL.spacer_hip(PN), 2.81, "7075-T6 turned"),
        OuterCheek=(PL.outer(PN), 2.81, "7075-T6 sheet 5 mm"),
        KneeShaft=(PL.shaft(PN), 2.81, "7075-T6 hard anodised"),
        KneeScrews=(comp(*[q for q in (T.screws(dict(T.P, knee_y0=40.0)))]), 7.85, "steel"),
        WasherKnee=(T.cyl(0, 0, 10, 46, 47).cut(T.cyl(0, 0, 6.15, 0, 120)), 1.5, "polymer bearing estimate"),
        Bumper=(bumper(), 1.15, "TPU 60D estimate"),
        KFECover=(t("KFECover"), None, None),
        KFEIn=(t("KFEIn"), None, None),
        Jumper1=(c1, 2.0, "hose or effective cable density"),
        BoltKFE=(bolts("BoltKFE", 1.0), 7.85, "steel"),
        BoltThigh=(bolts40(), 4.43, "titanium grade 5"),
        Spacer=(SN.spacer(P), 1.01, "PA12 estimate"),
    )
    pn, ins = FT.pins()
    ftp = lambda s: (s.val() if hasattr(s, "val") else s).translate(ANK)
    for leg, f, sh in (("R", rearL, shR), ("F", frontL, shF)):
        L = {n: (f(s.val() if hasattr(s, "val") else s), r, m, "Thigh") for n, (s, r, m) in TH.items()}
        L["Jumper0"] = (f(c0.val()), 2.0, "hose or effective cable density", "Carrier")
        if leg == "R":
            L["Bumper"] = (f(bumper(r=39.0, hole=5.0).val()), 1.15, "TPU 60D estimate", "Thigh")
        L["Yoke"] = (hip(leg, HB.bracket()), 2.70, "6082-T6 sheet 5 mm, two bends", "Carrier")
        L["HipDoubler"] = (hip(leg, HB.doubler()), 2.81, "7075-T6 sheet 4 mm", "Carrier")
        L["BoltYoke"] = (hip(leg, yokebolts()), 7.85, "steel", "Chassis")
        L["BoltHFE"] = (rd(leg + "L_BoltHFE").translate(V(0, -2, 0)), 7.85, "steel", "Carrier")
        for n in ("HFECover", "HFEIn", "HFEOut"):
            L[n] = (rd(f"{leg}L_{n}").translate(V(0, -2.5, 0)), None, None, "Carrier")
        q = P if leg == "R" else F
        bm = SN.beam(SN.P) if leg == "R" else FS.build()
        L["BushLug"] = (sh(SN.spool(q)), 2.81, "aluminium", "Shank")
        L["KneeSleeve"] = (sh(SN.sleeve(q)), 2.81, "aluminium", "Shank")
        L["BushKnee"] = (sh(comp(SN.bush(q), SN.bush(q, True))), 1.5, "polymer bearing estimate", "Shank")
        if leg == "R":
            L["RearBeam"] = (sh(bm), 1.01, "PA12 estimate", "Shank")
            b = SN.ball(P).cut(bm)
            L["Ball"] = (sh(max(b.solids().vals(), key=lambda s: s.Volume())), 1.15, "elastomer estimate", "Shank")
            L["Heel"] = (sh(SN.heel(P)), 1.15, "elastomer estimate", "Shank")
        else:
            L["DuctShank"] = (sh(bm), 1.01, "PA12 estimate", "Shank")
            L["Hose0"] = (H0.val(), 1.05, "hose estimate", "Shank")
            L["Hose1"] = (H1.val(), 1.17, "hose estimate", "Chassis")
            L["AnklePins"] = (ftp(comp(*pn)), 7.85, "hardened steel", "Foot")
            L["AnkleRing"] = (ftp(FT.ring()), 2.81, "7075-T6", "Foot")
            L["AnkleBush"] = (ftp(comp(*FT.bushes())), 1.5, "polymer bearing estimate", "Foot")
            L["Bellows"] = (
                ftp(FT.bellows((-math.sin(math.radians(16.61)), 0, math.cos(math.radians(16.61))), -15.0)),
                1.15,
                "elastomer estimate",
                "Foot",
            )
            L["Plenum"] = (ftp(FT.body()), 1.01, "PA12 estimate", "Foot")
            L["Sole"] = (ftp(FT.sole()), 1.2, "polyurethane estimate", "Foot")
        for n, (s, r, m, b) in L.items():
            c = b == "Chassis"
            D[f"{leg}L_{n}"] = (s, r, m, b if c else f"{leg}L{b}")
            D[f"{leg}R_{n}"] = (right(s), r, m, b if c else f"{leg}R{b}")
    return D


BODYGONE = (
    {"CameraFront", "CameraRear", "FrontLens", "FrontMountCable", "LEDAllowance"}
    | {f"Bush{l}{i}" for l in ("FL", "FR", "RL", "RR") for i in range(6)}
    | {"Ring" + l for l in ("FL", "FR", "RL", "RR")}
)
GONE = ["Fork", "ClipKnee", "BoltFork", "BridgeBolts", "Knuckle", "CupL", "CupR", "SealL", "SealR"]


def write():
    "BReps to build/N3/parts, structure.json with masses and inertias. Untouched parts keep their archived rows."
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    import shutil

    shutil.rmtree(OUT / "parts", ignore_errors=True)
    (OUT / "parts").mkdir(parents=True)
    drop = BODYGONE | {f"{l}_{n}" for l in ("FL", "FR", "RL", "RR") for n in GONE}
    rows = [p for p in structure() if p["name"] not in drop]
    by = {p["name"]: p for p in rows}
    for n, (s, rho, mat, body) in replaced().items():
        s = shape(s)
        BRepTools.Write_s(s.wrapped, str(OUT / "parts" / (n + ".brep")))
        o = by.get(n)
        if rho is None:
            rho = o["kg"] * 1e6 / rd(n).Volume()
            mat = o["material"]
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(s.wrapped, g)
        sg = 1 if g.Mass() > 0 else -1
        c = g.CentreOfMass()
        I = g.MatrixOfInertia()
        e = dict(
            name=n,
            body=body,
            material=mat,
            source="finished volume x density",
            kg=sg * g.Mass() * rho * 1e-6,
            center_mm=[c.X(), c.Y(), c.Z()],
            inertia_kg_m2=[[sg * I.Value(i, j) * rho * 1e-12 for j in (1, 2, 3)] for i in (1, 2, 3)],
        )
        if o:
            o.update(e)
        else:
            rows.append(e)
    (OUT / "structure.json").write_text(json.dumps(rows, indent=1))
    return rows


if __name__ == "__main__":
    rows = write()
    print(len(rows), "rows,", round(sum(p["kg"] for p in rows), 4), "kg without electronics")
