"""First-pass frame stress analysis for 07-011 (beam elements, linear static).

Uses the frame nodes and members from chassis.py (side-pod layout) and assigns FS 2026
minimum tube sizes (T 3.2, Table 4) by member role. FS 2026 judges a steel tube frame by
those minimum sizes and the required layouts (T 3.8-3.15, documented in the SES), not by
frame load cases, so the cases here are the one rule load plus real-world targets:

  harness    FS T 4.5.3 / T 5.5.2: 13 kN forward at each shoulder-harness mount on the
             shoulder bar, 0-20 deg below horizontal; stress <= 180 MPa (welded yield)
  torsion    1000 Nm about x; rear pickups fixed, couple at the front pickups -> Nm/deg
  suspension suspension.py's five cases (3 g bump, 1.5 g cornering, 1.5 g braking, 1.2 g
             braking + 1.2 g cornering, 0.8 g drive): tire loads resolved through each corner's
             six links into the inboard pickups, balanced by the inertia of the sprung masses
             (inertia relief; a statically determinate 3-2-1 support takes only the residual)

Stress is axial + biaxial bending (torsion ignored), checked against 305 MPa in the tube
and 180 MPa (welded yield, T 3.2.4) at element ends, which are joints. Joints are rigid
(welded) and suspension pickups land on frame nodes. A layout-stage check of placeholder
geometry, not an SES.

Run: ~/.venvs/cadquery/bin/python frame_fea.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import chassis as c  # noqa: E402
import suspension as sus  # noqa: E402

E, G_MOD, RHO = 200e3, 77e3, 7.85e-6  # MPa, MPa, kg/mm^3
SY, SY_WELD = 305.0, 180.0
SUBDIV = 6  # puts nodes ~110 mm either side of the shoulder-bar centre

# Outside diameter, wall (mm). FS 2026 Table 4 minimums met by 1.0" tube:
TUBES = {
    "hoop": (25.4, 2.41),  # 1.0 x 0.095": A 173 mm2, I 11 600 mm4 (min 173 / 11 320)
    "impact": (25.4, 1.65),  # 1.0 x 0.065": A 123 / I 8 720 (min 119 / 8 509)
    "support": (25.4, 1.25),  # 1.0 x 0.049": A 95 / I 6 930 (min 91 / 6 695)
    "rear": (25.4, 1.65),  # upper rear rails carry the motor and diff loads
    "other": (25.4, 1.25),
}
ROLE = {
    ("fh_lo", "fh_mid"): "hoop",
    ("fh_mid", "fh_top"): "hoop",
    ("mh_lo", "mh_mid"): "hoop",
    ("mh_mid", "mh_sh"): "hoop",
    ("mh_sh", "mh_br"): "hoop",
    ("mh_br", "mh_top"): "hoop",
    ("bh_lo", "bh_hi"): "impact",
    ("fh_lo", "sm_lo"): "impact",
    ("sm_lo", "mh_lo"): "impact",
    ("fh_mid", "sm_hi"): "impact",
    ("sm_hi", "mh_mid"): "impact",
    ("sm_lo", "sm_hi"): "impact",
    ("fh_lo", "sm_hi"): "impact",
    ("sm_hi", "mh_lo"): "impact",
    ("mh_br", "rbr"): "impact",  # main hoop brace
    ("bh_hi", "fh_top"): "impact",  # front hoop brace
    ("bh_lo", "ff_lo"): "support",
    ("ff_lo", "fa_lo"): "support",
    ("fa_lo", "fr_lo"): "support",
    ("fr_lo", "fh_lo"): "support",
    ("bh_hi", "ff_hi"): "support",
    ("ff_hi", "fa_hi"): "support",
    ("fa_hi", "fr_hi"): "support",
    ("fr_hi", "fh_mid"): "support",
    ("bh_lo", "ff_hi"): "support",
    ("ff_lo", "fa_hi"): "support",
    ("fa_lo", "fr_hi"): "support",
    ("fr_lo", "fh_mid"): "support",
    ("mh_lo", "rbr"): "support",
    ("mh_sh", "hb"): "hoop",  # shoulder-harness bar is hoop grade (Table 4)
    ("hb", "rc"): "impact",
    ("hb", "mlc"): "impact",
    ("rc", "mlc"): "other",  # truss, not a harness attachment (Table 4)
    ("rc", "mh_mid"): "other",  # truss, not a harness attachment (Table 4)
    ("rc", "ra_hi_X"): "rear",
    ("hb", "mh_lo"): "other",  # truss, not a harness attachment (Table 4)
    ("rc", "ra_lo"): "other",  # truss, not a harness attachment (Table 4)
    ("mh_mid", "rbr"): "rear",
    ("rbr", "ra_hi"): "rear",
}
CROSS_ROLE = {"fh_top": "hoop", "mh_top": "hoop", "hb": "hoop", "bh_lo": "impact", "bh_hi": "impact"}
EXTRA: list[tuple[str, str, str]] = []  # (a, b, role) members added by design iterations
# Catalogue for sizing up (OD, wall mm): common 4130/1020 DOM sizes, smallest first
CATALOGUE = [(25.4, 1.25), (25.4, 1.65), (25.4, 2.11), (25.4, 2.41), (28.6, 2.41), (31.75, 2.41), (31.75, 3.05)]
SIZE: dict[int, tuple[float, float]] = {}  # member index -> (OD, wall) chosen by size_frame()


def section(role, member: int | None = None) -> tuple[float, float, float]:
    d, t = SIZE.get(member, TUBES[role]) if member is not None else TUBES[role]
    di = d - 2 * t
    area = math.pi / 4 * (d**2 - di**2)
    inertia = math.pi / 64 * (d**4 - di**4)
    return area, inertia, inertia / (d / 2)


def build_model():
    c.LAYOUT = "side_pods"
    n = c.nodes()
    pts: dict[str, np.ndarray] = {}
    for k, (x, y, z) in n.items():
        if k.endswith("_X"):
            continue  # cross-over targets alias the opposite side's node
        pts[k + "_L"] = np.array([x, y, z], float)
        pts[k + "_R"] = np.array([x, -y, z], float)
    members = []
    for a, b in c.MEMBERS:
        role = ROLE.get((a, b), "other")
        for s, o in (("_L", "_R"), ("_R", "_L")):
            bb = b[:-2] + o if b.endswith("_X") else b + s
            members.append((a + s, bb, role))
    for k in c.CROSS:
        members.append((k + "_L", k + "_R", CROSS_ROLE.get(k, "other")))
    for a, b in c.DIAG:
        members.append((a, b, "other"))
    for a, b, role in EXTRA:
        members.append((a, b, role))
    # subdivide each member so loads can land mid-member and stresses are sampled
    names = list(pts)
    xyz = [pts[k] for k in names]
    index = {k: i for i, k in enumerate(names)}
    elems = []  # (i, j, role, member_id, is_end_i, is_end_j)
    for m, (a, b, role) in enumerate(members):
        ia, ib = index[a], index[b]
        chain = [ia]
        for s in range(1, SUBDIV):
            p = pts[a] + (pts[b] - pts[a]) * s / SUBDIV
            index[f"{a}-{b}@{s}"] = len(xyz)
            xyz.append(p)
            chain.append(len(xyz) - 1)
        chain.append(ib)
        for s in range(SUBDIV):
            elems.append((chain[s], chain[s + 1], role, m, s == 0, s == SUBDIV - 1))
    return np.array(xyz), index, elems, members


def local_frame(p, q):
    ex = (q - p) / np.linalg.norm(q - p)
    ref = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.95 else np.array([1.0, 0, 0])
    ey = np.cross(ref, ex)
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    return np.vstack([ex, ey, ez]), np.linalg.norm(q - p)


def k_local(area, inertia, length):
    j = 2 * inertia
    L = length
    k = np.zeros((12, 12))
    ea, gj = E * area / L, G_MOD * j / L
    k[0, 0] = k[6, 6] = ea
    k[0, 6] = k[6, 0] = -ea
    k[3, 3] = k[9, 9] = gj
    k[3, 9] = k[9, 3] = -gj
    for (v, th, sgn) in ((1, 5, 1), (2, 4, -1)):
        a1, a2, a3, a4 = 12 * E * inertia / L**3, 6 * E * inertia / L**2, 4 * E * inertia / L, 2 * E * inertia / L
        vi, ti, vj, tj = v, th, v + 6, th + 6
        k[vi, vi] = k[vj, vj] = a1
        k[vi, vj] = k[vj, vi] = -a1
        k[vi, ti] = k[ti, vi] = k[vi, tj] = k[tj, vi] = sgn * a2
        k[vj, ti] = k[ti, vj] = k[vj, tj] = k[tj, vj] = -sgn * a2
        k[ti, ti] = k[tj, tj] = a3
        k[ti, tj] = k[tj, ti] = a4
    return k


def solve(xyz, elems, loads: dict[int, np.ndarray], fixed: dict[int, tuple[int, ...]]):
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve

    ndof = 6 * len(xyz)
    rows, cols, vals = [], [], []
    cache = []
    for i, j, role, m, _, _ in elems:
        area, inertia, _ = section(role, m)
        R, L = local_frame(xyz[i], xyz[j])
        T = np.kron(np.eye(4), R)
        kl = k_local(area, inertia, L)
        kg = T.T @ kl @ T
        dofs = np.r_[6 * i : 6 * i + 6, 6 * j : 6 * j + 6]
        rows.append(np.repeat(dofs, 12))
        cols.append(np.tile(dofs, 12))
        vals.append(kg.ravel())
        cache.append((T, kl, dofs))
    K = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof)).tocsr()
    F = np.zeros(ndof)
    for node, f in loads.items():
        F[6 * node : 6 * node + 3] += f
    fix = sorted({6 * n + d for n, ds in fixed.items() for d in ds})
    free = np.setdiff1d(np.arange(ndof), fix)
    Kff = K[free][:, free]
    Kff = Kff + 1e-9 * coo_matrix((np.ones(len(free)), (np.arange(len(free)), np.arange(len(free))))).tocsr()  # guard free rotations
    u = np.zeros(ndof)
    u[free] = spsolve(Kff.tocsc(), F[free])
    # stresses
    out = []
    for (i, j, role, m, end_i, end_j), (T, kl, dofs) in zip(elems, cache):
        f = kl @ (T @ u[dofs])
        area, _, z = section(role, m)
        s_i = abs(f[0]) / area + math.hypot(f[4], f[5]) / z
        s_j = abs(f[6]) / area + math.hypot(f[10], f[11]) / z
        out.append((s_i, s_j, end_i, end_j, m, role))
    return u, out


def mass(xyz, elems) -> float:
    return sum(section(r, m)[0] * np.linalg.norm(xyz[j] - xyz[i]) * RHO for i, j, r, m, *_ in elems)


def run_cases(verbose: bool = True) -> dict:
    xyz, idx, elems, members = build_model()
    N = lambda k: idx[k]  # noqa: E731
    pick_f = [N(k + s) for k in ("fa_lo", "fa_hi") for s in ("_L", "_R")]  # torsion couple at the front axle station
    pick_r = [N(k + s) for k in ("ra_lo", "ra_hi") for s in ("_L", "_R")]
    cases = {}
    # torsion
    yf = xyz[N("fa_lo_L")][1]
    f = 1000e3 / (2 * yf) / 2  # N per node, two nodes per side
    loads = {N("fa_lo_L"): np.array([0, 0, f]), N("fa_hi_L"): np.array([0, 0, f]),
             N("fa_lo_R"): np.array([0, 0, -f]), N("fa_hi_R"): np.array([0, 0, -f])}
    u, st = solve(xyz, elems, loads, {n: (0, 1, 2) for n in pick_r})
    dz = np.mean([u[6 * N(f"fa_{h}_L") + 2] - u[6 * N(f"fa_{h}_R") + 2] for h in ("lo", "hi")])
    twist = math.degrees(math.atan(dz / (2 * yf)))
    cases["torsion"] = {"stiffness_Nm_deg": 1000 / twist, "u": u, "st": st}

    # harness: 13 kN per shoulder mount, nodes nearest +-102 mm on the shoulder bar
    sh = [N("hb_L"), N("hb_R")]
    hoop_bc = {N(k + s): (0, 1, 2) for k in ("fa_lo", "fa_hi", "ra_lo", "ra_hi") for s in ("_L", "_R")}  # crash load reacted at the wheels
    worst = None
    for ang in (0, 20):
        f = 13e3 * np.array([-math.cos(math.radians(ang)), 0, -math.sin(math.radians(ang))])
        u, st = solve(xyz, elems, {n: f for n in sh}, hoop_bc)
        r = {"defl_mm": max(np.linalg.norm(u[6 * n : 6 * n + 3]) for n in sh), "u": u, "st": st}
        if worst is None or max(max(a, b) for a, b, *_ in st) > max(max(a, b) for a, b, *_ in worst["st"]):
            worst = r
    cases["harness"] = worst

    # sprung masses lumped at frame nodes (kg per side unless noted): pods, driver, rear, nose
    lump = {
        "fh_lo": 6.25, "sm_lo": 12.5, "mh_lo": 6.25, "fh_mid": 6.25, "sm_hi": 12.5, "mh_mid": 6.25,  # 4 modules
        "rbr": 10, "ra_lo": 10, "ra_hi": 5, "rb_lo": 5,  # motor, controller, diff, HV box, cooling, LV
        "fa_lo": 6, "fa_hi": 4, "bh_lo": 5,  # pedals, steering, nose
        "fh_lo ": 0,
    }
    for k, m in {"fa_lo": 5, "fh_lo": 5, "sm_lo": 5, "mh_lo": 5, "rbr": 5}.items():  # frame + body
        lump[k] = lump.get(k, 0) + m
    lump.pop("fh_lo ")
    driver_nodes = {"sm_lo": 25, "mh_lo": 15, "mh_sh": 10}  # 100 kg driver on the seat and harness
    masses = {}
    for k, m in lump.items():
        for s in ("_L", "_R"):
            masses[N(k + s)] = masses.get(N(k + s), 0) + m
    for k, m in driver_nodes.items():
        for s in ("_L", "_R"):
            masses[N(k + s)] = masses.get(N(k + s), 0) + m
    total = sum(masses.values())
    scale = (sus.M_CAR - 4 * sus.M_UNSPRUNG) / total  # lumps -> the model's sprung mass
    masses = {n: m * scale for n, m in masses.items()}
    total = sum(masses.values())
    support = {N("ra_lo_L"): (0, 1, 2), N("ra_lo_R"): (0, 2), N("fa_lo_L"): (2,)}
    cn = sus.corners()
    for case, (gx, gy, gz) in sus.LOAD_CASES.items():
        load = {n: m * 9.81 * np.array([-gx, gy, -gz]) for n, m in masses.items()}
        for p, f, _ in sus.frame_loads(cn, case):
            k = int(np.argmin(np.linalg.norm(xyz - p, axis=1)))  # pickup bracket -> nearest frame node
            load[k] = load.get(k, 0) + f
        u, st = solve(xyz, elems, load, support)
        F = sum(load.values())
        M = sum(np.cross(xyz[k], f) for k, f in load.items())
        cases[case] = {"defl_mm": float(np.max(np.abs(u[2::6]))), "u": u, "st": st,
                       "residual": (float(np.linalg.norm(F)), float(np.linalg.norm(M)) / 1e3)}
    cases["_sprung_kg"] = total

    for v in (v for k, v in cases.items() if not k.startswith("_")):
        tube = max(max(si, sj) for si, sj, *_ in v["st"])
        weld = max(max(si if ei else 0, sj if ej else 0) for si, sj, ei, ej, *_ in v["st"])
        worst = max(v["st"], key=lambda r: max(r[0], r[1]))
        v.update(tube=tube, weld=weld, worst=members[worst[4]])
    cases["_mass"] = mass(xyz, elems)
    if verbose:
        print(f"frame tube mass {cases['_mass']:.1f} kg (+25% nodes/gussets/brackets = {cases['_mass'] * 1.25:.1f} kg)")
        print(f"sprung mass lumped on the frame: {cases['_sprung_kg']:.0f} kg")
        print(f"torsional stiffness {cases['torsion']['stiffness_Nm_deg']:.0f} Nm/deg")
        print(f"{'case':13s} {'defl mm':>8s} {'tube MPa':>9s} {'joint MPa':>9s}  worst member")
        for k, v in cases.items():
            if k.startswith("_"):
                continue
            d = v.get("defl_mm", float("nan"))
            ok = "ok" if (v["tube"] <= SY and v["weld"] <= SY_WELD and (d != d or d <= 25)) else "FAIL"
            res = f"  [unbalanced {v['residual'][0]:.0f} N, {v['residual'][1]:.0f} Nm]" if "residual" in v else ""
            print(f"{k:13s} {d:8.1f} {v['tube']:9.0f} {v['weld']:9.0f}  {v['worst'][0]}-{v['worst'][1]} ({v['worst'][2]}) {ok}{res}")
    return cases


def size_frame(max_iter: int = 15) -> None:
    """Step members up the catalogue until every joint is <= welded yield in every case.
    Never goes below the member's rule-minimum tube. Mirror pairs are sized together."""
    _, _, _, members = build_model()
    for _ in range(max_iter):
        cases = run_cases(verbose=False)
        worst: dict[int, float] = {}
        for k, v in cases.items():
            if k.startswith("_"):
                continue
            for si, sj, ei, ej, m, role in v["st"]:
                s = max(si if ei else 0, sj if ej else 0, (max(si, sj) * SY_WELD / SY))
                worst[m] = max(worst.get(m, 0), s)
        over = [m for m, s in worst.items() if s > SY_WELD]
        if not over:
            return
        for m in over:
            a, b, role = members[m]
            cur = SIZE.get(m, TUBES[role])
            bigger = [c_ for c_ in CATALOGUE if section_of(c_) > section_of(cur)]
            if bigger:
                SIZE[m] = bigger[0]
                twin = mirror_of(members, m)
                if twin is not None:
                    SIZE[twin] = bigger[0]


def section_of(tube) -> float:
    d, t = tube
    di = d - 2 * t
    return math.pi / 64 * (d**4 - di**4) / (d / 2)


def mirror_of(members, m):
    a, b, _ = members[m]
    sw = lambda s: s[:-2] + ("_R" if s.endswith("_L") else "_L")  # noqa: E731
    for k, (a2, b2, _) in enumerate(members):
        if k != m and {a2, b2} == {sw(a), sw(b)}:
            return k
    return None


if __name__ == "__main__":
    print("== rule-minimum tubes ==")
    run_cases()
    size_frame()
    _, _, _, members = build_model()
    print("\n== after sizing (members stepped up) ==")
    for m, tube in sorted(SIZE.items()):
        a, b, role = members[m]
        if a.endswith("_L") or (a.endswith("_R") and mirror_of(members, m) is None):
            print(f"  {a[:-2]}-{b[:-2]:10s} {role:8s} -> {tube[0]:.2f} x {tube[1]:.2f} mm")
    run_cases()
