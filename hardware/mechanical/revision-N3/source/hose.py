"""Front suction hose as an elastic rod with clamped ends, solved over poses, to pick the best outlet on the shank. mm, chassis frame, front left leg."""

import numpy as np
from scipy.optimize import minimize

rad = np.radians
LF = 227.4


def rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def frames(a, h, k):
    u = rx(rad(a))
    A = np.array([206.0, 60, 430])
    B = A + u @ np.array([59.0, 36, -60])
    th = u @ ry(rad(h))
    K = B - th[:, 2] * 220
    sh = u @ ry(rad(h + k))
    return A, B, u, th, K, sh


mx = np.array([-1.0, 1, 1])
T = lambda fr, p: fr[1] + (np.asarray(p, float) * mx - [0, 0, 220]) @ fr[3].T  # thigh-frame point -> chassis
S = lambda fr, p: fr[4] + (np.asarray(p, float) * mx) @ fr[5].T  # shank-frame point -> chassis
SD = lambda fr, d: (np.asarray(d, float) * mx) @ fr[5].T
RH = 12.0
YMAX = 198.0


def obstacles(fr):
    o = [
        (T(fr, (0, 36, 114)), T(fr, (0, 82, 114)), 36.0),
        (T(fr, (0, 95, 2)), T(fr, (0, 95, 78)), 15.0),
        (T(fr, (12, 95, 40)), T(fr, (18, 95, 85)), 12.0),
        (T(fr, (0, 43, 5)), T(fr, (0, 43, 100)), 16.0),
        (T(fr, (0, 40, 150)), T(fr, (0, 28, 220)), 22.0),
        (T(fr, (0, -60, 220)), T(fr, (0, 8, 220)), 36.0),
        (S(fr, (3, 60, -5)), S(fr, (5, 60, -70)), 17.0),
        (S(fr, (2, 59, -120)), S(fr, (0, 59, -LF + 45)), 24.0),
        (S(fr, (0, 30, -LF)), S(fr, (0, 88, -LF)), 12.0),
    ]
    return o


TUB = (np.array([0, 0, 470.0]), np.array([200.0, 105.0, 45.0]))
E0 = np.array([60.0, 94.5, 533.0])
ED = np.array([0.22, 0.975, 0.0])


def energy(z, N, l0, P0, P1, P2, P3, ob, kc=0.6):
    X = np.vstack([P0, P1, z.reshape(-1, 3), P2, P3])
    G = np.zeros_like(X)
    e = np.diff(X, axis=0)
    L = np.linalg.norm(e, axis=1)
    s = L - l0
    en = 0.5 * 4.0 * (s**2).sum()
    t = 4.0 * (s / L)[:, None] * e
    G[1:] += t
    G[:-1] -= t
    c = X[:-2] - 2 * X[1:-1] + X[2:]
    kb = 900.0 / l0**2
    en += 0.5 * kb * (c**2).sum() * 0.1
    g = kb * 0.1 * c
    G[:-2] += g
    G[1:-1] -= 2 * g
    G[2:] += g
    G[:, 2] += 0.002
    en += 0.002 * X[:, 2].sum()
    for k, (a, b, r) in enumerate(ob):
        ab = b - a
        tt = np.clip((X - a) @ ab / (ab @ ab), 0, 1)
        q = a + tt[:, None] * ab
        v = X - q
        d = np.linalg.norm(v, axis=1) + 1e-9
        pen = np.maximum(r + RH - d, 0)
        if k in (6, 7):
            pen[:9] = 0
        en += 0.5 * kc * (pen**2).sum()
        G -= kc * (pen / d)[:, None] * v
    m, hw = TUB
    r = X - m
    q = np.abs(r) - hw
    o = np.maximum(q, 0)
    d = np.linalg.norm(o, axis=1)
    ins = d == 0
    pen = np.where(ins, RH - q.max(1), np.maximum(RH - d, 0))
    pen[-9:] = 0
    dirn = np.where(ins[:, None], np.eye(3)[q.argmax(1)] * np.sign(r), np.sign(r) * o / np.maximum(d, 1e-9)[:, None])
    en += 0.5 * kc * (pen**2).sum()
    G -= kc * pen[:, None] * dirn
    pen = np.maximum(X[:, 1] - YMAX, 0)
    en += 0.5 * kc * (pen**2).sum()
    G[:, 1] += kc * pen
    return en, G[2:-2].ravel()


def solve(fr, o, d, Ltot, X0=None, N=46):
    p = S(fr, o)
    dd = SD(fr, d)
    dd /= np.linalg.norm(dd)
    l0 = Ltot / (N - 1)
    P0, P1 = p, p + dd * l0
    P3 = E0
    P2 = E0 + ED / np.linalg.norm(ED) * l0
    ob = obstacles(fr)
    global YMAX
    YMAX = max(198.0, p[1] + dd[1] * 30 + 12)
    if X0 is None:
        c = np.linspace(0, 1, N)[:, None]
        m1 = p + dd * Ltot * 0.35 + [0, 40, 0]
        m2 = E0 + ED * Ltot * 0.4
        X0 = (1 - c) ** 3 * p + 3 * c * (1 - c) ** 2 * m1 + 3 * c * c * (1 - c) * m2 + c**3 * E0
    best = None
    r = minimize(
        energy,
        X0[2:-2].ravel(),
        args=(N, l0, P0, P1, P2, P3, ob),
        jac=True,
        method="L-BFGS-B",
        options=dict(maxiter=1500, maxfun=2500),
    )
    X = np.vstack([P0, P1, r.x.reshape(-1, 3), P2, P3])
    e = np.diff(X, axis=0)
    L = np.linalg.norm(e, axis=1)
    t = e / L[:, None]
    ang = np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))
    R = l0 / np.maximum(ang, 1e-6)
    gap = 99
    w = ""
    for k, (a, b, rr) in enumerate(ob):
        ab = b - a
        tt = np.clip((X - a) @ ab / (ab @ ab), 0, 1)
        dd_ = np.linalg.norm(X - (a + tt[:, None] * ab), axis=1) - rr - RH
        if k in (6, 7):
            dd_[:9] = 99
        if dd_.min() < gap:
            gap = dd_.min()
            w = [
                "KFE",
                "outer plate",
                "outer plate+x",
                "inner plate",
                "thigh top",
                "hip drive",
                "shank",
                "fork",
                "ankle",
                "knee",
            ][k]
    return X, np.sort(R)[2], gap, w, abs(L / l0 - 1).max()
