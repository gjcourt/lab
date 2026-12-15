"""Two-seat roadster frame: first-pass beam stress check and tube sizing (07-011, R15).

Takes road_layout.py's outline frame (every tube it draws), joins tube ends that meet at a node,
and solves it as a 3-D steel beam frame with frame_fea.py's element. Masses from road_layout's
parts are lumped at the nearest frame node; wheel loads enter at the frame nodes where the Mazda
MX-5 ND subframes would bolt on (approximated by the front and rear suspension-box nodes until the
ND underbody dimensions are turned into coordinates). Loads are balanced by inertia (inertia
relief) with a 3-2-1 support taking only the residual.

Cases (road car, not track): torsion stiffness; 3 g bump; 1.2 g cornering; 1.2 g braking; braking
+ cornering at 0.9 g each. Each tube starts at 25.4 x 1.65 mm and steps up a size until its ends
are at or below the welded yield (180 MPa) in every case.

Limits: an outline frame (no gussets, no crash members in load), linear, rigid joints, subframe
mounts approximated, no buckling or crash analysis. A sizing pass, not a crash validation.

Run: ~/.venvs/cadquery/bin/python road_fea.py
"""

from __future__ import annotations

import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

import frame_fea as f
import road_layout as r

E, RHO, SY_WELD = f.E, f.RHO, f.SY_WELD
CATALOGUE = [(25.4, 1.65), (25.4, 2.11), (31.75, 1.65), (31.75, 2.11), (31.75, 2.41), (38.1, 2.11), (38.1, 2.41), (38.1, 3.05), (44.45, 3.05)]
SUBDIV = 4
G = 9.81


def section(t):
    d, w = t
    di = d - 2 * w
    a = math.pi / 4 * (d * d - di * di)
    i = math.pi / 64 * (d**4 - di**4)
    return a, i, i / (d / 2)


def frame_members():
    """Record every tube road_layout.frame() draws, then merge ends that meet."""
    segs = []
    real = r.tube

    def rec(p, q, d=c_d()):
        segs.append((np.array(p, float), np.array(q, float)))
        return real(p, q, d)

    r.tube = rec
    try:
        r.frame()
    finally:
        r.tube = real
    nodes: list[np.ndarray] = []

    def nid(p):
        for k, n in enumerate(nodes):
            if np.linalg.norm(n - p) < 2.0:
                return k
        nodes.append(p)
        return len(nodes) - 1

    members = [(nid(p), nid(q)) for p, q in segs if np.linalg.norm(q - p) > 5]
    # a tube passing through another member's node (within 3 mm) is split there, so crossings join
    split = []
    for a, b in members:
        pa, pb = nodes[a], nodes[b]
        d = pb - pa
        L = np.linalg.norm(d)
        inner = []
        for k, n in enumerate(nodes):
            if k in (a, b):
                continue
            t = np.dot(n - pa, d) / L**2
            if 0.02 < t < 0.98 and np.linalg.norm(pa + t * d - n) < 3.0:
                inner.append((t, k))
        chain = [a] + [k for _, k in sorted(inner)] + [b]
        split += list(zip(chain, chain[1:]))
    return np.array(nodes), sorted(set(tuple(m) for m in split))


def c_d():
    return 25.4


def build(sizes):
    nodes, members = frame_members()
    xyz = list(nodes)
    elems = []
    for m, (a, b) in enumerate(members):
        chain = [a]
        for s in range(1, SUBDIV):
            xyz.append(nodes[a] + (nodes[b] - nodes[a]) * s / SUBDIV)
            chain.append(len(xyz) - 1)
        chain.append(b)
        for s in range(SUBDIV):
            elems.append((chain[s], chain[s + 1], m, s == 0, s == SUBDIV - 1))
    return np.array(xyz), elems, members, len(nodes)


def solve(xyz, elems, sizes, loads, fixed):
    ndof = 6 * len(xyz)
    rows, cols, vals, cache = [], [], [], []
    for i, j, m, _, _ in elems:
        a, inertia, _ = section(sizes[m])
        R, L = f.local_frame(xyz[i], xyz[j])
        T = np.kron(np.eye(4), R)
        kl = f.k_local(a, inertia, L)
        kg = T.T @ kl @ T
        dofs = np.r_[6 * i : 6 * i + 6, 6 * j : 6 * j + 6]
        rows.append(np.repeat(dofs, 12))
        cols.append(np.tile(dofs, 12))
        vals.append(kg.ravel())
        cache.append((T, kl, dofs))
    K = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof)).tocsr()
    F = np.zeros(ndof)
    for n, v in loads.items():
        F[6 * n : 6 * n + 3] += v
    fix = sorted({6 * n + d for n, ds in fixed.items() for d in ds})
    free = np.setdiff1d(np.arange(ndof), fix)
    Kff = K[free][:, free] + 1e-6 * coo_matrix((np.ones(len(free)), (np.arange(len(free)), np.arange(len(free))))).tocsr()
    u = np.zeros(ndof)
    u[free] = spsolve(Kff.tocsc(), F[free])
    st = []
    for (i, j, m, ei, ej), (T, kl, dofs) in zip(elems, cache):
        fl = kl @ (T @ u[dofs])
        a, _, z = section(sizes[m])
        si = abs(fl[0]) / a + math.hypot(fl[4], fl[5]) / z
        sj = abs(fl[6]) / a + math.hypot(fl[10], fl[11]) / z
        st.append((si, sj, ei, ej, m))
    return u, st


def mass_of(xyz, elems, sizes):
    return sum(section(sizes[m])[0] * np.linalg.norm(xyz[j] - xyz[i]) * RHO for i, j, m, *_ in elems)


def nearest(xyz, n_real, p):
    return int(np.argmin(np.linalg.norm(xyz[:n_real] - p, axis=1)))


def mounts(xyz, n_real):
    """Frame nodes standing in for the ND subframe mounts: the front suspension box (x -250..+200)
    and the rear box around the axle, lower and upper rails, per side."""
    out = {}
    for tag, x0, x1 in (("front", -260, 210), ("rear", r.WHEELBASE - 330, r.WHEELBASE + 10)):
        for s in (1, -1):
            sel = [k for k in range(n_real) if x0 <= xyz[k][0] <= x1 and s * xyz[k][1] > 50]
            out[(tag, s)] = sel
    return out


def cases(xyz, n_real, parts):
    sprung = [p for p in parts if not any(w in p.name for w in ("tire", "wheel 17", "upright", "halfshaft", "misc", "frame"))]
    masses: dict[int, float] = {}
    for p in sprung:
        k = nearest(xyz, n_real, np.array(p.solid.Center().toTuple()))
        masses[k] = masses.get(k, 0) + p.mass
    m_tot = sum(masses.values())
    cx = sum(m * xyz[k][0] for k, m in masses.items()) / m_tot
    cz = sum(m * xyz[k][2] for k, m in masses.items()) / m_tot
    wb, tf, tr = r.WHEELBASE, r.TRACK_F, r.TRACK_R
    mt = mounts(xyz, n_real)
    out = {}
    for name, (ax, ay, az) in {"bump_3g": (0, 0, 3.0), "corner_1.2g": (0, 1.2, 1.0), "brake_1.2g": (1.2, 0, 1.0), "brake+corner": (0.9, 0.9, 1.0)}.items():
        W = m_tot * G
        fz_f = W * az * (1 - cx / wb) + W * ax * cz / wb  # braking: +ax moves load forward
        fz_r = W * az * cx / wb - W * ax * cz / wb
        loads: dict[int, np.ndarray] = {}
        for k, m in masses.items():  # inertia
            loads[k] = loads.get(k, 0) + m * G * np.array([ax, -ay, -az])
        for tag, fz, tw in (("front", fz_f, tf), ("rear", fz_r, tr)):
            dfz = W * ay * cz / (2 * tw) * (fz / (fz_f + fz_r)) * 2 if ay else 0
            for s in (1, -1):
                fz_s = fz / 2 + s * dfz  # +ay = lateral accel to the left: load moves right... sign only sets which side
                fx = -fz_s / max(az, 1e-6) * ax if ax else 0  # braking force on the tyre (rearward on the car)
                fy = fz_s / max(az, 1e-6) * ay
                nodes = mt[(tag, s)]
                for k in nodes:
                    loads[k] = loads.get(k, 0) + np.array([-fx, fy, fz_s]) / len(nodes)
        out[name] = loads
    return out, m_tot


def run(sizes=None, verbose=True):
    xyz, elems, members, n_real = build(None)
    sizes = sizes or {m: CATALOGUE[0] for m in range(len(members))}
    parts = r.build()
    load_cases, m_tot = cases(xyz, n_real, parts)
    # 3-2-1 support at the rear mounts and one front node: carries only the residual
    mt = mounts(xyz, n_real)
    rl, rr, fl = mt[("rear", 1)][0], mt[("rear", -1)][0], mt[("front", 1)][0]
    support = {rl: (0, 1, 2), rr: (0, 2), fl: (2,)}
    res = {}
    for name, loads in load_cases.items():
        u, st = solve(xyz, elems, sizes, loads, support)
        res[name] = st
    # torsion: 1000 N m couple on the front mounts, rear mounts fixed
    fL, fR = mt[("front", 1)], mt[("front", -1)]
    y = np.mean([xyz[k][1] for k in fL])
    fz = 1000e3 / (2 * y)
    tl = {k: np.array([0, 0, fz / len(fL)]) for k in fL}
    tl.update({k: np.array([0, 0, -fz / len(fR)]) for k in fR})
    u, st = solve(xyz, elems, sizes, tl, {k: (0, 1, 2) for k in mt[("rear", 1)] + mt[("rear", -1)]})
    dz = np.mean([u[6 * k + 2] for k in fL]) - np.mean([u[6 * k + 2] for k in fR])
    kt = 1000 / math.degrees(math.atan(dz / (2 * y)))
    mass = mass_of(xyz, elems, sizes)
    worst = {name: max(max(si, sj) for si, sj, *_ in st) for name, st in res.items()}
    if verbose:
        print(f"{len(members)} members, {n_real} nodes; sprung mass lumped {m_tot:.0f} kg")
        print(f"tube mass {mass:.1f} kg; torsional stiffness {kt:.0f} N m/deg")
        for name, w in worst.items():
            print(f"  {name:13s} peak {w:5.0f} MPa {'ok' if w <= SY_WELD else 'OVER'}")
    return sizes, res, mass, kt, members


def size_frame(max_iter=25):
    _, _, members, _ = build(None)
    sizes = {m: CATALOGUE[0] for m in range(len(members))}
    for it in range(max_iter):
        sizes, res, mass, kt, _ = run(sizes, verbose=False)
        over = set()
        for st in res.values():
            for si, sj, ei, ej, m in st:
                if max(si, sj) > SY_WELD:
                    over.add(m)
        print(f"iter {it}: {len(over)} members over, tube {mass:.1f} kg, torsion {kt:.0f} N m/deg")
        if not over:
            break
        for m in over:
            k = CATALOGUE.index(sizes[m])
            if k + 1 < len(CATALOGUE):
                sizes[m] = CATALOGUE[k + 1]
    return sizes


if __name__ == "__main__":
    run()
    print("--- sizing ---")
    sizes = size_frame()
    _, _, mass, kt, members = run(sizes)
    from collections import Counter

    print("sizes:", dict(Counter(f"{d}x{w}" for d, w in sizes.values())))
    print(f"frame estimate with 25% for nodes, gussets, brackets: {mass * 1.25:.0f} kg (layout model assumes {r.frame()[0].mass:.0f} kg)")
