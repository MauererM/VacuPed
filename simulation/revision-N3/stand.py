"""Lower from standing, rest on the knee pads with only the hip-roll drives holding, then stand up. Records qpos of rest + stand-up."""

import sys
import json
import numpy as np
import mujoco as mj
from trot import world

R = "."
m = world(R)
MU = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
m.geom_friction[:, 0] = MU
d = mj.MjData(m)
legs = ["FL", "FR", "RL", "RR"]
K = {m.key(i).name: m.key_qpos[i].copy() for i in range(m.nkey)}
neu = json.load(open(R + "/simulation/neutral.json"))
qa = m.jnt_qposadr[m.actuator_trnid[:, 0]]
va = m.jnt_dofadr[m.actuator_trnid[:, 0]]
NM = [m.geom(i).name for i in range(m.ngeom)]
for l in ("FL", "FR"):
    m.dof_damping[m.joint(l + "FootPitch").dofadr[0]] = 0.05
    m.dof_damping[m.joint(l + "FootRoll").dofadr[0]] = 0.05


def IK(l, x, z):
    a, b = 0.22, (0.227373 if l[0] == "F" else 0.24)
    r = np.hypot(x, z)
    k = np.pi - np.arccos(np.clip((a * a + b * b - r * r) / (2 * a * b), -1, 1))
    return np.arctan2(x, z) - np.arctan2(b * np.sin(k), a + b * np.cos(k)), k


XF, XR = [float(v) for v in (sys.argv[2].split(",") if len(sys.argv) > 2 else (".0408", ".0607"))]


def pose(zb):
    o = []
    for l in legs:
        h, k = IK(l, XF if l[0] == "F" else XR, zb - 0.06 - (0.04 if l[0] == "F" else 0.022))
        o += [0.0, h - neu[l][1], min(k, np.radians(149.5)) - neu[l][2]]
    return np.array(o)


LO = float(sys.argv[3]) if len(sys.argv) > 3 else 0.232
q = pose(0.40)
d.qpos[:] = K["Standing"]
d.qpos[2] = 0.402
d.qpos[qa] = q
for i, l in enumerate(legs):
    k = q[3 * i + 2]
    d.qpos[m.joint(l + "Knee").qposadr[0]] = k
    d.qpos[m.joint(l + "RodPin").qposadr[0]] = -k
    if i < 2:
        d.qpos[m.joint(l + "FootPitch").qposadr[0]] = q[3 * i + 1] + k
mj.mj_forward(m, d)
rec = []
pk = np.zeros(12)
T = 0
ch = m.body("Chassis").id


def run(name, dur, f, mode="on", save=True):
    global pk, T
    pk[:] = 0
    bad = {}
    q0 = d.qpos[qa].copy()
    tl = 0
    for n in range(int(dur / m.opt.timestep)):
        s = n * m.opt.timestep / dur
        s = s * s * s * (10 - 15 * s + 6 * s * s)
        u = np.clip(700 * (f(s, q0) - d.qpos[qa]) - 14 * d.qvel[va], -28, 28)
        if mode == "rest":
            v = -0.4 * np.tanh(d.qvel[va] * 20)
            v[0::3] = np.clip(u[0::3], -6, 6)
            u = v
        d.ctrl[:] = u
        mj.mj_step(m, d)
        T += m.opt.timestep
        pk = np.maximum(pk, abs(u))
        tl = max(tl, np.degrees(np.arccos(min(1, d.xmat[ch][8]))))
        for c in d.contact:
            g = NM[c.geom[0]] if NM[c.geom[1]] == "floor" else NM[c.geom[1]]
            if not ("Sole" in g or "Shank_sphere" in g):
                bad[g] = 1
        if save and n % 8 == 0:
            rec.append(np.r_[T, d.qpos])
    print(
        f"{name:9s} base {d.qpos[2]*1e3:.0f} mm x {d.qpos[0]*1e3:.0f} y {d.qpos[1]*1e3:.0f} | peak HAA/HFE/KFE {pk[0::3].max():.1f}/{pk[1::3].max():.1f}/{pk[2::3].max():.1f} | tilt max {tl:.1f} | foot tilt now",
        [round(float(np.degrees(np.arccos(np.clip(d.xmat[m.body(l + "Foot").id][8], -1, 1))))) for l in ("FL", "FR")],
        "| contact",
        sorted(bad),
    )


run("settle", 0.5, lambda s, q: pose(0.40), save=False)
run("lower", 3.0, lambda s, q: pose(0.40 + (LO - 0.40) * s), save=False)
run("rest", 4.0, lambda s, q: pose(LO) * 0 + q, "rest", False)
T = 0
run("rest", 1.0, lambda s, q: q, "rest")
run("preload", 0.8, lambda s, q: q + (pose(LO) - q) * s)
run("stand", 3.2, lambda s, q: pose(LO + (0.43 - LO) * s))
run("hold", 1.0, lambda s, q: pose(0.43))
np.save("build/stand.npy", np.array(rec))
print(round(T, 1), "s")
if abs(d.qpos[2] - 0.43) > 0.02 or d.xmat[ch][8] < 0.99:
    raise SystemExit("Stand-up failed")
