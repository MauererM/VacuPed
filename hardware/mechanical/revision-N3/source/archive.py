"""Paths, frames and access to the archived revision L parts.

Standing frame: mm, x forward, y left, z up, floor at z 0.
Thigh frame: origin on the knee axis, z towards the hip axis.
Shank frame: origin on the knee axis, z up along the shank.
"""

import json
from pathlib import Path
import cadquery as cq
import numpy as np
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape

ROOT = Path(__file__).resolve().parents[4]
MECH = ROOT / "hardware/mechanical"
OUT = ROOT / "build/N3"
V = cq.Vector
Y = (V(0, 0, 0), V(0, 1, 0))


def rdb(f):
    s = TopoDS_Shape()
    BRepTools.Read_s(s, str(f), BRep_Builder())
    return cq.Shape.cast(s)


def rd(n):
    """Archived revision L part by name."""
    return rdb(MECH / "parts" / (n + ".brep"))


def _tilt(a, b):
    u = (a - b) * [1, 0, 1]
    return np.degrees(np.arctan2(u[0], u[2]))


K = np.array([-114.835842677, 96.0, 209.218390805])  # rear left knee
B = np.array([-265, 155, 22])  # rear ball
H = np.array([-265, 96, 370.0])  # rear hip pitch axis
ang = _tilt(K, B)
a = _tilt(H, K)
Hf = np.array([265, 96, 370.0])
Kf = np.array([114.002888, 96.0, 210.0])  # front left knee
af = _tilt(Hf, Kf)


def th(s):
    return s.translate(V(*(-K))).rotate(*Y, -a)


def rearL(s):
    return s.rotate(*Y, a).translate(V(*K))


def frontL(s):
    return s.mirror("YZ", V(0, 0, 0)).rotate(*Y, af).translate(V(*Kf))


def right(s):
    return s.mirror("XZ", V(0, 0, 0))


def sh2g(s):
    return s.rotate(*Y, ang).translate(V(*K))


def shape(s):
    return s.val() if hasattr(s, "val") else s


def comp(*q):
    return cq.Compound.makeCompound([shape(x) for x in q])


def bolts(n, dy):
    """Archived rear left screw group, shifted along its axis."""
    return cq.Compound.makeCompound([q.translate(V(0, dy, 0)) for q in th(rd("RL_" + n)).Solids()])


def structure():
    return json.loads((MECH / "structure.json").read_text())
