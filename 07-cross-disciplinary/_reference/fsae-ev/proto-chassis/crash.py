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

import math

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


def budgets(m_car):
    g = 9.81
    out = []
    # front: rigid barrier, all KE into the car's front structure
    v = 56 / 3.6
    e = 0.5 * m_car * v**2
    length = 800.0  # bumper face to the front subframe's front mounts (crash.py measurement)
    s = length * STROKE_EFF / 1000
    f = e / s
    out.append(("front 56 km/h rigid", e, length, f, f / (m_car * g), 2))
    # rear: 1,368 kg barrier at 80 km/h; energy absorbed = reduced-mass KE (barrier face takes some, ignored)
    mb, v = 1368.0, 80 / 3.6
    e = 0.5 * (mb * m_car / (mb + m_car)) * v**2
    length = 385.0 + 79.0  # bumper to drive unit + drive unit to the rear battery stack
    s = length * STROKE_EFF / 1000
    f = e / s
    out.append(("rear 80 km/h barrier", e, length, f, f / (m_car * g), 2))
    # side: 1,500 kg barrier at 54 km/h, and a 32 km/h pole
    mb, v = 1500.0, 54 / 3.6
    e = 0.5 * (mb * m_car / (mb + m_car)) * v**2
    length = 214.0  # body side to the occupant's hip
    s = length * STROKE_EFF / 1000
    out.append(("side 54 km/h barrier", e, length, e / s, e / s / (m_car * g), 1))
    v = 32 / 3.6
    e = 0.5 * m_car * v**2
    out.append(("side 32 km/h pole", e, length, e / s, e / s / (m_car * g), 1))
    return out


def static_checks(sizes=None, k=1.5):
    """Frame behind the crush zone at k x mean crush force; inertia relief from lumped masses."""
    n, M = rfm.geometry()
    xyz0, idx, members = rfm.expand(n, M)
    xyz, elems = rfm.build_elems(xyz0, members)
    out = rfm.analyse(sizes, verbose=False)
    sizes = out["sizes"]
    masses = rfm.lumps(xyz, len(xyz0))
    m_tot = sum(masses.values())
    res = {}
    cases = {
        "front crush": ([idx["fa_lo_L"], idx["fa_lo_R"], idx["fa_hi_L"], idx["fa_hi_R"]], np.array([1.0, 0, 0])),
        "rear crush": ([idx["rn_lo_L"], idx["rn_lo_R"], idx["rn_hi_L"], idx["rn_hi_R"]], np.array([-1.0, 0, 0])),
        "side (s2 station)": ([idx["s2_mid_L"], idx["s2_hi_L"], idx["s2_lo_L"]], np.array([0, -1.0, 0])),
        "side (rear bay)": ([idx["bb_lo_L"], idx["bb_hi_L"], idx["mh_mid_L"]], np.array([0, -1.0, 0])),
    }
    for (name, e, length, fmean, gmean, nrails), (cname, (nodes, d)) in zip(budgets(m_tot + 200), cases.items()):
        f_tot = k * fmean
        loads = {nd: d * f_tot / len(nodes) for nd in nodes}
        acc = -d * f_tot / m_tot  # inertia relief
        for nd, m in masses.items():
            loads[nd] = loads.get(nd, 0) + m * acc
        support = {idx["J_L"]: (0, 1, 2), idx["J_R"]: (0, 2), idx["C_L"]: (2,)}
        _, st = rf.solve(xyz, elems, sizes, loads, support)
        res[cname] = (f_tot, max(max(a, b) for a, b, *_ in st))
    return res


def main():
    m = 918 + 200  # car + two occupants (est.)
    print(f"mass with two occupants {m} kg (est.)")
    print(f"{'case':22s} {'energy kJ':>9s} {'length mm':>9s} {'mean kN':>8s} {'mean g':>7s}  crush member per rail")
    for name, e, length, f, g, nr in budgets(m):
        pick = pick_square(f / nr) if nr > 1 else None
        mem = f"{pick[0]}x{pick[0]}x{pick[1]} mm steel ({pick[2] / 1000:.0f} kN)" if pick else "sill / door-beam structure"
        print(f"{name:22s} {e / 1000:9.0f} {length:9.0f} {f / 1000:8.0f} {g:7.1f}  {mem}")
    print("static check, frame behind the crush zone at 1.5 x mean force (yield ~305 MPa):")
    for cname, (f, s) in static_checks().items():
        print(f"  {cname:18s} {f / 1000:5.0f} kN  peak {s:5.0f} MPa  {'holds' if s <= 305 else 'YIELDS'}")


if __name__ == "__main__":
    main()
