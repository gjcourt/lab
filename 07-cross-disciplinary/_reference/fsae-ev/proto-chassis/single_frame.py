"""Single-seat racer: frame v5.1 around layout B-V (07-011, design-spec D22).

George, 2026-12-11: single seat, Tesla small drive unit, Chevrolet Volt gen 2 pack behind the driver,
HV box over the drive unit (B-V; George moved it out of the nose 2026-12-11), MX-5 ND subframes bolted in whole, driver's legs over the ND
front crossmember. "We have to redesign the frame now."

What this does:
- builds a node/tube mild-steel space frame around the B-V packaging (out/single-layouts.json);
- FSAE rules as the reference: main hoop, front hoop, main hoop braces, front bulkhead, side impact
  structure, shoulder harness bar, firewall; rule minimum tube sizes as the floor (sizes as recalled
  from the FSAE rules; check them against the current rulebook before buying tube);
- puts the ND front (C, E, F, damper top D) and rear (J, K, N, damper top L) mount points on nodes,
  using road_frame.py's ND underbody data, front points from the front axle, rear from the rear axle;
- sizes tubes with road_fea's beam element and road_frame's load cases (3 g bump, 1.2 g cornering,
  1.2 g braking, 0.9 g + 0.9 g) at the B-V masses, plus a frontal crash case;
- checks torsional stiffness, the helmet's 50 mm under the hoop line, tube clashes with the packaged
  parts and the ND front crossmember envelope, and that the Volt block lifts straight out;
- writes out/single-frame.json for a three.js viewer.

Limits: linear, rigid joints, no buckling, mounts as single nodes, masses lumped at nearby nodes,
estimated ND crossmember envelope and drive unit size. A sizing pass, not a validation.

Run: ~/.venvs/cadquery/bin/python single_frame.py
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

import road_fea as rf

HERE = Path(__file__).parent
LAYOUT = {r["key"]: r for r in json.loads((HERE / "out" / "single-layouts.json").read_text())}["B-V"]
PARTS = LAYOUT["parts"]
WB = float(LAYOUT["wheelbase"])
G = 9.81


def part(prefix):
    return next(p for p in PARTS if p["name"].startswith(prefix))


VOLT = part("Chevy Volt")
SDU = part("Tesla small drive unit")
HELMET = part("driver head")
SEAT = part("seat")

# --- ND mount points (road_frame.py: ND Bodyshop Manual underbody dimensions; datum height est.) ----
Z_DATUM = 110.0  # ND underbody datum above ground (est., as road_frame.py)
ND_X = {"C": 358, "D": 423, "E": 481, "F": 788, "J": 2374, "K": 2564, "L": 2694, "N": 2868}
ND_W = {"C": 787, "D": 1052, "E": 787, "F": 699, "J": 1040, "K": 864, "L": 1000, "N": 780}
ND_Z = {"C": 206, "D": 571, "E": 172, "F": 124, "J": 23, "K": 231, "L": 519, "N": 185}
ND_FRONT_AXLE, ND_WB = 423, 2310


def nd_point(k):
    x = ND_X[k] - ND_FRONT_AXLE if ND_X[k] <= 953 else WB + (ND_X[k] - (ND_FRONT_AXLE + ND_WB))
    return (float(x), ND_W[k] / 2, ND_Z[k] + Z_DATUM)


# --- Stations (mm; x rearward from the front axle, y left, z up) ----------------------------------
LO = 69.0  # floor tube centreline: under the 70 mm tray line (est. track ride height)
X_BH = -440.0  # front bulkhead; moved 140 mm forward 2026-12-13 so forward-mounted master cylinders clear it at every pedal plate position (cockpit.py, George). Keep equal to crash_box.py X_BH.
BH_Y, BH_LO, BH_HI = 300.0, 360.0, 700.0  # bulkhead opening; bottom edge clears the crossmember front
PC_Y = 110.0  # hanging-pedal carrier rails, y each side, level with the upper rails at BH_HI (cockpit.py; George 2026-12-14)
PC_XM, PC_XP = -220.0, 40.0  # pedal box front (MC) and rear (pivot) bolts at its rearmost slide setting (cockpit.py)
X_FH, FH_TOP = 600.0, 775.0  # front hoop: behind the knees, over the thighs, above the steering wheel (+75 with the seat, 2026-12-14)
X_MH = float(LAYOUT["hoop_x"])  # main hoop, 465 mm behind the hip (draft 3)
MH_Y = 540.0  # main hoop legs as wide as the battery bay, up to the shoulder harness bar
MH_TOP_Y = 150.0  # tapered over the head, 300 mm across the top as in the earlier design (George, 2026-12-06 and 12-11)
BRACE_DROP = 40.0  # brace attachment below the hoop top (FSAE: within 160 mm)
X_BB = VOLT["x"][1] + 26  # rear bay bulkhead, centred in the 52 mm gap between the Volt block and the drive unit
X_BM = (VOLT["x"][0] + VOLT["x"][1]) / 2  # mid bay station
Z_SIS = 360.0  # upper side impact member (FSAE: ~265-320 mm above the lowest frame point; here ~290)
Z_SH = 725.0  # shoulder harness bar and battery bay top rail (above the block top 542); +75 with the seat, 2026-12-14

# --- battery bay tray (George, 2026-12-11: 5052 sheet, 2 mm then 4 mm on 12-12 for ground strikes; bonded and riveted under the floor tubes) -----
# Modelled as two shear panels (main hoop to mid bay, mid bay to bay bulkhead), each stood in for by an
# equivalent pin-ended X of the same shear stiffness: A = G t L^3 / (2 E a b). Panel shear stress comes
# from the corner displacements. The pack still lifts out the top; the tray is fixed.
TRAY = dict(t=4.0, E=70.0e3, G=26.0e3, nu=0.33, rho=2.68e-6, tau_y=110.0, edge_k=5.35,  # 5052-H32 (shear yield est.)
            build="4 mm 5052-H32 sheet, bonded and riveted under the bay floor tubes")
_TRAY_Z1 = LO - 25.4 / 2  # against the underside of the floor tubes
PARTS.append(dict(name=f"battery bay tray: {TRAY['build']}", group="tray", x=[X_MH, X_BB], y=[-MH_Y, MH_Y],
                  z=[_TRAY_Z1 - TRAY["t"], _TRAY_Z1], kg=round((X_BB - X_MH) * 2 * MH_Y * TRAY["t"] * TRAY["rho"], 2),
                  color="#95a5a6"))
Z_FW = {-65.0: 360.0, 250.0: 360.0}  # straight lower crash rail at y 300, outboard of the legs  # footwell floor ties: over the crossmember top, under the legs


def mh_top_z():
    """Main hoop top: the helmet top must be >= 50 mm under the line from the front hoop top."""
    hx = (HELMET["x"][0] + HELMET["x"][1]) / 2
    need = HELMET["z"][1] + 50
    frac = (hx - X_FH) / (X_MH - X_FH)
    return math.ceil((FH_TOP + (need - FH_TOP) / frac) / 10) * 10


Z_MH_TOP = mh_top_z()


# tubes the weight pass removed that George put back: the mid-bay floor crossmember under the pack
# (2026-12-11; best tray coverage, 160 mm max unsupported, for ~1 kg; replaces the floor diagonal)
KEEP = {"bm_lo|bm_lo|cross"}

# tubes removed by the weight-saving pass (single_lighten.py, out/single-lighten.json); FRAME_VARIANT overrides
_LIGHT = HERE / "out" / "single-lighten.json"
VARIANT = json.loads(__import__("os").environ.get("FRAME_VARIANT", "null")) or (
    {"remove": json.loads(_LIGHT.read_text())["removed"]} if _LIGHT.exists() else {})


def geometry():
    n = {k: nd_point(k) for k in ("C", "D", "E", "F", "J", "K", "L", "N")}
    t = WB + 400.0  # tail
    n.update({
        # front bulkhead and attenuator mount face
        "bh_lo": (X_BH, BH_Y, BH_LO), "bh_mid": (X_BH, BH_Y, 500.0), "bh_hi": (X_BH, BH_Y, BH_HI),
        # front box: upper rail over the damper tops, footwell floor ties over the crossmember
        "fu_D": (n["D"][0], 300.0, BH_HI), "fu_F": (n["F"][0], 290.0, BH_HI),  # straight upper crash rail
        "fw1": (-65.0, 300.0, Z_FW[-65.0]), "fw2": (250.0, 300.0, Z_FW[250.0]),
        "fw2x": (250.0, 300.0, 318.0),  # footwell cross tie under the legs, over the crossmember
        # hanging-pedal carrier rails (cockpit.py): bulkhead top cross to the upper cross at fu_F; the pedal box
        # bolts on top and slides along them, pedals hang between them
        "pc_f": (X_BH, PC_Y, BH_HI), "pc_m": (PC_XM, PC_Y, BH_HI), "pc_p": (PC_XP, PC_Y, BH_HI), "pc_r": (n["F"][0], PC_Y, BH_HI),
        # front hoop and side impact structure
        "fl": (470.0, 340.0, LO), "fh_lo": (X_FH, 320.0, LO), "fh_sis": (X_FH, 320.0, Z_SIS), "fh_top": (X_FH, 250.0, FH_TOP),
        "s_lo": ((X_FH + X_MH) / 2, 420.0, LO), "s_sis": ((X_FH + X_MH) / 2, 420.0, Z_SIS), "s_hi": ((X_FH + X_MH) / 2, 400.0, Z_SH),
        # main hoop (straight sides at MH_Y), shoulder harness bar at Z_SH
        "mh_lo": (X_MH, MH_Y, LO), "mh_sis": (X_MH, MH_Y, Z_SIS), "mh_sh": (X_MH, MH_Y, Z_SH), "mh_br": (X_MH, MH_TOP_Y + (MH_Y - MH_TOP_Y) * BRACE_DROP / (Z_MH_TOP - Z_SH), Z_MH_TOP - BRACE_DROP),
        "mh_top": (X_MH, MH_TOP_Y, Z_MH_TOP),
        # battery bay: side walls at MH_Y, open top over the block
        "bm_lo": (X_BM, MH_Y, LO), "bm_sis": (X_BM, MH_Y, Z_SIS), "bm_hi": (X_BM, MH_Y, Z_SH),
        "bb_lo": (X_BB, MH_Y, LO), "bb_sis": (X_BB, MH_Y, Z_SIS), "bb_hi": (X_BB, MH_Y, Z_SH),
        "bb_c": (X_BB, 250.0, LO),  # rear bay floor, toward J
        "du_f": (X_BB, 250.0, 334.0),  # drive-unit front mounts on the rear bay bulkhead (crash: its inertia goes straight into the bay walls)
        # rear box around the ND rear mounts and damper tops, behind the drive unit
        "rk_lo": (n["K"][0], 440.0, 150.0), "rk_hi": (n["L"][0], 440.0, n["L"][2]),
        "rn_lo": (n["N"][0], 420.0, 200.0), "rn_hi": (n["N"][0], 420.0, 600.0),
        "tail_lo": (t, 380.0, 200.0), "tail_hi": (t, 380.0, 560.0),
    })
    M = []  # (a, b, kind, role); kind: "side" (each side), "cross" (a_L to a_R), "x" (a_L to b_R and a_R to b_L), "diag" (a_L to b_R only)

    def side(role, *chain):
        for a, b in zip(chain, chain[1:]):
            M.append((a, b, "side", role))

    def cross(role, *names):
        for a in names:
            M.append((a, a, "cross", role))

    # front bulkhead (rule: bulkhead; X-braced plane), and its support back to the front hoop
    side("bulkhead", "bh_lo", "bh_mid", "bh_hi")
    cross("bulkhead", "bh_lo")
    side("bulkhead", "bh_hi", "pc_f")  # bulkhead top cross, split where the pedal carrier rails land
    cross("bulkhead", "pc_f")
    M.append(("bh_lo", "bh_hi", "x", "bulkhead"))
    side("bh_support", "bh_hi", "fu_D", "fu_F", "fh_top")
    side("bh_support", "bh_lo", "C", "E", "F", "fl", "fh_lo")
    side("bh_support", "bh_lo", "fw1", "fw2", "fh_sis")
    side("other", "bh_mid", "fw1")
    side("other", "fw2", "fw2x")
    side("other", "E", "fw2x")
    side("other", "C", "fw1")
    side("other", "E", "fw2")
    side("other", "F", "fw2")
    side("other", "bh_mid", "fu_D")
    # damper towers: D tied to the upper rail and the crossmember mounts
    side("other", "D", "fu_D")
    side("other", "D", "C")
    side("other", "D", "E")
    side("other", "D", "fu_F")
    side("other", "fu_F", "F")
    side("other", "fu_F", "fw2")
    side("other", "fu_D", "fw1")
    side("other", "fh_sis", "fl")
    cross("other", "fw2x")
    # hanging-pedal carrier rails (2026-12-14; replaced the 12-13 floor plate rails when the legs went to 12 deg)
    side("other", "fu_F", "pc_r")  # upper cross at fu_F, split where the rails land
    cross("other", "pc_r")
    side("other", "pc_f", "pc_m", "pc_p", "pc_r")
    if VARIANT.get("front_top_cross", False):
        cross("other", "fu_D")  # ties the front damper tops across, over the driver's feet
    # front hoop (rule: hoop) and its bracing forward to the bulkhead structure
    side("hoop", "fh_lo", "fh_sis", "fh_top")
    cross("hoop", "fh_top")
    cross("other", "fh_lo")
    # (no X in the front hoop plane: the legs pass through it)
    # side impact structure: upper member, lower member, diagonal (rule: SIS)
    side("sis", "fh_sis", "s_sis", "mh_sis")
    side("sis", "fh_lo", "s_lo", "mh_lo")
    side("sis", "fh_lo", "s_sis")
    side("sis", "s_sis", "mh_lo")
    # cockpit edge rail (front hoop top to the shoulder bar) and its posts
    side("other", "fh_top", "s_hi", "mh_sh")
    side("other", "s_sis", "s_hi")
    side("other", "fh_sis", "s_hi")
    # cockpit floor: cross ties and an X under the seat
    cross("other", "s_lo", "mh_lo")
    if VARIANT.get("cockpit_floor_x", True):
        M.append(("s_lo", "mh_lo", "x", "other"))
        M.append(("fh_lo", "s_lo", "x", "other"))
    # main hoop (rule: hoop), shoulder harness bar, main hoop braces rearward in the y = MH_Y plane
    side("hoop", "mh_lo", "mh_sis", "mh_sh", "mh_br", "mh_top")  # tapers in above the shoulder bar
    cross("hoop", "mh_top")
    cross("shoulder", "mh_sh")
    cross("other", "mh_sis")
    M.append(("mh_lo", "mh_sis", "x", "other"))  # firewall plane X behind the seat, ahead of the block
    side("brace", "mh_br", "bb_hi")  # removable (pinned, double shear) so the pack still lifts out
    # battery bay: side walls (triangulated), floor ties and X under the block, rear bulkhead
    side("other", "mh_sh", "bm_hi", "bb_hi")
    side("sis", "mh_sis", "bm_sis", "bb_sis")
    side("other", "mh_lo", "bm_lo", "bb_lo")
    side("other", "bm_lo", "bm_sis", "bm_hi")
    side("other", "bb_lo", "bb_sis", "bb_hi")
    side("other", "mh_lo", "bm_sis")
    side("other", "bm_sis", "bb_lo")
    side("other", "mh_sis", "bm_hi")
    side("other", "bm_hi", "bb_sis")
    cross("other", "bm_lo", "bb_lo", "bb_hi", "bb_sis")
    if VARIANT.get("bay_floor_x", False):  # dropped 2026-12-11 (George): ~3 kg, no loss; the pack tray closes the bay
        M.append(("mh_lo", "bm_lo", "x", "other"))
        M.append(("bm_lo", "bb_lo", "x", "other"))
    if VARIANT.get("bay_floor_diag", False):  # George 2026-12-11: put back, then replaced the same day by the mid-bay crossmember (KEEP)
        M.append(("mh_lo", "bb_lo", "diag", "other"))
    if VARIANT.get("bay_floor_bigx", False):  # option studied 2026-12-11: one X corner to corner (no centre joint in the model)
        M.append(("mh_lo", "bb_lo", "x", "other"))
    M.append(("bb_lo", "bb_hi", "x", "other"))  # rear bay bulkhead X (behind the block)
    side("other", "bb_c", "du_f", "bb_hi")
    side("other", "bb_sis", "du_f", "bb_lo")
    cross("other", "du_f")
    # rear box: ND rear mounts, damper tops, drive unit cradle, tail
    side("other", "bb_lo", "bb_c", "J")
    side("other", "J", "rk_lo", "rn_lo", "tail_lo")
    side("other", "bb_hi", "rk_hi", "rn_hi", "tail_hi")
    side("other", "K", "rk_lo")
    side("other", "K", "rk_hi")
    side("other", "L", "rk_hi")
    side("other", "L", "rk_lo")
    side("other", "N", "rn_lo")
    side("other", "N", "rn_hi")
    side("other", "bb_sis", "rk_lo")
    side("other", "bb_sis", "rk_hi")
    side("other", "rk_lo", "rn_hi")
    side("other", "rn_lo", "tail_hi")
    side("other", "tail_lo", "tail_hi")
    side("other", "bb_lo", "J")
    cross("other", "J", "L", "tail_lo", "tail_hi", "bb_c")
    M.append(("tail_lo", "tail_hi", "x", "other"))
    gone = set(VARIANT.get("remove", [])) - KEEP
    M = [t for t in M if f"{t[0]}|{t[1]}|{t[2]}" not in gone]
    return n, M


# FSAE minimum sizes as the floor (as recalled from the FSAE rules; check the current rulebook)
RULE_MIN = {"hoop": (25.4, 2.41), "shoulder": (25.4, 2.41), "brace": (25.4, 1.65), "sis": (25.4, 1.65),
            "bulkhead": (25.4, 1.65), "bh_support": (25.4, 1.65), "other": (25.4, 1.65)}
CATALOGUE = sorted(set(rf.CATALOGUE + [(25.4, 2.41), (50.8, 3.05)]), key=lambda t: (rf.section(t)[0], t[0]))


def expand(n, M):
    names, xyz = [], []
    for k, (x, y, z) in n.items():
        for suf, s in (("_L", 1), ("_R", -1)):
            names.append(k + suf)
            xyz.append(np.array((x, s * y, z), float))
    idx = {k: i for i, k in enumerate(names)}
    mem, role = [], []
    for a, b, kind, r_ in M:
        pairs = ([(a + "_L", a + "_R")] if kind == "cross" else [(a + "_L", b + "_R"), (a + "_R", b + "_L")] if kind == "x"
                 else [(a + "_L", b + "_R")] if kind == "diag" else [(a + "_L", b + "_L"), (a + "_R", b + "_R")])
        for p, q in pairs:
            key = tuple(sorted((idx[p], idx[q])))
            if key not in mem:
                mem.append(key)
                role.append(r_)
    return np.array(xyz), idx, mem, role


def build_elems(xyz0, members):
    xyz, elems = list(xyz0), []
    for m, (a, b) in enumerate(members):
        chain = [a]
        for s in range(1, rf.SUBDIV):
            xyz.append(xyz0[a] + (xyz0[b] - xyz0[a]) * s / rf.SUBDIV)
            chain.append(len(xyz) - 1)
        chain.append(b)
        for s in range(rf.SUBDIV):
            elems.append((chain[s], chain[s + 1], m, s == 0, s == rf.SUBDIV - 1))
    return np.array(xyz), elems


def lumps(xyz0, idx):
    """Sprung masses from the layout: the Volt pack on its retention points on both bay walls, the drive
    unit and the HV box on their mounts, everything else spread over its 4 nearest frame nodes."""
    m = {}
    for p in PARTS:
        if p["group"] in ("wheel", "frame", "body") or p["kg"] <= 0:
            continue
        kg = p["kg"]
        q = np.array([(p[a][0] + p[a][1]) / 2 for a in ("x", "y", "z")])
        if p["group"] == "battery":  # crash-rated retention: bolted to both bay walls at the floor and side-impact rails
            mounts = [idx[k + s] for k in ("mh_lo", "bm_lo", "bb_lo", "mh_sis", "bm_sis", "bb_sis") for s in ("_L", "_R")]
            for k in mounts:
                m[k] = m.get(k, 0) + kg / len(mounts)
            continue
        if p["name"].startswith("HV box"):  # on a tray between the rear upper rails, over the drive unit
            mounts = [idx[k + s] for k in ("rk_hi", "rn_hi") for s in ("_L", "_R")]
            for k in mounts:
                m[k] = m.get(k, 0) + kg / len(mounts)
            continue
        if p["name"].startswith("Tesla small drive unit"):  # front mounts on the bay bulkhead, rear on the rear box
            mounts = [idx[k + s] for k in ("du_f", "rk_lo") for s in ("_L", "_R")]
            for k in mounts:
                m[k] = m.get(k, 0) + kg / len(mounts)
            continue
        cand = np.array(list(range(len(xyz0))))
        d = np.linalg.norm(xyz0[cand] - q, axis=1)
        near = cand[np.argsort(d)[:4]]
        w = 1 / (np.sort(d)[:4] + 50)
        for k, wk in zip(near, w / w.sum()):
            m[int(k)] = m.get(int(k), 0) + kg * wk
    return m


def load_cases(xyz, idx, masses):
    m_tot = sum(masses.values())
    cx = sum(mm * xyz[k][0] for k, mm in masses.items()) / m_tot
    cz = sum(mm * xyz[k][2] for k, mm in masses.items()) / m_tot
    out = {}
    tf, tr = 1495.0, 1505.0
    for name, (ax, ay, az) in {"bump_3g": (0, 0, 3.0), "corner_1.2g": (0, 1.2, 1.0), "brake_1.2g": (1.2, 0, 1.0), "brake+corner": (0.9, 0.9, 1.0)}.items():
        W = m_tot * G
        fz = {"front": W * az * (1 - cx / WB) + W * ax * cz / WB, "rear": W * az * cx / WB - W * ax * cz / WB}
        loads = {k: mm * G * np.array([ax, -ay, -az]) for k, mm in masses.items()}
        for axle, damper, mounts, track in (("front", "D", ["C", "E", "F"], tf), ("rear", "L", ["J", "K", "N"], tr)):
            transfer = W * ay * cz / track * fz[axle] / (fz["front"] + fz["rear"])
            for s, suf in ((1, "_L"), (-1, "_R")):
                fz_s = fz[axle] / 2 - s * transfer
                fy, fx = fz_s / az * ay, -fz_s / az * ax
                k = idx[damper + suf]
                loads[k] = loads.get(k, 0) + np.array([0, 0, fz_s])
                for mn in mounts:
                    k = idx[mn + suf]
                    loads[k] = loads.get(k, 0) + np.array([fx, fy, 0]) / len(mounts)
        out[name] = loads
    # frontal crash: attenuator mean force on the bulkhead, reacted by the car's inertia (~20 g)
    F_ATT = CRASH["force_N"]
    a = F_ATT / m_tot
    loads = {k: -mm * a * np.array([1.0, 0, 0]) for k, mm in masses.items()}  # inertia pushes forward (-x)
    # the sandwich anti-intrusion plate spans across the car onto the two bulkhead side posts (crash_box.py)
    for k, share in BOX["share"].items():
        for suf in ("_L", "_R"):
            i = idx[k + suf]
            loads[i] = loads.get(i, 0) + np.array([F_ATT / 2 * share, 0, 0])  # wall pushes the bulkhead rearward (+x)
    out["crash_front"] = loads
    # FSAE brake pedal load (2000 N, recalled): along the driver's leg at the pad, carried by the hanging pedal box
    # into the carrier rails at its front bolts (pc_m) and rear bolts (pc_p), box at its rearmost setting (the
    # bolts furthest into the rail span); the MC reaction stays inside the box
    F = PEDAL_N * np.array([-math.cos(math.radians(PEDAL_LEG_DEG)), 0.0, math.sin(math.radians(PEDAL_LEG_DEG))])
    xf, xr, h = PC_XM, PC_XP, PEDAL_PAD_Z - BH_HI  # h < 0: the pad hangs below the rails
    front = (xr - PEDAL_PAD_X) / (xr - xf)
    fz_f = F[2] * front + F[0] * h / (xr - xf)
    fz_r = F[2] * (1 - front) - F[0] * h / (xr - xf)
    loads = {}
    for k, fz in (("pc_m", fz_f), ("pc_p", fz_r)):
        for suf in ("_L", "_R"):
            loads[idx[k + suf]] = np.array([F[0] / 4, 0.0, fz / 2])
    out["pedal_2kN"] = loads
    return out, m_tot


# FSAE-style attenuator energy at this car's mass (open item: the attenuator itself)
# crash box (crash_box.py): the frame is designed for its worst-case force, not its mean
BOX = json.loads((HERE / "out" / "crash-box.json").read_text())
G_MEAN = BOX["box"]["g_mean"]
CRASH = dict(energy_J=BOX["energy_J"], energy_300kg_J=0.5 * 300 * BOX["v_ms"] ** 2, crush_mm=BOX["box"]["stroke_mm"],
             force_N=BOX["force_design_N"], force_mean_N=BOX["force_mean_N"], box=BOX["box"]["core"],
             box_size=[BOX["box"]["w"], BOX["box"]["h"], BOX["box"]["length_mm"]], aip=BOX["aip"]["build"])
POST = tuple(BOX["post"]["tube"])  # bulkhead side posts carry the plate in bending (sized in crash_box.py)
CRASH_ROLES = () if __import__("os").environ.get("NO_CRASH_SIZING") else ("bulkhead", "bh_support", "hoop", "shoulder", "brace", "sis", "other")  # every member sized for the attenuator load
PEDAL_N, PEDAL_LEG_DEG = 2000.0, 12.0  # FSAE pedal load (recalled); legs rise 12 deg to the pad (cockpit.py)
PEDAL_PAD_X, PEDAL_PAD_Z = -50.0, 498.0  # brake pad contact at the box's rearmost setting (cockpit.py checks these)
ALLOW = {"pedal_2kN": rf.SY_WELD, "bump_3g": rf.SY_WELD, "corner_1.2g": rf.SY_WELD, "brake_1.2g": rf.SY_WELD, "brake+corner": rf.SY_WELD,
         "crash_front": 305.0}  # running cases at welded yield (180 MPa: 1.7x to the tube's 305 MPa); crash at tube yield


def tray_panels(idx):
    """Bay floor panels as corner node lists (p0 left front, p1 left rear, p2 right rear, p3 right front)."""
    if not VARIANT.get("bay_tray", True):
        return []
    st = ("mh_lo", "bm_lo", "bb_lo")
    return [[idx[a + "_L"], idx[b + "_L"], idx[b + "_R"], idx[a + "_R"]] for a, b in zip(st, st[1:])]


def tray_truss(xyz0, panels):
    """Equivalent X diagonals (i, j, EA) for each shear panel."""
    out = []
    for p0, p1, p2, p3 in panels:
        a = abs(xyz0[p1][0] - xyz0[p0][0])
        b = abs(xyz0[p0][1] - xyz0[p3][1])
        L = math.hypot(a, b)
        ea = TRAY["G"] * TRAY["t"] * L**3 / (2 * a * b)  # E x A_eq
        out += [(p0, p2, ea), (p1, p3, ea)]
    return out


def tray_tau(xyz0, panels, u):
    """Mean in-plane shear stress (MPa) in each panel from its corner displacements."""
    out = []
    for p0, p1, p2, p3 in panels:
        ux = lambda k: u[6 * k]
        uy = lambda k: u[6 * k + 1]
        a = xyz0[p1][0] - xyz0[p0][0]
        b = xyz0[p0][1] - xyz0[p3][1]
        dudy = ((ux(p0) - ux(p3)) + (ux(p1) - ux(p2))) / (2 * b)
        dvdx = ((uy(p1) - uy(p0)) + (uy(p2) - uy(p3))) / (2 * a)
        out.append(TRAY["G"] * (dudy + dvdx))
    return out


def tray_tau_cr(xyz0, panel):
    """Elastic shear buckling stress of a panel, edges simply supported (conservative for riveted edges)."""
    p0, p1, _, p3 = panel
    a = abs(xyz0[p1][0] - xyz0[p0][0])
    b = abs(xyz0[p0][1] - xyz0[p3][1])
    s, l = min(a, b), max(a, b)
    ks = TRAY["edge_k"] + 4 * (s / l) ** 2
    return ks * math.pi**2 * TRAY["E"] / (12 * (1 - TRAY["nu"] ** 2)) * (TRAY["t"] / s) ** 2


def tray_area(xyz0, panels):
    return sum(abs(xyz0[p1][0] - xyz0[p0][0]) * abs(xyz0[p0][1] - xyz0[p3][1]) for p0, p1, _, p3 in panels)


def solve(xyz, elems, sizes, loads, fixed, truss=()):
    """road_fea.solve plus pin-ended truss members (the tray's equivalent diagonals)."""
    if not truss:
        return rf.solve(xyz, elems, sizes, loads, fixed)
    import scipy.sparse as sp
    extra = []
    for i, j, ea in truss:
        d = xyz[j] - xyz[i]
        L = np.linalg.norm(d)
        extra.append((i, j, ea / L * np.outer(d / L, d / L)))
    ndof = 6 * len(xyz)
    rows, cols, vals = [], [], []
    for i, j, k3 in extra:
        for (r0, c0, sg) in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
            for r_ in range(3):
                for c_ in range(3):
                    rows.append(6 * r0 + r_)
                    cols.append(6 * c0 + c_)
                    vals.append(sg * k3[r_, c_])
    Kt = sp.coo_matrix((vals, (rows, cols)), shape=(ndof, ndof)).tocsr()
    return _solve_with(xyz, elems, sizes, loads, fixed, Kt)


def _solve_with(xyz, elems, sizes, loads, fixed, Kextra):
    from scipy.sparse import coo_matrix, identity
    from scipy.sparse.linalg import spsolve
    from frame_fea import k_local, local_frame
    ndof = 6 * len(xyz)
    rows, cols, vals, cache = [], [], [], []
    for i, j, m, _, _ in elems:
        a, inertia, _ = rf.section(sizes[m])
        R, L = local_frame(xyz[i], xyz[j])
        T = np.kron(np.eye(4), R)
        kl = k_local(a, inertia, L)
        dofs = np.r_[6 * i : 6 * i + 6, 6 * j : 6 * j + 6]
        rows.append(np.repeat(dofs, 12))
        cols.append(np.tile(dofs, 12))
        vals.append((T.T @ kl @ T).ravel())
        cache.append((T, kl, dofs))
    K = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof)).tocsr() + Kextra
    F = np.zeros(ndof)
    for n_, v in loads.items():
        F[6 * n_ : 6 * n_ + 3] += v
    fix = sorted({6 * n_ + d for n_, ds in fixed.items() for d in ds})
    free = np.setdiff1d(np.arange(ndof), fix)
    Kff = K[free][:, free] + 1e-6 * identity(len(free), format="csr")
    u = np.zeros(ndof)
    u[free] = spsolve(Kff.tocsc(), F[free])
    st = []
    for (i, j, m, ei, ej), (T, kl, dofs) in zip(elems, cache):
        fl = kl @ (T @ u[dofs])
        a, _, z = rf.section(sizes[m])
        st.append((abs(fl[0]) / a + math.hypot(fl[4], fl[5]) / z, abs(fl[6]) / a + math.hypot(fl[10], fl[11]) / z, ei, ej, m))
    return u, st


def analyse(sizes, verbose=False):
    n, M = geometry()
    xyz0, idx, members, roles = expand(n, M)
    xyz, elems = build_elems(xyz0, members)
    masses = lumps(xyz0, idx)
    cases, m_tot = load_cases(xyz, idx, masses)
    support = {idx["J_L"]: (0, 1, 2), idx["J_R"]: (0, 2), idx["C_L"]: (2,)}
    panels = tray_panels(idx)
    truss = tray_truss(xyz0, panels)
    res, buck, tray = {}, {}, {}
    for name, loads in cases.items():
        u_c, st = solve(xyz, elems, sizes, loads, support, truss)
        res[name] = st
        tray[name] = [round(abs(t), 1) for t in tray_tau(xyz0, panels, u_c)]
        for m, n_c in axial_compression(xyz, elems, sizes, u_c).items():  # buckling, as a utilisation
            b = n_c / (buckling_load(sizes[m], np.linalg.norm(xyz0[members[m][1]] - xyz0[members[m][0]])) / BUCKLE_SF[name])
            buck[m] = max(buck.get(m, 0), b)
    yd = nd_point("D")[1]
    tl = {idx["D_L"]: np.array([0, 0, 1000e3 / (2 * yd)]), idx["D_R"]: np.array([0, 0, -1000e3 / (2 * yd)])}
    fixed = {idx[k + s]: (0, 1, 2) for k in ("J", "K", "N") for s in ("_L", "_R")}
    u, _ = solve(xyz, elems, sizes, tl, fixed, truss)
    tray["torsion_1kNm"] = [round(abs(t), 1) for t in tray_tau(xyz0, panels, u)]
    dz = u[6 * idx["D_L"] + 2] - u[6 * idx["D_R"] + 2]
    kt = 1000 / math.degrees(math.atan(dz / (2 * yd)))
    util, crash_other = {}, {}
    for name, st in res.items():
        for si, sj, _, _, m in st:
            u = max(si, sj) / ALLOW[name]
            if name == "crash_front" and roles[m] not in CRASH_ROLES:
                crash_other[m] = max(crash_other.get(m, 0), u)  # reported, not sized (open item)
                continue
            util[m] = max(util.get(m, 0), u)
    for m, b in buck.items():
        util[m] = max(util.get(m, 0), b)
    return dict(n=n, M=M, xyz0=xyz0, idx=idx, members=members, roles=roles, sizes=sizes, res=res, util=util,
                mass=rf.mass_of(xyz, elems, sizes), kt=kt, m_tot=m_tot, crash_other=crash_other, buck=buck,
                tray=dict(tau=tray, tau_cr=[round(tray_tau_cr(xyz0, p_), 1) for p_ in panels],
                          kg=round(tray_area(xyz0, panels) * TRAY["t"] * TRAY["rho"], 2), build=TRAY["build"]) if panels else None)


# --- buckling: each member as a column between its end nodes (Johnson below the Euler transition) ------
SY_TUBE = 305.0  # MPa, tube yield
K_EFF = 0.9  # effective length factor for welded space-frame members (est.; 1.0 = pinned, 0.7 = fixed-pinned)
BUCKLE_SF = {"pedal_2kN": 1.7, "bump_3g": 1.7, "corner_1.2g": 1.7, "brake_1.2g": 1.7, "brake+corner": 1.7, "crash_front": 1.0}  # running cases keep the 305/180 margin


def buckling_load(t, length):
    a, i, _ = rf.section(t)
    slender = K_EFF * length / math.sqrt(i / a)
    cc = math.sqrt(2 * math.pi**2 * rf.E / SY_TUBE)
    s_cr = SY_TUBE - (SY_TUBE * slender / (2 * math.pi)) ** 2 / rf.E if slender < cc else math.pi**2 * rf.E / slender**2
    return s_cr * a


def axial_compression(xyz, elems, sizes, u):
    """Largest compressive axial force (N) in each member, from the element end forces."""
    from frame_fea import k_local, local_frame
    out = {}
    for i, j, m, _, _ in elems:
        a, inertia, _ = rf.section(sizes[m])
        R, L = local_frame(xyz[i], xyz[j])
        T = np.kron(np.eye(4), R)
        dofs = np.r_[6 * i : 6 * i + 6, 6 * j : 6 * j + 6]
        n_c = (k_local(a, inertia, L) @ (T @ u[dofs]))[0]  # +: compression (force on end i along +x)
        if n_c > 0:
            out[m] = max(out.get(m, 0), n_c)
    return out


def size(max_iter=60):
    n, M = geometry()
    _, idx, members, roles = expand(n, M)
    sizes = {m: RULE_MIN[roles[m]] for m in range(len(members))}
    names = {v: k for k, v in idx.items()}
    for m, (a, b) in enumerate(members):  # bulkhead side posts: at least the crash_box.py size
        if {names[a][:-2], names[b][:-2]} in ({"bh_lo", "bh_mid"}, {"bh_mid", "bh_hi"}) and names[a][-2:] == names[b][-2:]:
            sizes[m] = max(sizes[m], POST, key=lambda t: rf.section(t)[0])
    flip = {k: k[:-2] + {"_L": "_R", "_R": "_L"}[k[-2:]] for k in idx}
    where = {tuple(sorted((a, b))): m for m, (a, b) in enumerate(members)}
    mirror = {m: where.get(tuple(sorted((idx[flip[names[a]]], idx[flip[names[b]]]))), m)  # a lone diagonal is its own pair
              for m, (a, b) in enumerate(members)}
    for it in range(max_iter):
        out = analyse(sizes)
        over = [m for m, u in out["util"].items() if u > 1.0]
        if not over:
            break
        for m in over:
            k = CATALOGUE.index(sizes[m])
            if k + 1 < len(CATALOGUE):
                sizes[m] = CATALOGUE[k + 1]
        for m, mm in mirror.items():  # build it symmetric: each tube takes the larger of itself and its mirror
            big = max(sizes[m], sizes[mm], key=CATALOGUE.index)
            sizes[m] = sizes[mm] = big
    out["iterations"] = it
    out["rule_set"] = [m for m in range(len(members)) if sizes[m] == RULE_MIN[roles[m]] and roles[m] != "other"]
    return out


# --- checks -------------------------------------------------------------------------------------------
def seg_box_gap(p, q, b, r):
    """Approximate: sample the segment; return min signed distance from the tube surface to the box
    (negative = intersects)."""
    lo = np.array([b["x"][0], b["y"][0], b["z"][0]])
    hi = np.array([b["x"][1], b["y"][1], b["z"][1]])
    best = 1e9
    for t in np.linspace(0, 1, 60):
        c = p + (q - p) * t
        d_out = np.linalg.norm(np.maximum(0, np.maximum(lo - c, c - hi)))
        d_in = -min((c - lo).min(), (hi - c).min()) if np.all(c >= lo) and np.all(c <= hi) else 0
        best = min(best, (d_out if d_out > 0 else d_in) - r)
    return best


def checks(out):
    xyz0, members, sizes = out["xyz0"], out["members"], out["sizes"]
    names = {v: k for k, v in out["idx"].items()}
    clash, mount_contacts = [], []
    boxes = [p for p in PARTS if p["group"] in ("battery", "drive", "driver", "chassis")
             and not p["name"].startswith(("ND rear subframe", "driver thighs", "driver shins", "driver feet"))]
    # legs: an inclined slab (the layout's leg boxes are axis-aligned bounds, far too big for this)
    th = math.radians(LAYOUT["leg_deg"])
    hip_x, hip_z, sole_x = LAYOUT["hip_x"], SEAT["z"][0] + 110.0, LAYOUT["sole_x"]
    for m, (a, b) in enumerate(members):
        r = sizes[m][0] / 2
        for t in np.linspace(0, 1, 60):
            c = xyz0[a] + (xyz0[b] - xyz0[a]) * t
            if abs(c[1]) - r < 170 and sole_x <= c[0] <= hip_x:
                axis = hip_z + (hip_x - c[0]) * math.tan(th)
                if c[2] + r > axis - 70 and c[2] - r < axis + 70:
                    clash.append((names[a], names[b], "driver legs", round((axis - 70) - (c[2] + r))))
                    break
    for m, (a, b) in enumerate(members):
        r = sizes[m][0] / 2
        for bx in boxes:
            g = seg_box_gap(xyz0[a], xyz0[b], bx, r)
            if g < 0:
                tag = (names[a], names[b], bx["name"][:48], round(g))
                # members that end on an ND mount node sit on the crossmember by design (the mount is on its top)
                if bx["name"].startswith("ND front crossmember") and any(names[k][0] in "CEFD" and names[k][1] == "_" for k in (a, b)):
                    mount_contacts.append(tag)
                else:
                    clash.append(tag)
    # lift-out: nothing over the Volt block footprint, above its top
    lift = dict(VOLT)
    lift = {"x": VOLT["x"], "y": VOLT["y"], "z": [VOLT["z"][1], 3000.0]}
    lift_hits = [(names[a], names[b], round(seg_box_gap(xyz0[a], xyz0[b], lift, sizes[m][0] / 2)))
                 for m, (a, b) in enumerate(members)
                 if out["roles"][m] != "brace" and seg_box_gap(xyz0[a], xyz0[b], lift, sizes[m][0] / 2) < 0]  # braces unpin
    # helmet line
    hx = (HELMET["x"][0] + HELMET["x"][1]) / 2
    line = FH_TOP + (Z_MH_TOP - FH_TOP) * (hx - X_FH) / (X_MH - X_FH)
    return dict(clash=clash, mount_contacts=mount_contacts, lift_hits=lift_hits, helmet_gap=round(line - HELMET["z"][1]))


def main():
    out = size()
    ck = checks(out)
    members, sizes, roles = out["members"], out["sizes"], out["roles"]
    lengths = [float(np.linalg.norm(out["xyz0"][b] - out["xyz0"][a])) for a, b in members]
    sched = Counter()
    for m, (d, w) in sizes.items():
        sched[f"{d} x {w}"] += lengths[m] / 1000
    worst = sorted(out["util"].items(), key=lambda kv: -kv[1])[:6]
    names = {v: k for k, v in out["idx"].items()}
    print(f"frame v5.6 (single seat, B-V): {len(members)} members, {len(out['xyz0'])} nodes, sized in {out['iterations']} steps")
    print(f"sprung mass lumped {out['m_tot']:.0f} kg; tube {out['mass']:.1f} kg, +25% nodes/brackets = {out['mass'] * 1.25:.0f} kg")
    print(f"torsional stiffness {out['kt']:.0f} N m/deg (target >= 3,500, George 2026-12-11)")
    print(f"main hoop top z {Z_MH_TOP:.0f}; helmet {ck['helmet_gap']} mm under the hoop line (rule >= 50)")
    for name, st in out["res"].items():
        pk = max(max(a, b) for a, b, *_ in st)
        print(f"  {name:13s} peak {pk:5.0f} MPa (allow {ALLOW[name]:.0f})")
    print("tube schedule (m):", {k: round(v, 1) for k, v in sorted(sched.items())})
    print("worst members:", [(names[members[m][0]], names[members[m][1]], roles[m], f"{sizes[m][0]}x{sizes[m][1]}", round(u, 2)) for m, u in worst])
    if out["tray"]:
        tr = out["tray"]
        worst = max(max(v) for v in tr["tau"].values())
        print(f"bay tray: {tr['build']}, {tr['kg']} kg; worst panel shear {worst:.1f} MPa "
              f"(buckles at {min(tr['tau_cr']):.1f}, edges simply supported)")
    print("clashes:", ck["clash"] or "none")
    co = sorted(out["crash_other"].items(), key=lambda kv: -kv[1])[:5]
    print("crash case, members not sized for it (util vs tube yield):", [(names[members[m][0]], names[members[m][1]], round(u, 2)) for m, u in co])
    print("members ending on ND front mounts that touch the crossmember envelope:", len(ck["mount_contacts"]))
    print("lift-out hits over the Volt block:", ck["lift_hits"] or "none")
    print(f"attenuator: {CRASH['energy_J'] / 1000:.1f} kJ ({CRASH['energy_J'] / CRASH['energy_300kg_J']:.2f}x a 300 kg car), "
          f"{CRASH['crush_mm']:.0f} mm crush at {G_MEAN:.1f} g mean ({CRASH['force_mean_N'] / 1000:.0f} kN), frame designed for {CRASH['force_N'] / 1000:.0f} kN")
    data = dict(
        layout="B-V", wheelbase=WB, kt=round(out["kt"]), tube_kg=round(out["mass"], 1), frame_kg=round(out["mass"] * 1.25),
        mh_top_z=Z_MH_TOP, helmet_gap=ck["helmet_gap"], crash=CRASH, tray=out["tray"], tray_clearance=round(PARTS[-1]["z"][0] if PARTS[-1]["group"] == "tray" else 0, 1),
        peaks={k: round(max(max(a, b) for a, b, *_ in st)) for k, st in out["res"].items()}, allow=ALLOW,
        schedule={k: round(v, 2) for k, v in sched.items()}, clashes=ck["clash"], lift_hits=ck["lift_hits"],
        crash_other_max=round(max(out["crash_other"].values(), default=0), 2),
        pedal_case=dict(leg_deg=PEDAL_LEG_DEG, pad_x=PEDAL_PAD_X, pad_z=PEDAL_PAD_Z, bolts_x=[PC_XM, PC_XP]),
        nodes={names[i]: [round(float(v), 1) for v in out["xyz0"][i]] for i in range(len(out["xyz0"]))},
        members=[dict(a=names[a], b=names[b], role=roles[m], d=sizes[m][0], t=sizes[m][1], util=round(out["util"].get(m, 0), 3))
                 for m, (a, b) in enumerate(members)],
        parts=[p for p in PARTS if p["group"] not in ("frame", "body")],
    )
    (HERE / "out" / "single-frame.json").write_text(json.dumps(data, indent=1))
    print("wrote out/single-frame.json")


if __name__ == "__main__":
    main()
