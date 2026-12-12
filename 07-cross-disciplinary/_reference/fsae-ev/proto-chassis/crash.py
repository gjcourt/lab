"""Roadster crash layout: first-order energy budgets and a static check of the surviving structure.

Not a crash simulation. For each direction: the energy to absorb (test-like speeds), the crush
stroke the layout leaves, the mean force and deceleration that implies, crush-member sizes
(thin-walled square steel tubes, Wierzbicki–Abramowicz mean crush force), and then a static,
elastic check that the frame BEHIND the crush zone carries ~1.5x the mean crush force below yield
(it must not collapse before the crush members finish crushing).

Speeds follow the US tests a homebuilt isn't required to pass but should be judged against:
frontal 56 km/h rigid barrier (NCAP), rear 80 km/h moving barrier 1,368 kg (FMVSS 301, battery
integrity), side 54 km/h moving barrier 1,500 kg (FMVSS 214) and a 32 km/h pole.

Run: ~/.venvs/cadquery/bin/python crash.py
"""

from __future__ import annotations

import numpy as np

import road_fea as rf
import road_frame as rfm
import road_layout as r

SIGMA0 = 350.0  # MPa, flow stress of mild steel tube (mean of yield ~300 and UTS ~400, est.)
STROKE_EFF = 0.75  # usable fraction of a crush length (stacked-up material, est.)


def crush_force_square(b, t, sigma0=SIGMA0):
    """Mean crush force (N) of a square tube, side b, wall t (mm): Pm = 9.56 sigma0 t^(5/3) b^(1/3)."""
    return 9.56 * sigma0 * t ** (5 / 3) * b ** (1 / 3)


def pick_square(f_target):
    for b in (50, 60, 70, 80, 90, 100):
        for t in (2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
            if crush_force_square(b, t) >= f_target:
                return b, t, crush_force_square(b, t)
    return None


import os

SY_CRASH = float(os.environ.get("SY_CRASH", 305.0))  # MPa: elastic stress allowed at the crash load (305 = first yield)
K_PEAK = float(os.environ.get("K_PEAK", 1.5))  # peak / mean crush force the safety cell must carry
SIDE_BARRIER_SHARE = 0.5  # fraction of side-barrier energy taken by the barrier's own deformable face (est.)
EXT = sorted(set(rf.CATALOGUE) | {(50.8, 1.65), (50.8, 2.11), (50.8, 3.05), (57.15, 2.11), (63.5, 1.65), (63.5, 2.11), (63.5, 3.05), (76.2, 2.11), (76.2, 3.05),
                                    (88.9, 2.41), (88.9, 3.05), (101.6, 2.41), (101.6, 3.05), (114.3, 2.41), (127.0, 2.77)}, key=lambda t: rf.section(t)[0])  # wall <= 1/45 of diameter at most


def step_up(t):
    """Lightest tube with at least 15% more section modulus (sizing for bending-dominated crash loads)."""
    z = rf.section(t)[2]
    bigger = [c for c in EXT if rf.section(c)[2] >= 1.15 * z]
    return min(bigger, key=lambda c: rf.section(c)[0]) if bigger else t


def lengths():
    """Crush lengths from the layout (mm)."""
    parts = r.build()
    bump = [p for p in parts if p.name.startswith("bumpers")][0].solid.BoundingBox()
    front = rfm.nd_point("C")[0] - bump.xmin  # bumper face to the front subframe's front mounts
    rear = bump.xmax - rfm.nd_point("N")[0]  # bumper face to the rear subframe's rear mounts (behind the drive unit)
    side = r.BODY_W / 2 - (r.SEAT_Y + r.HIP_HALF)  # body side to the occupant's hip
    return front, rear, side


def budgets(m_car):
    g = 9.81
    lf, lr, ls = lengths()
    out = []

    def row(name, e, length, nrails):
        f = e / (length * STROKE_EFF / 1000)
        out.append((name, e, length, f, f / (m_car * g), nrails))

    row("front 56 km/h rigid", 0.5 * m_car * (56 / 3.6) ** 2, lf, 2)
    mb = 1368.0  # rear: moving barrier; energy = reduced-mass KE (barrier face share ignored: conservative)
    row("rear 80 km/h barrier", 0.5 * (mb * m_car / (mb + m_car)) * (80 / 3.6) ** 2, lr, 2)
    mb = 1500.0
    row("side 54 km/h barrier", (1 - SIDE_BARRIER_SHARE) * 0.5 * (mb * m_car / (mb + m_car)) * (54 / 3.6) ** 2, ls, 1)
    row("side 32 km/h pole", 0.5 * m_car * (32 / 3.6) ** 2, ls, 1)
    return out


def crash_cases(idx, budget, k=None):
    """(nodes, direction, force) per case: k x mean crush force at the end of each crush zone."""
    k = K_PEAK if k is None else k
    f = {name: fm for name, _, _, fm, _, _ in budget}
    L = lambda *ks: [idx[q + "_L"] for q in ks]  # noqa: E731
    R_ = lambda *ks: [idx[q + "_R"] for q in ks]  # noqa: E731
    return {
        "front crush": (L("fa_lo", "fa_hi") + R_("fa_lo", "fa_hi"), np.array([1.0, 0, 0]), k * f["front 56 km/h rigid"]),
        "rear crush": (L("rr_N", "rn_hi") + R_("rr_N", "rn_hi"), np.array([-1.0, 0, 0]), k * f["rear 80 km/h barrier"]),
        "side barrier, cockpit": (L(*[f"{s}_{v}" for s in ("s1", "s2", "s3") for v in ("lo", "mid", "hi")]), np.array([0, -1.0, 0]), k * f["side 54 km/h barrier"]),
        "side barrier, rear bay": (L("mh_lo", "mh_mid", "mh_hi", "bb_lo", "bb_hi", "bc_hi"), np.array([0, -1.0, 0]), k * f["side 54 km/h barrier"]),
        "pole at the seat": (L("s2_lo", "s2_mid", "s2_hi"), np.array([0, -1.0, 0]), 1.0 * f["side 32 km/h pole"]),
        "pole at the rear stack": (L("bb_lo", "bb_hi", "mh_mid"), np.array([0, -1.0, 0]), 1.0 * f["side 32 km/h pole"]),
    }


def inertia_loads(xyz, masses, ext):
    """Full rigid-body inertia relief: the lumped masses take -m(a + alpha x r), balancing the external
    loads' resultant force AND moment, so the 3-2-1 support reacts only round-off."""
    ks = list(masses)
    m = np.array([masses[k] for k in ks])
    p = xyz[ks]
    cg = (m[:, None] * p).sum(0) / m.sum()
    F = sum(ext.values())
    Mx = sum(np.cross(xyz[k] - cg, v) for k, v in ext.items())
    rr = p - cg
    inertia = sum(mi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for mi, ri in zip(m, rr))
    a = F / m.sum()
    al = np.linalg.solve(inertia, Mx)
    out = dict(ext)
    for k, mi, ri in zip(ks, m, rr):
        out[k] = out.get(k, 0) - mi * (a + np.cross(al, ri))
    return out


def crash_stress(sizes, m_occ=200.0):
    n, M = rfm.geometry()
    xyz0, idx, members = rfm.expand(n, M)
    xyz, elems = rfm.build_elems(xyz0, members)
    masses = rfm.lumps(xyz, len(xyz0))
    m_tot = sum(masses.values())
    support = {idx["J_L"]: (0, 1, 2), idx["J_R"]: (0, 2), idx["C_L"]: (2,)}
    res = {}
    for cname, (nodes, d, f_tot) in crash_cases(idx, budgets(m_tot + m_occ)).items():
        loads = inertia_loads(xyz, masses, {nd: d * f_tot / len(nodes) for nd in nodes})
        _, st = rf.solve(xyz, elems, sizes, loads, support)
        res[cname] = (f_tot, st)
    return res


def size_for_crash(max_iter=40):
    """Start from the driving-load sizing, then step members up (to heavier tubes) until no crash case yields."""
    out = rfm.size()
    sizes, base_mass = dict(out["sizes"]), out["mass"]
    for it in range(max_iter):
        res = crash_stress(sizes)
        over = {m for _, st in res.values() for a, b, _, _, m in st if max(a, b) > SY_CRASH}
        if not over:
            break
        stuck = 0
        for m in over:
            t = step_up(sizes[m])
            stuck += t == sizes[m]
            sizes[m] = t
        if stuck == len(over):
            break
    return sizes, base_mass, res, it


def main():
    m = 918 + 200  # car + two occupants (est.)
    lf, lr, ls = lengths()
    print(f"mass with two occupants {m} kg (est.); crush lengths front {lf:.0f}, rear {lr:.0f}, side {ls:.0f} mm")
    print(f"{'case':22s} {'energy kJ':>9s} {'length mm':>9s} {'mean kN':>8s} {'mean g':>7s}  crush member per rail")
    for name, e, length, f, g, nr in budgets(m):
        pick = pick_square(f / nr) if nr > 1 else None
        mem = f"{pick[0]}x{pick[0]}x{pick[1]} mm steel ({pick[2] / 1000:.0f} kN)" if pick else "sill / door-beam structure"
        print(f"{name:22s} {e / 1000:9.0f} {length:9.0f} {f / 1000:8.0f} {g:7.1f}  {mem}")
    sizes, base_mass, res, it = size_for_crash()
    print(f"crash sizing: {it} steps; frame behind each crush zone at {K_PEAK}x mean force (pole 1.0x), allowed {SY_CRASH:.0f} MPa:")
    for cname, (f, st) in res.items():
        w = max(max(a, b) for a, b, *_ in st)
        print(f"  {cname:24s} {f / 1000:5.0f} kN  peak {w:5.0f} MPa  {'holds' if w <= SY_CRASH else 'YIELDS'}")
    out = rfm.analyse(sizes)
    print(f"crash structure adds {out['mass'] - base_mass:.1f} kg of tube over the driving-load sizing ({base_mass:.1f} -> {out['mass']:.1f} kg)")
    from collections import Counter

    print("sizes:", dict(Counter(f"{d}x{w}" for d, w in sizes.values())))
    n, M = rfm.geometry()
    xyz0, _, members = rfm.expand(n, M)
    reg = {}
    for m, (a, b) in enumerate(members):
        x = (xyz0[a][0] + xyz0[b][0]) / 2
        tag = "front (ahead of the footwell)" if x < r.X_FW else "cockpit and sills" if x < r.X_MH else "rear (battery bay and back)"
        reg[tag] = reg.get(tag, 0) + rf.section(sizes[m])[0] * np.linalg.norm(xyz0[b] - xyz0[a]) * rf.RHO
    print("tube mass by region:", {k: round(float(v), 1) for k, v in reg.items()})
    return sizes, out


if __name__ == "__main__":
    main()
