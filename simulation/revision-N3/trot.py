"""Demonstration trot on a flat floor, not a robust controller. Known state, many other settings fall. Columns of build/trot.npy: time, qpos.
Stance and swing: stance forces from a small least-squares balance controller, swing feet on Raibert targets. Records qpos.
"""

import numpy as np
import mujoco as mj
import sys
import os
import xml.etree.ElementTree as ET


def world(R="."):
    t = ET.parse(R + "/build/robot.xml")
    r = t.getroot()
    w = r.find("worldbody")
    for g in list(w.findall("geom")):
        if (g.get("name") or "").startswith("tread") or g.get("type") == "cylinder" or g.get("name") is None:
            w.remove(g)
    if w.find("geom[@name='floor']") is None:
        ET.SubElement(w, "geom", name="floor", type="plane", size="30 30 .1", contype="2", conaffinity="1")
    else:
        w.find("geom[@name='floor']").set("size", "30 30 .1")
    for l in ("FL", "FR"):
        ft = t.find(f".//body[@name='{l}Foot']")
        for i, (x, y) in enumerate([(-0.03, -0.049), (-0.03, 0.049), (0.03, -0.049), (0.03, 0.049)]):
            ET.SubElement(
                ft,
                "geom",
                name=f"{l}SolePad{i}",
                type="sphere",
                pos=f"{x} {y} -.034",
                size=".006",
                contype="1",
                conaffinity="2",
                group="3",
            )
    m = mj.MjModel.from_xml_string(ET.tostring(r, encoding="unicode"))
    m.eq_solref[:, 0] = 0.004
    m.geom_solref[:, 0] = 0.008
    m.opt.cone = 1
    m.opt.impratio = 10
    import json

    neu = json.load(open(R + "/simulation/neutral.json"))
    for l in (
        "FL",
        "FR",
        "RL",
        "RR",
    ):  # KNEE STOP: hard bumper at 151 deg, on the knee itself and not only on the crank
        j = m.joint(l + "Knee").id
        m.jnt_limited[j] = 1
        m.jnt_range[j] = [np.radians(12) - neu[l][2], np.radians(151) - neu[l][2]]
        m.jnt_solref[j] = [0.004, 1]
    return m


if __name__ == "__main__":
    m = world()
    d = mj.MjData(m)
    legs = ["FL", "FR", "RL", "RR"]
    K = {m.key(i).name: m.key_qpos[i].copy() for i in range(m.nkey)}
    NM = [m.geom(i).name for i in range(m.ngeom)]
    P = dict(T=0.32, duty=0.54, v=1.3, h=0.415, lift=0.065, dur=9.5, ramp=1.8, kx=0.12, outy=0.150, xf=0.255, xr=-0.262)
    for a in sys.argv[1:]:
        k, v = a.split("=")
        P[k] = float(v)
    for l in ("FL", "FR"):
        m.dof_damping[m.joint(l + "FootPitch").dofadr[0]] = 0.05
        m.dof_damping[m.joint(l + "FootRoll").dofadr[0]] = 0.05
    d.qpos[:] = K["Standing"]
    d.qpos[2] = 0.428
    mj.mj_forward(m, d)
    ch = m.body("Chassis").id
    M = m.body_subtreemass[ch]
    dt = m.opt.timestep
    dj = [[m.joint(l + j).dofadr[0] for j in ("HAA", "HFE", "Knee")] for l in legs]
    act = [[m.actuator(l + j).id for j in ("HAA", "HFE", "KFE")] for l in legs]
    bod = [m.body(l + ("Foot" if i < 2 else "Shank")).id for i, l in enumerate(legs)]
    sh = [m.body(l + "Shank").id for l in legs]
    Kn = np.array([-0.114835843, 0.096, 0.209218391])
    Bl = np.array([-0.265, 0.155, 0.022])
    loc = [None, None, Bl - Kn, (Bl - Kn) * [1, -1, 1]]
    hz = [0.04, 0.04, 0.022, 0.022]

    def foot(i):
        return d.xpos[bod[i]].copy() if i < 2 else d.xpos[sh[i]] + d.xmat[sh[i]].reshape(3, 3) @ loc[i]

    I = np.diag([0.33, 0.75, 0.85])
    J = np.zeros((3, m.nv))
    Jr = np.zeros((3, m.nv))
    ph0 = [0, 0.5, 0.5, 0]
    lo = [foot(i) for i in range(4)]
    sw = [False] * 4
    rec = []
    tq = []
    sp = []
    vf = np.zeros(3)
    bad = {}
    yaw_d = 0.0
    lat = 0.0
    for n in range(int(P["dur"] / dt)):
        t = n * dt
        s = np.clip((t - 0.6) / P["ramp"], 0, 1)
        vd = P["v"] * s * s * (3 - 2 * s)
        mj.mj_step1(m, d)
        com = d.subtree_com[ch].copy()
        mj.mj_subtreeVel(m, d)
        vel = d.subtree_linvel[ch].copy()
        vf += 0.02 * (vel - vf)
        Rb = d.xmat[ch].reshape(3, 3)
        om = d.qvel[3:6]
        omw = Rb @ om
        roll = np.arctan2(Rb[2, 1], Rb[2, 2])
        pit = -np.arcsin(np.clip(Rb[2, 0], -1, 1))
        yaw = np.arctan2(Rb[1, 0], Rb[0, 0])
        ph = [((t - 0.6) / P["T"] + p) % 1.0 if t > 0.6 else 0.0 for p in ph0]
        st = [p < P["duty"] for p in ph]
        q = np.zeros((4, 3))
        cy, sy = np.cos(yaw), np.sin(yaw)
        Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
        F = []
        S = [i for i in range(4) if st[i]]
        b = np.zeros(6)
        b[0] = M * np.clip(9 * (vd - vel[0]), -5, 5)
        b[1] = M * np.clip(9 * (0 - vel[1]) - 14 * (d.qpos[1]), -4, 4)
        b[2] = M * (9.81 + 150 * (P["h"] - d.qpos[2]) - 18 * vel[2])
        b[3:] = I @ np.array(
            [260 * (0 - roll) - 24 * omw[0], 260 * (0 - pit) - 24 * omw[1], 70 * (0 - yaw) - 14 * omw[2]]
        )
        if S:
            A = np.zeros((6, 3 * len(S)))
            pf = [foot(i) - [0, 0, hz[i]] for i in S]
            for k, p in enumerate(pf):
                r = p - com
                A[:3, 3 * k : 3 * k + 3] = np.eye(3)
                A[3:, 3 * k : 3 * k + 3] = [[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]]
            W = np.sqrt(np.array([1.0, 1.0, 3.0, 12.0, 12.0, 5.0]))
            f = np.linalg.solve((A.T * W**2) @ A + 1e-3 * np.eye(3 * len(S)), (A.T * W**2) @ b).reshape(-1, 3)
            f[:, 2] = np.clip(f[:, 2], 0, 330)
            mu = 0.65
            hh = np.linalg.norm(f[:, :2], axis=1)
            f[:, :2] *= np.minimum(1, mu * f[:, 2] / np.maximum(hh, 1e-6))[:, None]
        for i, l in enumerate(legs):
            p = foot(i)
            mj.mj_jac(m, d, J, Jr, p, sh[i] if i > 1 else bod[i])
            Jl = J[:, dj[i]]
            v = J @ d.qvel
            bias = d.qfrc_bias[dj[i]]
            if st[i]:
                k = S.index(i)
                tau = -Jl.T @ f[k]
                sw[i] = False
            else:
                if not sw[i]:
                    lo[i] = p.copy()
                    sw[i] = True
                u = (ph[i] - P["duty"]) / (1 - P["duty"])
                x0 = P["xf"] if i < 2 else P["xr"]
                hip = np.array([x0, (1 if i % 2 == 0 else -1) * P["outy"], 0])
                Tst = P["duty"] * P["T"]
                rem = (1 - u) * (1 - P["duty"]) * P["T"]
                tgt = d.qpos[:3] + Rz @ hip + vf * [1, 1, 0] * (rem + Tst / 2) + P["kx"] * (vf - np.array([vd, 0, 0]))
                tgt[2] = hz[i] - 0.004
                c = 0.5 - 0.5 * np.cos(np.pi * min(1, u / 0.92))
                dc = 0.5 * np.pi / 0.92 * np.sin(np.pi * min(1, u / 0.92)) / ((1 - P["duty"]) * P["T"])
                pd = lo[i] + (tgt - lo[i]) * c
                zb = P["lift"] * np.sin(np.pi * u) ** 1.2
                pd[2] += zb
                vdF = (tgt - lo[i]) * dc
                vdF[2] += P["lift"] * np.pi * np.cos(np.pi * u) / ((1 - P["duty"]) * P["T"]) * 0.9
                tau = Jl.T @ (np.array([900, 900, 900]) * (pd - p) + np.array([28, 28, 28]) * (vdF - v)) + bias
            tau = tau.copy()
            tau = np.clip(tau, -28, 28)
            d.ctrl[act[i]] = tau
            q[i] = tau
        mj.mj_step2(m, d)
        if n % 8 == 0:
            rec.append(np.r_[t, d.qpos])
        tq.append(q.ravel())
        sp.append(np.r_[vel, roll, pit, yaw, d.qpos[2]])
        for c in d.contact:
            a, b_ = NM[c.geom[0]], NM[c.geom[1]]
            if not ("Sole" in a + b_ or "Shank_sphere" in a + b_):
                bad[a + "/" + b_] = bad.get(a + "/" + b_, 0) + 1
        if Rb[2, 2] < 0.6 or d.qpos[2] < 0.2:
            print("fell at", round(t, 2))
            break
    tq = np.array(tq)
    sp = np.array(sp)
    k = sp[len(sp) // 2 :]
    print(
        "speed mean",
        k[:, 0].mean().round(2),
        "min/max",
        k[:, 0].min().round(2),
        k[:, 0].max().round(2),
        "height",
        k[:, 6].min().round(3),
        k[:, 6].max().round(3),
        "roll/pitch max deg",
        np.degrees(np.abs(k[:, 3:5]).max(0)).round(1),
        "peak torque HAA/HFE/KFE",
        np.abs(tq)[:, [0, 3, 6, 9]].max().round(1),
        np.abs(tq)[:, [1, 4, 7, 10]].max().round(1),
        np.abs(tq)[:, [2, 5, 8, 11]].max().round(1),
        "rms",
        np.sqrt((tq[len(tq) // 2 :] ** 2).mean(0)).max().round(1),
        "dist",
        d.qpos[0].round(2),
        "other contacts",
        bad,
    )
    np.save("build/trot.npy", np.array(rec))
    if d.qpos[2] < 0.3 or k[:, 0].mean() < 1.0 or np.degrees(np.abs(k[:, 3:5]).max()) > 15:
        raise SystemExit("Trot failed")
