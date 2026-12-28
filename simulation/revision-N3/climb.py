"""VacuPed reference gait. Perfect localization and known stairs. Run budget first."""
import csv, json, os, sys, time, copy
import xml.etree.ElementTree as ET
from pathlib import Path
import mujoco as mj
import numpy as np
import casadi as ca
from casadi import sin, cos, vertcat as V, horzcat as H, DM
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline, PchipInterpolator
here=Path(__file__).resolve().parent
out=here.parent/'build'
xml=ET.parse(out/'robot.xml')
model=mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding='unicode'))
ids=model.actuator_trnid[:,0]
qadr=model.jnt_qposadr[ids]
vadr=model.jnt_dofadr[ids]
neutral=json.loads((here/'neutral.json').read_text())
legs=['FL','FR','RL','RR']
offset=np.array([neutral[n] for n in legs]).ravel()
env=np.genfromtxt(here/'socket-envelope.csv',delimiter=',',names=True)
mass={r['body']:r for r in json.loads((out/'links.json').read_text())}
step=2*np.pi/19
dx,dy,km=.031,.011,.06464
LF=0.227376340  # front shank, ankle 40 mm above the sole
PD=0.030190162  # rod pin angle on the longer front shank
detail=False
def ramp(t):return .5-.5*np.cos(np.pi*np.clip(t,0,1))
def rz(a):
    return V(H(cos(a), -sin(a), 0), H(sin(a), cos(a), 0), H(0, 0, 1))


def rx(a):
    return V(H(1, 0, 0), H(0, cos(a), -sin(a)), H(0, sin(a), cos(a)))


def ry(a):
    return V(H(cos(a), 0, -sin(a)), H(0, 1, 0), H(sin(a), 0, cos(a)))


def kin(x):
    pos = x[:3]
    R = rz(x[3]) @ ry(x[4]) @ rx(x[5])

    def ref(n):
        return DM(mass[n]["com_mm"]) * 0.001 - DM([0, 0, 0.43])

    cg = mass["Chassis"]["kg"] * (pos + R @ ref("Chassis"))
    feet = []
    blocks = []
    normals = []
    knees = []
    for l, n in enumerate(legs):
        f, s = (1 if l < 2 else -1), (1 if l % 2 == 0 else -1)
        anchor = DM([f * (0.175 + dx), s * 0.06, 0])
        hip = anchor + DM([f * 0.059, s * 0.036, -0.06])
        a, h, k = ca.vertsplit(x[6 + l * 3 : 9 + l * 3])
        _, h0, k0 = neutral[n]
        u = R @ rx(s * a)
        th = u @ ry(f * h)
        sh = u @ ry(f * (h + k))
        A = pos + R @ anchor
        B = A + u @ (hip - anchor)
        K = B - th[:, 2] * 0.220
        P = B - th[:, 2] * 0.106
        pin = P - u @ ry(f * (h + k + 0.13089969 + (PD if f > 0 else 0)))[:, 2] * 0.064
        tip = K + sh @ DM([0, s * (0.048 + dy), -(LF if f > 0 else 0.24)])
        feet.append(tip)
        knees.append(K)
        normals.append(u[2, 1])
        kr = hip - ry(f * h0)[:, 2] * 0.22
        pr = hip - ry(f * h0)[:, 2] * 0.106
        pinr = pr - ry(f * (h0 + k0 + 0.13089969 + (PD if f > 0 else 0)))[:, 2] * 0.064
        for suffix, origin, rot, reference in [
            ("Carrier", A, u, anchor),
            ("Thigh", B, th @ ry(-f * h0), hip),
            ("Rod", pin, th @ ry(-f * h0), pinr),
            ("Crank", P, sh @ ry(-f * (h0 + k0)), pr),
            ("Shank", K, sh @ ry(-f * (h0 + k0)), kr),
        ]:
            part = n + suffix
            cg += mass[part]["kg"] * (origin + rot @ (ref(part) - reference))
        if f == 1:
            cg += mass[n + "Foot"]["kg"] * (tip - DM([0, 0, 0.025]))
        blocks.append(
            [(P + u[:, 1] * (s * km), 0.046), (K + u[:, 1] * (s * km * 0.8), 0.025)]
            + [(K + (tip - K) * u, 0.019) for u in [0.25, 0.5, 0.75, 0.9]]
        )
        if detail:
            blocks[-1] = [
                (P + u[:, 1] * (s * km), 0.046),
                (K + u[:, 1] * (s * 0.095), 0.026),
                (pin + th[:, 2] * (-0.114) + u[:, 1] * (s * 0.032), 0.018),
            ] + [
                (K + u[:, 1] * (s * 0.059) - sh[:, 2] * z, 0.022)
                for z in [0.065, 0.12, 0.175]
            ]
    return feet, cg / sum(v["kg"] for v in mass.values()), blocks, normals, knees


def compile_fn():
    x = ca.SX.sym("x", 18)
    F = ca.SX.sym("F", 12)
    feet, cg, blocks, normals, knees = kin(x)
    grav = sum(r["kg"] for r in mass.values()) * 9.81
    tau = ca.gradient(grav * cg[2] - ca.dot(V(*feet), F), x)[6:]
    w = V(0, 0, -grav)
    moment = V(0, 0, 0)
    for l, p in enumerate(feet):
        f = F[l * 3 : l * 3 + 3]
        w = w + f
        moment = moment + ca.cross(p - cg, f)
    return ca.Function(
        "kin",
        [x, F],
        [
            V(*feet),
            tau,
            w,
            moment,
            cg,
            V(*normals),
            H(*[v for row in blocks for v, r in row]),
            H(*knees),
        ],
    )


kinfun = compile_fn()
def turn(v, turns):
    v = np.asarray(v)
    return (
        v.reshape(-1, 3) @ Rotation.from_euler("z", turns * step).as_matrix().T
    ).ravel()


def advance(x, t):
    p = x.copy()
    p[:3] = turn(p[:3], t)
    p[2] += 0.19 * t
    p[3] += step * t
    return p


def R(x):
    return Rotation.from_euler("ZYX", x[3:6] * [1, -1, 1]).as_matrix()


def ik(x, p):
    pts = (p.reshape(4, 3) - x[:3]) @ R(x)
    pts[:, :2] *= [[1, 1], [1, -1], [-1, 1], [-1, -1]]
    X, Y, Z = pts.T
    Y = Y - 0.06
    down = np.sqrt(np.maximum(Y * Y + Z * Z - (0.084 + dy) ** 2, 0))
    a = np.arctan2(Y, -Z) - np.arctan2((0.084 + dy), down)
    down -= 0.06
    X = X - (0.234 + dx)
    b = np.array([LF, LF, 0.24, 0.24])
    k = np.arccos(
        np.clip((X * X + down * down - 0.22**2 - b * b) / (0.44 * b), -1.0, 1.0)
    )
    h = np.arctan2(X, down) - np.arctan2(b * np.sin(k), 0.22 + b * np.cos(k))
    return np.stack([a, h, k], axis=1).ravel()


def state(x):
    q = model.qpos0.copy()
    q[:3] = x[:3] + [0, 0.7, 0]
    q[3:7] = Rotation.from_matrix(R(x)).as_quat()[[3, 0, 1, 2]]
    q[qadr] = x[6:] - offset
    for l, n in enumerate(legs):
        a, h, k = q[qadr][l * 3 : l * 3 + 3]
        q[model.joint(n + "RodPin").qposadr] = -k
        q[model.joint(n + "Knee").qposadr] = k
        if l < 2:
            B = (
                R(x)
                @ Rotation.from_euler("x", a * (1 - 2 * l)).as_matrix()
                @ Rotation.from_euler("y", -h - k).as_matrix()
            )
            q[model.joint(n + "FootPitch").qposadr] = np.arctan2(B[2, 0], B[2, 2])
            q[model.joint(n + "FootRoll").qposadr] = -np.arcsin(B[2, 1])
    return q


def path(name):
    plan = np.load(here/"gait.npz",allow_pickle=False)
    xx = plan["x"]
    pp = plan["p"].copy()
    pp[:, [2, 5]] -= 0.010
    ff = plan["f"]
    knots = np.arange(-24, 48)
    xx = np.array([advance(xx[i % 24], i // 24) for i in knots])
    pp = np.array(
        [
            turn(pp[i % 24], i // 24) + np.tile([0, 0, 0.19 * (i // 24)], 4)
            for i in knots
        ]
    )
    ff = np.array([turn(ff[i % 24], i // 24) for i in knots])
    xs = CubicSpline(knots, xx)
    ps = PchipInterpolator(knots, pp)
    fs = PchipInterpolator(knots, ff)

    def pose(t):
        x = xs(t)
        p = ps(t)
        x[6:] = ik(x, p)
        return x, p, fs(t)

    return pose
def stairs(tree):
    asset = tree.find("asset")
    world = tree.find("worldbody")
    for i in range(5, 14):
        vs = [
            [
                rr * np.sin((i + j) * step),
                0.7 - rr * np.cos((i + j) * step),
                0.19 * (i - z),
            ]
            for z in (0, 1)
            for rr, j in [(0.175, -0.5), (1, -0.5), (1, 0.5), (0.175, 0.5)]
        ]
        ET.SubElement(
            asset, "mesh", name=f"wedge{i}", vertex=" ".join(map(str, np.ravel(vs)))
        )
        ET.SubElement(
            world,
            "geom",
            name=f"tread{i}",
            type="mesh",
            mesh=f"wedge{i}",
            contype="2",
            conaffinity="1",
        )
    world.find("geom[@type='cylinder']").attrib.update(pos="0 .7 1", size=".175 2.5")
    for leg in ["FL", "FR"]:
        foot = tree.find(f".//body[@name='{leg}Foot']")
        for i, (x, y) in enumerate(
            [(-0.030, -0.049), (-0.030, 0.049), (0.030, -0.049), (0.030, 0.049)]
        ):
            ET.SubElement(
                foot,
                "geom",
                name=f"{leg}SolePad{i}",
                type="sphere",
                pos=f"{x} {y} -.034",
                size=".006",
                contype="1",
                conaffinity="2",
                group="3",
            )
    return tree


def prepare():
    m = mj.MjModel.from_xml_string(
        ET.tostring(stairs(copy.deepcopy(xml)).getroot(), encoding="unicode")
    )
    m.eq_solref[:, 0] = 0.002
    m.geom_solref[:, 0] = 0.006
    m.opt.cone = 1
    m.opt.impratio = 20
    if "SOLE_MU" in os.environ:
        for i in range(m.ngeom):
            if "Sole" in m.geom(i).name:
                m.geom_priority[i] = 1
                m.geom_friction[i, 0] = float(os.environ["SOLE_MU"])
    m.geom_solimp[:, :2] = [0.995, 0.999]
    m.geom_solref[:, 0] = 0.004
    for leg in legs[:2]:
        for axis in ["Pitch", "Roll"]:
            m.jnt_stiffness[m.joint(leg + "Foot" + axis).id] = float(
                os.getenv("SPRING", 0)
            )
            m.dof_damping[m.joint(leg + "Foot" + axis).dofadr] = float(
                os.getenv("DAMP", 0.001)
            )
    # Give each leg its own contact bit. Stair geoms accept bit 1.
    for i in range(m.ngeom):
        name = m.geom(i).name
        if name[:2] in legs:
            bit = 4 << legs.index(name[:2])
            m.geom_contype[i] = 1 | bit
            m.geom_conaffinity[i] = 2 | (60 ^ bit)
            m.body_contype[m.geom_bodyid[i]] |= bit
            m.body_conaffinity[m.geom_bodyid[i]] |= 60 ^ bit
    limit = float(os.getenv("TORQUE", 28))
    assert 0 < limit <= 28
    m.actuator_ctrlrange[:] = [-limit, limit]
    return m


def execute(tag, cycles):
    m = prepare()
    d = mj.MjData(m)
    pose = path(tag)
    period = int(os.getenv("PERIOD", 12000))
    kp = float(os.getenv("KP", 600))
    kd = float(os.getenv("KD", 8))
    targets = []
    for i in range(0, period, 5):
        x, p, f = pose(i * 24 / period)
        ff = np.array(kinfun(x, f)[1]).ravel()
        targets.append(np.r_[x, ff, p])
    first = targets[0]
    last = first.copy()
    last[:6] = advance(last[:6], 1)
    last[30:] = turn(last[30:], 1) + np.tile([0, 0, 0.19], 4)
    trajectory = CubicSpline(np.arange(0, period + 1, 5), np.vstack([targets, last]))
    steps = np.arange(period)
    refs = trajectory(steps)
    speeds = trajectory(steps, 1)[:, 6:18] * 1000
    d.qpos[:] = state(first[:18])
    mj.mj_forward(m, d)
    trace = []
    detail = []
    log = []
    contacts = []
    start = time.time()
    corr = np.zeros(12)
    gain = float(os.getenv("CORR", 0.9))
    for tick in range(-400, period * cycles + 501):
        cycle, i = divmod(min(period * cycles, max(tick, 0)), period)
        ref = refs[i]
        goal = advance(ref[:6], cycle)
        err = d.qpos[:3] - goal[:3] - [0, 0.7, 0]
        z = ref[6:18]
        q = d.qpos[qadr] + offset
        v = d.qvel[vadr]
        tar = z.copy()
        vel = speeds[i] if 0 <= tick < period * cycles else np.zeros(12)
        lim = np.full(12, float(m.actuator_ctrlrange[0, 1]))
        lim[2::3] = np.minimum(
            lim[0], np.interp(np.degrees(q[2::3]), env["knee_deg"], env["torque_Nm"])
        )
        if tick % 5 == 0 and tick >= 0:
            # Use perfect base pose to compensate drift in touchdown location.
            current = goal.copy()
            current[:3] += err
            current[3:6] = Rotation.from_quat(d.qpos[[4, 5, 6, 3]]).as_euler("ZYX") * [
                1,
                -1,
                1,
            ]
            pos = turn(ref[30:], cycle) + np.tile([0, 0, 0.19 * cycle], 4)
            adjustment = ik(current, pos) - z
            for l, phase in enumerate([0, 18, 6, 12]):
                u = (i * 24 / period - phase) % 24
                sl = slice(3 * l, 3 * l + 3)
                if 1 < u < 4.6:
                    corr[sl] += 0.06 * (
                        gain * ramp((u - 1) / 2) * np.clip(adjustment[sl], -0.12, 0.12)
                        - corr[sl]
                    )
                elif u >= 5:
                    corr[sl] *= 0.98
        tar += corr
        raw = ref[18:30] + kp * (tar - q) + kd * (vel - v)
        d.ctrl[:] = np.clip(raw, -lim, lim)
        detail.append(np.r_[d.qpos, raw])
        mj.mj_step(m, d)
        force = np.zeros(4)
        other = 0
        active = []
        for j, c in enumerate(d.contact):
            g, h = [m.geom(int(k)).name for k in c.geom]
            if h.startswith("tread"):
                g, h = h, g
            vec = np.zeros(6)
            mj.mj_contactForce(m, d, j, vec)
            fv = (c.frame.reshape(3, 3).T @ vec[:3])[2]
            if abs(fv) > 0.2:
                active.append((g, h))
                if "Sole" in h or "Shank_sphere" in h:
                    force[legs.index(h[:2])] += abs(fv)
                else:
                    other += abs(fv)
        trace.append(
            np.concatenate(
                (
                    [tick],
                    q,
                    v,
                    d.actuator_force.copy(),
                    lim,
                    force,
                    [other],
                    d.qpos[:3],
                    [np.linalg.norm(d.efc_pos[:12].reshape(4, 3), axis=1).max()],
                )
            )
        )
        if tick % 10 == 0:
            log.append(
                np.r_[tick, d.qpos, d.qvel[vadr], d.ctrl, err, force, other, lim]
            )
            contacts.append(active)
        if tick % 250 == 0 or np.linalg.norm(err) > 0.12:
            print(
                tick,
                np.round(err * 1000),
                np.round(force),
                round(other),
                round(max(abs(tar - q)), 3),
                np.round(d.qpos[[12, 13, 19, 20]], 2),
                flush=True,
            )
        if np.linalg.norm(err) > 0.12:
            break
    if detail:
        np.save(out / (os.getenv("NAME", "run") + "-qraw.npy"), detail)
    np.save(out / (os.getenv("NAME", "run") + "-telemetry.npy"), np.array(trace))
    np.save(out / (os.getenv("NAME", "run") + ".npy"), np.array(log))
    (out / (os.getenv("NAME", "run") + "-contacts.json")).write_text(
        json.dumps(contacts)
    )
    print("seconds", time.time() - start)


if __name__ == "__main__":
    cycles=int(sys.argv[1]) if len(sys.argv)>1 else 2
    if not 1<=cycles<=10: raise ValueError("Specify 1 to 10 rises")
    execute("gait",cycles)
