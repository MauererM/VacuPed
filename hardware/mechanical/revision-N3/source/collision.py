"""Refresh the collision hulls in simulation/revision-N3/template.xml from build/N3/parts. Run assembly.py first.

MuJoCo collides with the convex hull of each mesh, so only hull corners are stored.
"""
import re
import numpy as np
from scipy.spatial import ConvexHull
from archive import OUT, ROOT, rdb

PATH = ROOT / "simulation/revision-N3/template.xml"
ANKLE = np.array([0.265, 0.155, 0.04])
KNEE = np.array([0.114002888, 0.096, 0.21])


def points(leg, part, tol):
    return np.array([q.toTuple() for q in rdb(OUT / "parts" / f"{leg}_{part}.brep").tessellate(tol)[0]]) / 1e3


def cloud(leg, name):
    part = {"ForkO": "DuctShank", "ForkI": "DuctShank"}.get(name, name.split("_")[0])
    v = points(leg, part, 0.3)
    s = 1 if leg[1] == "L" else -1
    if name.startswith("Thigh_"):
        d = np.hypot(v[:, 0] - (0.265 if leg[0] == "F" else -0.265), v[:, 2] - 0.37)
        v = v[d > 0.066] if name == "Thigh_lo" else v[d < 0.075]
    if name.startswith("Fork"):
        up = (KNEE - ANKLE) * [1, 0, 1]
        up /= np.linalg.norm(up)
        side = (v[:, 1] - s * ANKLE[1]) * s
        v = v[((v - ANKLE * [1, s, 1]) @ up < 0.085) & (side > 0.004 if name == "ForkO" else side < -0.004)]
    return v


def refresh(text):
    def sub(m):
        leg, name = m[2][:2], m[2][2:]
        part = OUT / "parts" / f"{leg}_{name.split('_')[0].replace('ForkO', 'DuctShank').replace('ForkI', 'DuctShank')}.brep"
        if leg not in ("FL", "FR", "RL", "RR") or not part.exists():
            return m[0]
        v = cloud(leg, name)
        v = v[ConvexHull(v).vertices]
        return m[1] + " ".join("%.5f" % q for q in v.ravel()) + '"'

    return re.sub(r'(<mesh name="(\w+)" vertex=")[^"]*"', sub, text)


if __name__ == "__main__":
    PATH.write_text(refresh(PATH.read_text()))
    print(PATH.name, PATH.stat().st_size, "bytes")
