"""Release package in build/N3/release: STEP per part, DXF for flat parts, drawing sheets as one PDF, parts list as CSV."""

import os
import re
import csv
import math
import cadquery as cq
import numpy as np
from archive import OUT
import assembly as RN
import thigh_plates as PL
import hip_bracket as HB
import foot as FT
import front_shank as FS
import shank as SN
import body as BD
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

D = str(OUT / "release")
[os.makedirs(D + "/" + k, exist_ok=True) for k in ("step", "dxf")]
p = dict(PL.P)
cams = BD.parts()
one = lambda s, k=0: cq.Workplane(obj=(s.val() if hasattr(s, "val") else s).Solids()[k])
AL7 = "EN AW-7075 T6"
AL6 = "EN AW-6082 T6"
AL5 = "EN AW-5754 H22"
PA = "PA12, multi jet fusion or laser sintering"
ge = "General tolerance ISO 2768-m"
pr = "General tolerance ±0.3 mm or 0.3 %"
S = [  # file, shape, qty, material, make, finish, critical notes, dxf plane
    (
        "thigh_inner_plate",
        PL.inner(p),
        "2 + 2 mirrored",
        AL7 + ", 6 mm",
        "Waterjet or laser, then ream the knee bore",
        "Anodise, mask nothing",
        [
            "Knee bore 10 H7, axis square to the face within 0.05",
            "Drive holes 6 x 4.5, position 0.2; hip holes 8 x 4.5, position 0.2",
            "Edge finish Ra 3.2 or better in the two windows; break all edges 0.3. Edges are fatigue critical",
        ],
        "XZ",
    ),
    (
        "thigh_outer_plate",
        PL.outer(p),
        "2 + 2 mirrored",
        AL7 + ", 5 mm",
        "Waterjet or laser, then ream the knee bore",
        "Anodise",
        ["Knee bore 10 H7", "Drive holes 6 x 4.5, position 0.2", "Edge finish Ra 3.2; break edges 0.3"],
        "XZ",
    ),
    (
        "hip_spacer",
        PL.spacer_hip(p),
        "4",
        AL7 + ", bar 40 mm",
        "Turn and drill",
        "Anodise",
        ["Length 26.80 ± 0.02, both faces parallel within 0.02", "8 holes 4.5 on 31.0 pitch circle, position 0.1"],
        None,
    ),
    (
        "knee_shaft",
        PL.shaft(p),
        "4",
        AL7 + ", bar 12 mm",
        "Turn, tap M5 both ends",
        "Hard anodise 25 to 40 µm, grind the 12 mm journal to 12 h7 after coating",
        ["Ends 10 g6, shoulder to shoulder 46.20 ± 0.02", "Journal runout to ends 0.02; shoulder radius 0.3 maximum"],
        None,
    ),
    (
        "hip_bracket",
        HB.bracket(),
        "2 + 2 mirrored",
        AL6 + ", 5 mm",
        "Laser cut, two 90 degree bends, inside radius 12",
        "Anodise",
        [
            "Bend across the rolling direction. If the shop cannot hold R12 without cracks: bend in T4, then age to T6",
            "Inside width between flanges 46.2 +0.1/0",
            "Ring holes 6 x 4.5 on both flanges coaxial within 0.15: drill after bending",
        ],
        None,
    ),
    (
        "hip_doubler",
        HB.doubler(),
        "2 + 2 mirrored",
        AL7 + ", 4 mm",
        "Waterjet or laser",
        "Anodise",
        ["8 holes 4.5, position 0.1 to the bracket", "Bond to the bracket with structural epoxy before bolting"],
        "YZ",
    ),
    (
        "ankle_ring",
        FT.ring(),
        "2",
        AL7,
        "Turn, cross-drill",
        "Anodise",
        [
            "Pin bores 6 mm, press fit for a 6 m6 pin, opposite bores coaxial within 0.03",
            "Inner edge radius 1.4: the bellows can touch here",
        ],
        None,
    ),
    (
        "knee_sleeve",
        SN.sleeve(SN.P),
        "4",
        AL7 + ", tube",
        "Turn",
        "None on the outside: bonded",
        ["Bore 14 H7, outside 17.0 -0.1, bond gap 0.05 per side"],
        None,
    ),
    (
        "rod_bushing",
        SN.spool(SN.P),
        "4",
        AL7,
        "Turn, tap M6",
        "Anodise, mask the outside",
        ["Seat 8 H7 x 1.4 deep, bond into the shank"],
        None,
    ),
    (
        "body_tray",
        BD.tray(),
        "1",
        "EN AW-5083 H32, 2 mm",
        "Laser cut, 8 main bends and 4 small tabs, inside radius 4, blank supplied as DXF with bend lines",
        "Anodise or bare; mask the drive seats",
        [
            "Drive holes 6 x 4.5 on 64.0 pitch circle, position 0.15; pilot 56.4 +0.1/0, two axes 120.0 ± 0.1 apart",
            "End walls parallel, 412.0 ± 0.5 inside; square to the floor within 0.3 over the drive seat",
            "Fold end-wall returns first, then side flanges and tabs, end walls last. 26 M3 rivet nuts after folding",
        ],
        "FLAT",
    ),
    (
        "body_cover",
        BD.lid(),
        "1",
        AL5 + ", 0.8 mm",
        "Laser cut, two deep sides and two short rims folded",
        "Powder coat outside",
        ["Inside width 210.2 +0.4/0", "All 26 screws carry load: the cover closes the body tube"],
        None,
    ),
    (
        "knee_pad_front",
        RN.bumper(),
        "1 + 1 mirrored",
        "TPU, 60 Shore D",
        "3D print",
        "None",
        ["Bond to the outer thigh plate; 48 mm from knee axis to floor face"],
        None,
    ),
    (
        "knee_pad_rear",
        RN.bumper(r=39.0, hole=5.0),
        "1 + 1 mirrored",
        "TPU, 60 Shore D",
        "3D print",
        "None",
        ["Bond to the outer thigh plate; 39 mm from knee axis to floor face"],
        None,
    ),
    (
        "camera_bracket",
        cq.Workplane(obj=BD.bracket()),
        "2",
        AL5 + ", 1.5 mm",
        "Laser cut, two bends R1.5",
        "Anodise black",
        ["Inside width between ears 46.8 +0.2/0"],
        None,
    ),
    (
        "foot_sole",
        FT.sole(),
        "2, plus spares",
        "Polyurethane sheet 85 to 90 Shore A, 3 mm",
        "Waterjet or die cut",
        "None",
        [
            "Underside is one flat plane: flatness 0.3 after bonding",
            "Needs a static grip of about 0.8 or more on the stair surface",
        ],
        "XY",
    ),
    (
        "foot_body",
        FT.body(),
        "2",
        PA,
        "3D print",
        "Vapour smooth, seal inside",
        [
            "Bearing seats 8 H7 after reaming, opposite seats coaxial within 0.05",
            "Glue socket for the bellows 23.4 x 8 deep",
        ],
        None,
    ),
    (
        "front_shank",
        FS.build(),
        "1 + 1 mirrored",
        PA,
        "3D print in one piece. The duct is open at both ends, so powder can be blown out",
        "Vapour smooth, seal the duct",
        [
            "Knee bore 17.0 +0.05/0 for the bonded sleeve",
            "Fork bores 8 H7 after reaming, coaxial within 0.05",
            "Glue socket for the bellows 23.4 x 8 deep; hose outlet 22 outside",
        ],
        None,
    ),
    (
        "rear_shank",
        SN.beam(SN.P),
        "1 + 1 mirrored",
        PA,
        "3D print, blow powder out through the 10 mm drain",
        "Vapour smooth",
        ["Knee bore 17.0 +0.05/0", "Mould or bond the rubber ball over the core"],
        None,
    ),
    (
        "bellows",
        FT.bellows((-0.28, 0, 0.96), -15.0),
        "2, plus spares",
        "Silicone or TPU, 60 Shore A",
        "Mould straight, 20 mm bore, 23.1 mm cuffs",
        "None",
        [
            "Shown at the standing bend; mould it straight, 46.5 between cuffs",
            "Glue 8 mm into both sockets with a flexible adhesive",
            "Life at 35 to 58 degrees of bend is untested",
        ],
        None,
    ),
    ("camera_pod", BD.pod(), "2", PA, "3D print", "Black", ["Same part front and rear"], None),
    ("camera_cover", BD.cover(), "2", PA, "3D print", "Black", ["Seal with 1 mm foam cord"], None),
    (
        "camera_window",
        BD.window(),
        "2",
        "PMMA, 1.5 mm",
        "Laser cut",
        "Anti-reflective film if glare shows in tests",
        ["Bond with clear silicone"],
        "YZ",
    ),
]


def paths(s, d):
    cq.exporters.export(
        cq.Workplane(obj=s.val() if hasattr(s, "val") else s),
        str(OUT / "v.svg"),
        opt=dict(
            width=1000,
            height=1000,
            marginLeft=0,
            marginTop=0,
            showAxes=False,
            projectionDir=d,
            showHidden=False,
            strokeWidth=0.1,
        ),
    )
    t = open(str(OUT / "v.svg")).read()
    m = re.search(r"scale\(([-\d.e]+), ?([-\d.e]+)\)\s*translate", t)
    o = []
    for q in re.findall(r'<path d="([^"]+)"', t):
        c = [tuple(map(float, v.split(","))) for v in re.findall(r"[-\d.e]+,[-\d.e]+", q)]
        o.append(np.array(c))
    bb = (s.val() if hasattr(s, "val") else s).BoundingBox()
    L = bb.DiagonalLength
    al = np.vstack(o)
    md = np.median(al, 0)
    o = [a for a in o if np.abs(a - md).max() < 1.2 * L]
    return o


SHADE = {"front_shank", "rear_shank", "foot_body"}


def shade(v, d, up, px=900):
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy

    q, t = v.tessellate(0.08, 0.15)
    pd = vtk.vtkPolyData()
    P = vtk.vtkPoints()
    [P.InsertNextPoint(*a.toTuple()) for a in q]
    C = vtk.vtkCellArray()
    [C.InsertNextCell(3, a) for a in t]
    pd.SetPoints(P)
    pd.SetPolys(C)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(pd)
    n.SetFeatureAngle(35)
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(n.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    a.GetProperty().SetColor(0.78, 0.81, 0.84)
    a.GetProperty().SetAmbient(0.25)
    r = vtk.vtkRenderer()
    r.SetBackground(1, 1, 1)
    r.AddActor(a)
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    w.SetSize(px, px)
    w.SetMultiSamples(8)
    w.AddRenderer(r)
    b = v.BoundingBox()
    c = np.array([b.xmin + b.xmax, b.ymin + b.ymax, b.zmin + b.zmax]) / 2
    k = r.GetActiveCamera()
    k.SetFocalPoint(*c)
    k.SetPosition(*(c + np.array(d, float) / np.linalg.norm(d) * 800))
    k.SetViewUp(*up)
    k.ParallelProjectionOn()
    k.SetParallelScale(b.DiagonalLength / 2)
    r.ResetCameraClippingRange()
    w.Render()
    g = vtk.vtkWindowToImageFilter()
    g.SetInput(w)
    g.Update()
    im = vtk_to_numpy(g.GetOutput().GetPointData().GetScalars()).reshape(px, px, 3)[::-1][6:-6, 6:-6]
    return im, b.DiagonalLength * (px - 12) / px


pdf = PdfPages(D + "/VacuPed-N3-drawings.pdf")
rows = []
for k, (n, s, q, mat, mk, fin, nt, dx) in enumerate(S):
    v = s.val() if hasattr(s, "val") else s
    cq.exporters.export(cq.Workplane(obj=v), f"{D}/step/{n}.step")
    b = v.BoundingBox()
    rho = (
        2.81
        if "7075" in mat
        else (
            2.7
            if "6082" in mat
            else (
                2.66
                if "5754" in mat or "5083" in mat
                else 1.01 if "PA12" in mat else 1.19 if "PMMA" in mat else 1.2 if "uret" in mat else 1.15
            )
        )
    )
    g = v.Volume() * rho * 1e-3
    if dx == "FLAT":
        import ezdxf

        ft, LN = BD.flat()
        print("blank", round(ft.val().Volume()), "folded", round(v.Volume()), "pieces", len(ft.solids().vals()))
        bbf = ft.val().BoundingBox()
        print("blank size", round(bbf.xlen, 1), round(bbf.ylen, 1))
        cq.exporters.export(ft.section(1.0), f"{D}/dxf/{n}.dxf")
        dd = ezdxf.readfile(f"{D}/dxf/{n}.dxf")
        dd.layers.add("BEND", color=1)
        [dd.modelspace().add_line(a_, b_, dxfattribs={"layer": "BEND"}) for a_, b_ in LN]
        dd.saveas(f"{D}/dxf/{n}.dxf")
        cq.exporters.export(cq.Workplane(obj=ft.val()), f"{D}/step/{n}_flat.step")
    elif dx:
        at = {"XZ": (0, (b.ymin + b.ymax) / 2, 0), "YZ": ((b.xmin + b.xmax) / 2, 0, 0), "XY": (0, 0, b.zmin + 1.6)}[dx]
        f = cq.Workplane(dx, origin=at).add(v).section()
        f = {
            "XZ": lambda: f.rotate((0, 0, 0), (1, 0, 0), -90),
            "YZ": lambda: f.rotate((0, 0, 0), (0, 1, 0), -90),
            "XY": lambda: f,
        }[dx]()
        z = f.val().BoundingBox().zmin
        cq.exporters.export(f.translate((0, 0, -z)), f"{D}/dxf/{n}.dxf")
    fig = plt.figure(figsize=(16.54, 11.69))
    ax0 = fig.add_axes([0, 0, 1, 1])
    ax0.axis("off")
    ax0.set_xlim(0, 420)
    ax0.set_ylim(0, 297)
    ax0.plot([8, 412, 412, 8, 8], [8, 8, 289, 289, 8], "k", lw=1.2)
    vs = [
        ("Front, looking along y", (0, -1, 0)),
        ("Side, looking along x", (1, 0, 0)),
        ("Top, looking down z", (0, 0, 1)),
        ("Overview", (1, -1, 0.8)),
    ]
    box = [np.array([[-50.0, -50.0], [50.0, 50.0]])]
    P = [(t, box if n in SHADE else paths(s, d)) for t, d in vs]  # printed parts are shaded below
    ext = [
        (
            min(a[:, 0].min() for a in w),
            max(a[:, 0].max() for a in w),
            min(a[:, 1].min() for a in w),
            max(a[:, 1].max() for a in w),
        )
        for _, w in P
    ]
    W = [e[1] - e[0] for e in ext]
    H = [e[3] - e[2] for e in ext]
    cellw, cellh = [128, 128, 128, 128], [104, 104, 104, 104]
    sc = min(min(cellw[i] / W[i], cellh[i] / H[i]) for i in range(3))
    std = [5, 4, 3, 2, 1.5, 1, 0.75, 0.5, 0.4, 0.33, 0.25, 0.2]
    sc = next((x for x in std if x <= sc), sc)
    cen = [(82, 222), (226, 222), (82, 92), (226, 92)]
    if n in SHADE:
        sz = [(b.xlen, b.zlen), (b.ylen, b.zlen), (b.xlen, b.ylen)]
        vw = [((0, -1, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, 1)), ((0, 0, 1), (0, 1, 0)), ((1, -1, 0.6), (0, 0, 1))]
        W = [q_[0] for q_ in sz] + [b.DiagonalLength]
        H = [q_[1] for q_ in sz] + [b.DiagonalLength]
        sc = next((x for x in std if x <= min(min(cellw[i] / W[i], cellh[i] / H[i]) for i in range(3))), 0.2)
        ext = [(-a / 2, a / 2, -c_ / 2, c_ / 2) for a, c_ in zip(W, H)]
        for i in range(4):
            im, L_ = shade(v, *vw[i])
            z = sc if i < 3 else 100 / L_
            cxx, cyy = cen[i]
            ax0.imshow(
                im,
                extent=(cxx - L_ * z / 2, cxx + L_ * z / 2, cyy - L_ * z / 2, cyy + L_ * z / 2),
                aspect="auto",
                zorder=0,
                clip_on=True,
            )
        ax0.set_xlim(0, 420)
        ax0.set_ylim(0, 297)
        P = [(t, []) for t, _ in P]
    for i, (t, w) in enumerate(P):
        z = sc if i < 3 else min(sc, 115 / W[3], 96 / H[3])
        mx, my = (ext[i][0] + ext[i][1]) / 2, (ext[i][2] + ext[i][3]) / 2
        cxx, cyy = cen[i]
        for a in w:
            ax0.plot(
                cxx + (a[:, 0] - mx) * z,
                cyy + (a[:, 1] - my) * z * (1 if i < 9 else 1),
                "k",
                lw=0.55 if len(a) > 0 else 0.5,
                solid_capstyle="round",
            )
        hw, hh = W[i] * z / 2, H[i] * z / 2
        ax0.text(cxx, cyy + min(hh, 52) + 7.5, t, ha="center", fontsize=9, color="#333")
        if i < 3:
            ax0.annotate(
                "", (cxx - hw, cyy - hh - 4), (cxx + hw, cyy - hh - 4), arrowprops=dict(arrowstyle="<->", lw=0.6)
            )
            ax0.text(cxx, cyy - hh - 8.2, f"{W[i]:.1f}", ha="center", fontsize=8.5)
            ax0.annotate(
                "", (cxx - hw - 4, cyy - hh), (cxx - hw - 4, cyy + hh), arrowprops=dict(arrowstyle="<->", lw=0.6)
            )
            ax0.text(cxx - hw - 6.2, cyy, f"{H[i]:.1f}", va="center", ha="center", rotation=90, fontsize=8.5)
    X = 304
    ax0.plot([X - 4, X - 4], [8, 289], "k", lw=0.8)
    y = 279
    ax0.text(X, y, n.replace("_", " ").capitalize(), fontsize=17, weight="bold")
    y -= 9
    import textwrap

    def put(h, t, sz=9.5, wd=50):
        global y
        ax0.text(X, y, h, fontsize=8.5, color="#666")
        y -= 5
        for l in textwrap.wrap(t, wd):
            ax0.text(X, y, l, fontsize=sz)
            y -= 4.9
        y -= 2.6

    put("Drawing", f"VacuPed N3-{k+1:02d}, sheet {k+1} of {len(S)}")
    put("Quantity per robot", q)
    put("Material", mat)
    put("Make", mk)
    put("Finish", fin)
    put("Mass", f"{g:.1f} g")
    put("Tolerance", pr if "PA12" in mat else ge)
    ax0.text(X, y, "Critical", fontsize=8.5, color="#666")
    y -= 5
    for t in nt:
        for j, l in enumerate(textwrap.wrap(t, 48)):
            ax0.text(X + (0 if j == 0 else 3), y, ("• " if j == 0 else "") + l, fontsize=9.5)
            y -= 4.9
        y -= 1.2
    put_y = 30
    ax0.text(X, put_y, "Dimensions in mm. Scale %g:1 on A3." % sc, fontsize=8.5)
    ax0.text(
        X,
        put_y - 5,
        "Geometry not dimensioned here: see the STEP" + (" and DXF" if dx else "") + " file.",
        fontsize=8.5,
    )
    ax0.text(X, put_y - 10, "Release state: PROPOSAL, fabrication hold.", fontsize=8.5, weight="bold")
    ax0.text(X, put_y - 15, "2026-12-28", fontsize=8.5)
    pdf.savefig(fig)
    plt.close(fig)
    rows.append([f"N3-{k+1:02d}", n, q, mat, mk, fin, round(g, 1), f"step/{n}.step", f"dxf/{n}.dxf" if dx else ""])
    print(n, round(g, 1), "scale", sc, flush=True)
pdf.close()
w = csv.writer(open(D + "/parts-made.csv", "w"))
w.writerow(["No", "Part", "Qty", "Material", "Make", "Finish", "Mass g each", "STEP", "DXF"])
w.writerows(rows)
B = [
    ("maxon HEJ 50 drive", "12", "Existing choice"),
    ("Flanged polymer bearing 12/14 x 15, flange 20 x 1", "8", "Knee. Static pressure rating about 80 MPa or more"),
    ("Flanged polymer bearing 6/8 x 6, flange 11", "8", "Ankle; ream flange to fit"),
    ("Hardened dowel 6 m6 with 9 mm head, 10 to 12 mm long", "8", "Ankle pins, turned from dowel stock"),
    ("Screw M4 x 40, titanium grade 5", "32", "Hip spacer"),
    ("Screw M4 x 16 low head", "32", "Hip bracket to hip-roll drive"),
    ("Screw M4 x 12", "24", "Hip bracket ring, outer"),
    ("Screw M4 x 16", "24", "Inner thigh plate to knee drive"),
    (
        "Screw M4 x 8 low head",
        "24",
        "Body end wall to hip-roll drive, 6 mm into the drive: confirm against the drive drawing",
    ),
    ("Screw M5 x 12 with washer", "8", "Knee shaft, thread lock, about 4 kN preload"),
    ("Thrust washer 12.3/20 x 1, polymer", "4", "Knee, inner side"),
    ("Suction hose 22/24, about 530 mm", "2", "Tightest bend in use about 65 mm"),
    ("Rivet nut and screw M3 x 8 low head", "26 of each", "Body cover to body"),
    ("Aluminium spacer 6 mm round, M3, 85 mm long", "4", "Controller board posts"),
    ("Screw M3 x 8 low head", "8", "Board posts"),
    ("Hook and loop strap 20 mm, about 250 mm", "2", "Battery"),
    ("Rivet nut and screw M3 x 8", "8 of each", "Camera brackets"),
    (
        "Global shutter colour camera, 5 MP, 2.74 µm, 4 mm M12 lens, about 38 x 38 mm",
        "1",
        "Front. Confirm module size before printing the pod",
    ),
    ("Global shutter camera, 2 MP, about 90 degrees wide, 38 x 38 mm", "1", "Rear"),
    ("LED bar 37 x 6 mm", "1", "Front pod"),
    ("Battery, vacuum unit, LiDAR, controller board", "1 each", "Unchanged"),
]
w = csv.writer(open(D + "/parts-bought.csv", "w"))
w.writerow(["Item", "Qty per robot", "Note"])
w.writerows(B)
