"""Two-seat roadster: braced frame v2 around the Mazda MX-5 ND subframe mounts and the battery.

Replaces road_layout.py's outline frame for structure. Every load point is a node:
- ND subframe mounts and damper tops, from the ND Bodyshop Manual underbody dimensions (George's
  MGSS pass, saved locally; numbers only here): fore-aft chain, lateral spacing and heights above
  the underbody datum. Front points are placed relative to the front axle, rear points relative to
  the rear axle, so the ND subframes keep their own geometry at this car's longer wheelbase.
- The battery enclosure is structure: the tunnel is a braced box (cross-ties and side diagonals at
  every module end) and the rear bay is a braced cage around the 4-high stack.
- Sills, A-pillar hoop, main hoop and roof rails close the cockpit; every bay is triangulated.

Estimates: the ND datum's height above ground (Z_DATUM) and the front axle's position along the
ND chain (between datum points C and E) are read off the drawings, not given; check on a donor car.

Run: ~/.venvs/cadquery/bin/python road_frame.py   (FEA + sizing + render)
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np

import road_fea as rf
import road_layout as r

c = r.c
Z_DATUM = 110.0  # ND underbody datum line above ground (est.)
WB = r.WHEELBASE

# ND underbody points: (x along the ND chain from point A, half lateral spacing, height above datum)
ND_X = {"A": 0, "B": 210, "C": 358, "E": 481, "F": 788, "G": 953, "H": 1344, "I": 2047, "J": 2374, "K": 2564, "M": 2763, "N": 2868, "O": 3213}
ND_X["D"] = 423  # front damper top: between C and E on the drawing (est.) = front axle station (est.)
ND_X["L"] = 2694  # rear damper top: between K and M (est.)
ND_FRONT_AXLE, ND_WB = ND_X["D"], 2310  # ND wheelbase 2,310 mm
ND_W = {"A": 802, "B": 800, "C": 787, "D": 1052, "E": 787, "F": 699, "G": 812, "H": 860, "I": 1010, "J": 1040, "K": 864, "L": 1000, "M": 782, "N": 780, "O": 782}
ND_Z = {"A": 312, "B": 312, "C": 206, "D": 571, "E": 172, "F": 124, "G": 34, "H": 31, "I": 19, "J": 23, "K": 231, "L": 519, "M": 313, "N": 185, "O": 315}  # E: RH 138 / LH 206, averaged


def nd_point(k: str) -> tuple[float, float, float]:
    """Our coordinates (x from our front axle) for ND point k, left side."""
    if ND_X[k] <= ND_X["G"]:
        x = ND_X[k] - ND_FRONT_AXLE
    else:
        x = WB + (ND_X[k] - (ND_FRONT_AXLE + ND_WB))
    return (x, ND_W[k] / 2, ND_Z[k] + Z_DATUM)


FRONT_MOUNTS = ["C", "E", "F"]  # front crossmember to body (M14)
REAR_MOUNTS = ["J", "K", "N"]  # rear crossmember to body (M12)


def geometry():
    """Nodes (name -> xyz, left side; right side mirrored by name suffix) and members."""
    n: dict[str, tuple[float, float, float]] = {}
    for k in FRONT_MOUNTS + REAR_MOUNTS + ["D", "L"]:
        n[k] = nd_point(k)
    lo, hi, sill = r.FLOOR_Z, 480.0, r.FRAME_HALF
    th, tz = r.TUNNEL_HALF, r.FLOOR_Z + 15 + c.MOD_W + 25  # tunnel top
    x_fw, x_mh = r.X_FW, r.X_MH
    xb0 = r.X_BATT_REAR
    xb1 = xb0 + r.REAR_ROWS * (c.MOD_W + 10) + 15  # rear bay bulkhead behind the last module row (ahead of the ND rear mount J)
    # bay top rail: outboard of the modules' ends, so its height doesn't block lift-out; D21 sets it
    # near the rear box top (rk_hi, z 700) so the rear crush load runs straight rather than kinking
    # down to a 3-layer stack's top (z 424)
    bay_h = float(__import__("os").environ.get("BAY_TOP_Z", 0)) or max(r.FLOOR_Z + 15 + r.REAR_LAYERS * (c.MOD_T + 6) + 25, 650.0)
    # front: crash box ahead of the subframe, a box around the front mounts and damper tops
    n.update({
        "nose_lo": (r.X_NOSE, 300, lo), "nose_hi": (r.X_NOSE, 300, 480),
        "fa_lo": (n["C"][0], 360, lo), "fa_hi": (n["C"][0], 380, 560),
        "fd_hi": (n["D"][0], 380, 620),
        "fb_lo": (n["F"][0], 380, lo), "fb_hi": (n["F"][0], 400, 600),
        "cowl_lo": (x_fw, sill, lo), "cowl_mid": (x_fw, sill, lo + 220), "cowl_hi": (x_fw, sill - 60, hi),
    })
    # cockpit sills: posts at the footwell, mid and seat-back stations
    x_mid = (x_fw + x_mh) / 2
    for tag, x in (("s1", x_fw + (x_mid - x_fw) / 2), ("s2", x_mid), ("s3", x_mid + (x_mh - x_mid) / 2)):
        n[tag + "_lo"], n[tag + "_mid"], n[tag + "_hi"] = (x, sill, lo), (x, sill, lo + 220), (x, sill - 20, hi)
    n.update({"mh_lo": (x_mh, r.MH_HALF, lo), "mh_mid": (x_mh, r.MH_HALF, lo + 220), "mh_hi": (x_mh, r.MH_HALF - 40, hi),
              "mh_top": (x_mh, r.FRAME_HALF - 180, r.MH_TOP_Z), "ap_top": (r.X_FH_TOP, r.FRAME_HALF - 160, r.FH_TOP_Z)})
    # R17: cross-car dash beam under the dash top, behind the windscreen base, tied to the A-pillar
    # brace (s1_hi, ap_top); it carries the ND steering column and passenger air bag, with two struts
    # down to the tunnel's side walls (they stand on the wall line, clear of the module lift-out path)
    dz = r.FLOOR_Z + 570
    n["dash"] = (r.X_FH + 200, r.COCKPIT_HALF + 55, dz)
    n["dash_c"] = (r.X_FH + 200, th, dz)
    # battery tunnel: a box, stations at the footwell, the module joint and the seat back
    # D21: t1 sits 30 mm ahead of the tunnel module row (it was at the old two-row joint, inside module 1-4)
    t_x = [x_fw + 20, x_fw + 20 + c.MOD_L + 10 - 30, x_mh]
    for i, x in enumerate(t_x):
        n[f"t{i}_lo"], n[f"t{i}_hi"] = (x, th, lo), (x, th, tz)
    # rear battery bay cage, then the rear box around the ND rear mounts and damper tops
    # D21: a station between the two module rows (side-wall posts outboard of the module ends, a floor
    # tie under the 10 mm row gap), so the longer bay isn't one long unbraced side panel
    xm = xb0 + c.MOD_W + 10 + 5 if r.REAR_ROWS > 1 else (xb0 + xb1) / 2
    n.update({"bm_lo": (xm, r.MH_HALF, lo), "bm_mid": (xm, r.MH_HALF, lo + 220), "bm_hi": (xm, r.MH_HALF, bay_h)})
    n.update({"bb_lo": (xb1, r.MH_HALF, lo), "bb_hi": (xb1 + 30, r.MH_HALF, bay_h), "bc_hi": (x_mh, r.MH_HALF - 40, bay_h),
              "rk_lo": (n["K"][0], 470, lo), "rk_hi": (n["L"][0], 470, 700),
              "rn_lo": (n["N"][0], 420, lo + 60), "rn_hi": (n["N"][0], 420, 700), "tail_lo": (r.X_RB, 380, lo + 60), "tail_hi": (r.X_RB, 380, 560)})
    # v4 (D20 crash): straight main rails, front (nose to the s1 floor station) and rear (tail to the
    # rear-bay bulkhead), at floor level, so crush loads run along tubes rather than bending them
    yf, yr = 360.0, 440.0
    for tag, x in (("nose", r.X_NOSE), ("fb", n["F"][0]), ("cowl", x_fw), ("s1", n["s1_lo"][0])):
        n[f"fr_{tag}"] = (x, yf, lo)
    for tag, x in (("tail", r.X_RB), ("N", n["N"][0]), ("K", n["K"][0]), ("J", n["J"][0]), ("bb", xb1)):
        n[f"rr_{tag}"] = (x, yr, lo)
    # v4 (D20 crash): box sills, inner face at the cockpit side (SILL deep), lower and mid rails
    for s_ in ("cowl", "s1", "s2", "s3"):
        x = n[s_ + "_lo"][0]
        n[s_ + "_loi"], n[s_ + "_midi"] = (x, r.COCKPIT_HALF + 30, lo), (x, r.COCKPIT_HALF + 30, lo + 220)  # D21: +30 so a ~50 mm tube clears the seat
    M = []  # (a, b, cross) ; cross=True joins left to right (a and b both on centreline pairs)

    def side(*chain):
        for a, b in zip(chain, chain[1:]):
            M.append((a, b, False))

    # front box
    side("nose_lo", "fa_lo", "C", "E", "fb_lo", "cowl_lo")
    side("nose_hi", "fa_hi", "fd_hi", "fb_hi", "cowl_hi")
    side("fa_lo", "fa_hi"), side("fb_lo", "fb_hi"), side("fd_hi", "D"), side("D", "fa_hi"), side("D", "fb_hi"), side("D", "E")
    side("nose_lo", "nose_hi"), side("nose_lo", "fa_hi"), side("fa_lo", "C"), side("C", "fd_hi"), side("F", "fb_lo"), side("F", "E"), side("F", "cowl_lo")
    side("fb_lo", "cowl_mid"), side("fb_hi", "cowl_mid"), side("cowl_lo", "cowl_mid", "cowl_hi"), side("fb_hi", "cowl_hi")
    # sills: lower, mid, upper rails with posts and Warren diagonals per bay
    st = ["cowl", "s1", "s2", "s3", "mh"]
    for lvl in ("lo", "mid", "hi"):
        side(*[f"{s}_{lvl}" for s in st])
    for s in st[1:]:
        side(f"{s}_lo", f"{s}_mid", f"{s}_hi")
    for a, b in zip(st, st[1:]):
        side(f"{a}_lo", f"{b}_mid"), side(f"{a}_mid", f"{b}_hi")
    # A-pillar hoop, roof rail, main hoop
    side("cowl_hi", "ap_top"), side("ap_top", "mh_top"), side("mh_hi", "mh_top"), side("s1_hi", "ap_top"), side("s1_hi", "dash", "ap_top")
    # tunnel box: lower and upper rails, posts, side diagonals; floor ties from tunnel to sills
    side("t0_lo", "t1_lo", "t2_lo"), side("t0_hi", "t1_hi", "t2_hi")
    for i in range(3):
        side(f"t{i}_lo", f"t{i}_hi")
    side("t0_lo", "t1_hi"), side("t1_lo", "t2_hi")
    side("cowl_lo", "t0_lo"), side("s2_lo", "t1_lo"), side("mh_lo", "t2_lo"), side("s1_lo", "t0_lo"), side("s3_lo", "t1_lo")
    side("cowl_mid", "t0_hi"), side("mh_mid", "t2_hi")
    # rear battery bay cage and the rear box
    side("mh_lo", "bm_lo", "bb_lo"), side("mh_hi", "bc_hi", "bm_hi", "bb_hi"), side("bb_lo", "bb_hi"), side("mh_mid", "bc_hi")
    side("bm_lo", "bm_mid", "bm_hi"), side("mh_mid", "bm_mid", "bb_lo"), side("mh_lo", "bm_mid", "bb_hi"), side("bm_mid", "bc_hi")
    side("bb_lo", "J", "rk_lo", "K"), side("J", "K"), side("bb_hi", "rk_hi"), side("rk_lo", "rk_hi"), side("K", "rk_hi"), side("L", "rk_hi"), side("K", "L")
    side("rk_lo", "rn_lo", "N"), side("rk_hi", "rn_hi"), side("rn_lo", "rn_hi"), side("N", "rn_hi"), side("rk_lo", "rn_hi"), side("L", "rn_hi")
    side("rn_lo", "tail_lo"), side("rn_hi", "tail_hi"), side("tail_lo", "tail_hi"), side("rn_lo", "tail_hi")
    side("mh_top", "bc_hi"), side("mh_top", "bb_hi")  # hoop braces back to the bay
    side("rr_bb", "rk_hi")  # D21: from the inboard rail node; bb_lo-rk_hi crossed the rear tyre
    # v3: braced ends and joints (the twist map showed ~31% of the twist in the 0.43 m front box and
    # ~20% between the battery bay and the rear mounts): X's in the front box faces, struts from the
    # damper tops to the cowl hoop, the tunnel tied into the cowl and main hoop, the bay into the rear box
    side("D", "cowl_hi"), side("fd_hi", "cowl_hi"), side("E", "fr_cowl")  # D21: D-cowl_mid and E-cowl_lo crossed the front tyre
    side("t0_hi", "cowl_hi"), side("t0_lo", "cowl_mid"), side("t0_hi", "cowl_mid")
    side("t2_hi", "mh_hi"), side("t2_lo", "mh_mid")
    side("bb_hi", "K"), side("rr_bb", "L"), side("J", "rk_hi")  # D21: rr_bb-L (bb_lo-L crossed the rear tyre)
    # D21: bc_hi-rk_hi is gone (it ran over the rear stack and blocked module lift-out); the bay side
    # walls are triangulated through the mid-bay station instead
    side("bm_hi", "bb_lo")
    # v4 (D20 crash): box sills, sill-to-tunnel ties under the seats, cowl bulkhead, rear bulkhead
    # between the drive unit and the rear battery stack
    bs = ["cowl", "s1", "s2", "s3"]
    side(*[f"{q}_loi" for q in bs], "mh_lo"), side(*[f"{q}_midi" for q in bs], "mh_mid")
    for q in bs:
        side(f"{q}_lo", f"{q}_loi"), side(f"{q}_mid", f"{q}_midi"), side(f"{q}_loi", f"{q}_midi")
    for a_, b_ in zip(bs, bs[1:]):
        side(f"{a_}_lo", f"{b_}_loi"), side(f"{a_}_loi", f"{b_}_midi"), side(f"{a_}_mid", f"{b_}_midi")
    side("s1_loi", "t0_lo"), side("s2_loi", "t1_lo"), side("s3_loi", "t2_lo"), side("s2_midi", "t1_lo")
    side("fr_nose", "fa_lo", "fr_fb", "fr_cowl", "fr_s1")  # fa_lo is on the rail line
    side("fr_nose", "nose_lo"), side("fr_fb", "fb_lo"), side("fr_fb", "F")
    side("fr_cowl", "cowl_loi"), side("fr_cowl", "t0_lo"), side("fr_s1", "s1_loi"), side("fr_s1", "t0_lo"), side("fr_s1", "t1_lo")
    side("fr_fb", "cowl_lo"), side("fr_cowl", "cowl_mid")
    side("rr_tail", "rr_N", "rr_K", "rr_J", "rr_bb")
    side("rr_tail", "tail_lo"), side("rr_N", "N"), side("rr_N", "rn_lo"), side("rr_K", "K"), side("rr_K", "rk_lo"), side("rr_J", "J")
    side("rr_bb", "bb_lo"), side("rr_bb", "mh_lo"), side("rr_bb", "bb_hi"), side("rr_J", "bb_lo"), side("rr_K", "rn_hi")
    for k in ("fr_nose", "fr_cowl", "rr_tail", "rr_bb"):
        M.append((k, k, True))
    M.append(("cowl_mid", "cowl_mid", True))
    side("dash", "dash_c"), side("dash_c", "t1_hi")  # R17 dash beam and its tunnel struts
    M.append(("dash_c", "dash_c", True))
    M += [("cowl_lo", "cowl_hi", "X"), ("bb_lo", "bb_hi", "X")]
    # D21: bb_hi is a cross member behind the rear stack (not over it; bb_hi sits 30 mm aft of bb_lo so a
    # ~64 mm tube clears the stack in plan): it balances the inward jog of the
    # upper rear rail (bay wall at y 746 -> rear box top at y 470) in rear crush
    # cross members (left to right). The battery tunnel and rear bay have NO top cross members, so
    # modules lift out from above under plain (non-structural) lids: George, 2026-12-06, home service
    for k in ("nose_lo", "nose_hi", "fa_lo", "fa_hi", "fd_hi", "fb_lo", "fb_hi", "cowl_lo", "cowl_hi", "s2_lo", "mh_lo", "mh_hi", "mh_top", "ap_top",
              "t0_lo", "t1_lo", "t2_lo", "bm_lo", "bb_lo", "bb_hi", "rk_lo", "rk_hi", "rn_lo", "rn_hi", "tail_lo", "tail_hi"):
        M.append((k, k, True))
    # cross-car X's: tunnel and bay floors, front box faces and top, cockpit floor, main-hoop plane, bay into rear box
    # D21: the rear-box X is in the top plane (rk_hi-rn_hi); the floor X (rk_lo-rn_lo) ran into the drive unit
    for a, b in (("t0_lo", "t1_lo"), ("t1_lo", "t2_lo"), ("mh_lo", "bm_lo"), ("fa_lo", "fb_lo"), ("rk_hi", "rn_hi"), ("cowl_lo", "s2_lo"), ("s2_lo", "mh_lo"),
                 ("fd_hi", "fb_hi"), ("fa_hi", "fd_hi"), ("fb_lo", "fb_hi"), ("fa_lo", "fa_hi"), ("t2_hi", "mh_lo"), ("bb_hi", "rk_hi"), ("bb_lo", "rk_lo"), ("bm_lo", "bb_lo")):
        M.append((a, b, "X"))
    if __import__("os").environ.get("BAY_LID_BRACE"):  # experiment: bolt-in X over the rear bay (removed to lift modules out)
        M += [("bc_hi", "bb_hi", "X"), ("bm_hi", "bm_hi", True)]
    return n, M


def expand(n, M):
    """Mirror to both sides; return node array, name index, member list (i, j)."""
    names, xyz = [], []

    def add(name, p):
        names.append(name)
        xyz.append(np.array(p, float))

    for k, (x, y, z) in n.items():
        add(k + "_L", (x, y, z))
        add(k + "_R", (x, -y, z))
    idx = {k: i for i, k in enumerate(names)}
    mem = []
    for a, b, kind in M:
        if kind is True:
            mem.append((idx[a + "_L"], idx[a + "_R"]))
        elif kind == "X":
            mem.append((idx[a + "_L"], idx[b + "_R"]))
        else:
            mem.append((idx[a + "_L"], idx[b + "_L"]))
            mem.append((idx[a + "_R"], idx[b + "_R"]))
    return np.array(xyz), idx, sorted(set(tuple(sorted(m)) for m in mem))


def build_elems(xyz0, members):
    xyz = list(xyz0)
    elems = []
    for m, (a, b) in enumerate(members):
        chain = [a]
        for s in range(1, rf.SUBDIV):
            xyz.append(xyz0[a] + (xyz0[b] - xyz0[a]) * s / rf.SUBDIV)
            chain.append(len(xyz) - 1)
        chain.append(b)
        for s in range(rf.SUBDIV):
            elems.append((chain[s], chain[s + 1], m, s == 0, s == rf.SUBDIV - 1))
    return np.array(xyz), elems


def lumps(xyz, n_real):
    """Sprung masses spread over the 4 nearest frame nodes (battery modules sit on the enclosure)."""
    parts = r.build()
    sprung = [p for p in parts if not any(w in p.name for w in ("tire", "wheel 17", "upright", "halfshaft", "misc", "frame"))]
    masses: dict[int, float] = {}
    floor = np.where(xyz[:n_real, 2] < r.FLOOR_Z + 50)[0]  # battery modules rest on the floor structure
    for p in sprung:
        q = np.array(p.solid.Center().toTuple())
        d = np.linalg.norm(xyz[:n_real] - q, axis=1)
        if p.name.startswith("module"):
            d = np.where(np.isin(np.arange(n_real), floor), d, 1e9)
        near = np.argsort(d)[:4]
        w = 1 / (d[near] + 50)
        for k, wk in zip(near, w / w.sum()):
            masses[int(k)] = masses.get(int(k), 0) + p.mass * wk
    return masses


def load_cases(xyz, idx, masses):
    G = 9.81
    m_tot = sum(masses.values())
    cx = sum(m * xyz[k][0] for k, m in masses.items()) / m_tot
    cz = sum(m * xyz[k][2] for k, m in masses.items()) / m_tot
    out = {}
    for name, (ax, ay, az) in {"bump_3g": (0, 0, 3.0), "corner_1.2g": (0, 1.2, 1.0), "brake_1.2g": (1.2, 0, 1.0), "brake+corner": (0.9, 0.9, 1.0)}.items():
        W = m_tot * G
        fz = {"front": W * az * (1 - cx / WB) + W * ax * cz / WB, "rear": W * az * cx / WB - W * ax * cz / WB}
        loads = {k: m * G * np.array([ax, -ay, -az]) for k, m in masses.items()}
        for axle, damper, mounts, track in (("front", "D", FRONT_MOUNTS, r.TRACK_F), ("rear", "L", REAR_MOUNTS, r.TRACK_R)):
            transfer = W * ay * cz / track * fz[axle] / (fz["front"] + fz["rear"])
            for s, suf in ((1, "_L"), (-1, "_R")):
                fz_s = fz[axle] / 2 - s * transfer  # +ay (left turn accel to the left) loads the right side
                fy = fz_s / az * ay
                fx = -fz_s / az * ax  # braking: tyre force rearward on the car
                # vertical through the spring/damper top; lateral and longitudinal through the crossmember mounts
                k = idx[damper + suf]
                loads[k] = loads.get(k, 0) + np.array([0, 0, fz_s])
                for mname in mounts:
                    k = idx[mname + suf]
                    loads[k] = loads.get(k, 0) + np.array([fx, fy, 0]) / len(mounts)
        out[name] = loads
    return out, m_tot


def analyse(sizes=None, verbose=True):
    n, M = geometry()
    xyz0, idx, members = expand(n, M)
    xyz, elems = build_elems(xyz0, members)
    sizes = sizes or {m: rf.CATALOGUE[0] for m in range(len(members))}
    masses = lumps(xyz, len(xyz0))
    cases, m_tot = load_cases(xyz, idx, masses)
    support = {idx["J_L"]: (0, 1, 2), idx["J_R"]: (0, 2), idx["C_L"]: (2,)}
    res = {name: rf.solve(xyz, elems, sizes, loads, support)[1] for name, loads in cases.items()}
    # torsion: 1000 N m couple at the front damper tops, rear mounts fixed
    yd = nd_point("D")[1]
    tl = {idx["D_L"]: np.array([0, 0, 1000e3 / (2 * yd)]), idx["D_R"]: np.array([0, 0, -1000e3 / (2 * yd)])}
    fixed = {idx[k + s]: (0, 1, 2) for k in REAR_MOUNTS for s in ("_L", "_R")}
    u, _ = rf.solve(xyz, elems, sizes, tl, fixed)
    dz = u[6 * idx["D_L"] + 2] - u[6 * idx["D_R"] + 2]
    kt = 1000 / math.degrees(math.atan(dz / (2 * yd)))
    mass = rf.mass_of(xyz, elems, sizes)
    worst = {k: max(max(a, b) for a, b, *_ in st) for k, st in res.items()}
    if verbose:
        print(f"{len(members)} members, {len(xyz0)} nodes; sprung mass {m_tot:.0f} kg")
        print(f"tube {mass:.1f} kg (+25% nodes/gussets/brackets = {1.25 * mass:.0f} kg); torsion {kt:.0f} N m/deg")
        for k, w in worst.items():
            print(f"  {k:13s} peak {w:5.0f} MPa {'ok' if w <= rf.SY_WELD else 'OVER'}")
    return dict(sizes=sizes, res=res, mass=mass, kt=kt, members=members, xyz0=xyz0, idx=idx)


def size(max_iter=20):
    _, M = geometry()
    out = analyse(verbose=False)
    sizes = out["sizes"]
    for it in range(max_iter):
        over = {m for st in out["res"].values() for a, b, _, _, m in st if max(a, b) > rf.SY_WELD}
        if not over:
            break
        for m in over:
            k = rf.CATALOGUE.index(sizes[m])
            if k + 1 < len(rf.CATALOGUE):
                sizes[m] = rf.CATALOGUE[k + 1]
        out = analyse(sizes, verbose=False)
    print(f"sized in {it} steps")
    return analyse(sizes)


def render(out, path):
    import cadquery as cq

    xyz0, members, sizes = out["xyz0"], out["members"], out["sizes"]
    tubes = [r.tube(tuple(xyz0[a]), tuple(xyz0[b]), sizes[m][0]) for m, (a, b) in enumerate(members)]
    parts = [p for p in r.build() if not p.name.startswith(("frame", "body outline", "misc"))]
    frame = c.Part(f"frame v4 (crash-sized, {out['mass'] * 1.25:.0f} kg)", cq.Compound.makeCompound(tubes), out["mass"] * 1.25, "#e67e22")
    marks = []
    for k in FRONT_MOUNTS + REAR_MOUNTS + ["D", "L"]:
        for s in (1, -1):
            x, y, z = nd_point(k)
            marks.append(cq.Solid.makeSphere(22, cq.Vector(x, s * y, z)))
    mk = c.Part("ND subframe mounts and damper tops", cq.Compound.makeCompound(marks), 0.0, "#e84393")
    c.render([frame, mk] + parts, path, x_range=(r.X_NOSE - 250, r.X_NOSE - 250 + 4900),
             heading="07-011 roadster frame v4: crash rails, box sills, bulkheads; battery still opens from above")
    return frame, mk


if __name__ == "__main__":
    print("--- all tubes 25.4 x 1.65 ---")
    analyse()
    print("--- sized ---")
    out = size()
    print("sizes:", dict(Counter(f"{d}x{w}" for d, w in out["sizes"].values())))
    render(out, c.OUT / "road-frame-v3.png")
