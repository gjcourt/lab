"""Cockpit controls for the single seater (07-011): pedal box, brakes, steering, seat and harness.

Decisions (design-spec D22 updates, George 2026-12-13): fits 5'7"-6'2", George (5'7") is the main
driver; sliding pedal box, seat and harness fixed; no brake booster (hanging pedals since 2026-12-14,
two master cylinders, balance bar); ND rack with the assist off; one seat shell sized for 6'2" with
foam inserts.

Method: both drivers sit on the same fixed seat (the 5'7" driver on a foam insert). Each driver's
ball of foot lands on the brake pad, so the pedal box's slide range is the fore-aft spread of the two
feet. Hanging pedals (George 2026-12-14): with the seat 75 mm up and the legs at 12 deg the pads sit
only ~140 mm above the floor-pedal plate, too short a floor pedal, so the box hangs from two carrier
rails level with the upper front rails and slides along them. Brake line pressures come from the axle loads at the target deceleration; pedal force from the
master cylinder bores and pedal ratio. The wheel sits where both drivers reach it with bent arms and
the rim clears both drivers' thighs. Harness angles are checked against the FSAE limits.

Every input marked (est.) is an estimate; FSAE limits are recalled, not read from the current
rulebook. Coordinates as the frame: mm, x rearward from the front axle, y left, z up from the ground.

Run: ~/.venvs/cadquery/bin/python cockpit.py   (after single_frame.py)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FRAME = json.loads((HERE / "out" / "single-frame.json").read_text())
N = FRAME["nodes"]
PARTS = {p["name"]: p for p in FRAME["parts"]}


def part(prefix):
    return next(p for k, p in PARTS.items() if k.startswith(prefix))


# --- drivers on the fixed seat ------------------------------------------------------------------
RECLINE = math.radians(28)
TORSO = np.array([math.sin(RECLINE), math.cos(RECLINE)])  # (x, z) up the backrest
BACK_N = np.array([-math.cos(RECLINE), math.sin(RECLINE)])  # backrest normal, toward the driver's front
SEAT_Z = part("seat")["z"][0]
TALL_HIP = np.array([part("driver thighs")["x"][1], SEAT_Z + 110.0])  # single_layouts.py's 6'2" hip point
INSERT_BACK, INSERT_BASE = 30.0, 15.0  # 5'7" foam insert thickness, back and base (est.)
DRIVERS = {"6'2\"": 1880.0, "5'7\"": 1702.0}
LEG_K = 0.59  # hip to ball of foot / stature (single_layouts.py)
SHOULDER_K = 0.2815  # hip point to shoulder joint along the torso / stature (seated shoulder ~0.34H above the seat, est.)
REACH_BAND = (0.27, 0.33)  # shoulder to wheel centre / stature, elbows bent (est.)
THIGH_HALF = 70.0  # leg axis to thigh top (single_layouts.py LEG_HALF_T)


def hip(stature):
    if stature >= 1880:
        return TALL_HIP.copy()
    return TALL_HIP + INSERT_BACK * BACK_N + np.array([0.0, INSERT_BASE])


def shoulder(stature):
    return hip(stature) + SHOULDER_K * stature * TORSO


# --- hanging pedal box ----------------------------------------------------------------------------
LAYOUT_LEG_DEG = next(r for r in json.loads((HERE / "out" / "single-layouts.json").read_text()) if r["key"] == "B-V")["leg_deg"]
TALL_BALL = np.array([part("driver feet")["x"][0], TALL_HIP[1] + LEG_K * 1880 * math.sin(math.radians(LAYOUT_LEG_DEG))])
PAD_Z = TALL_BALL[1]  # brake pad contact height, fixed: the box slides horizontally
PLATE_Z = N["pc_f_L"][2] + 12.7 + 6.0  # 6 mm box base plate on top of the carrier rails (25.4 mm, est.)
PIVOT_ABOVE_PLATE = 30.0  # pedal pivot above the base plate (est.)
PEDAL_LEAN = math.radians(LAYOUT_LEG_DEG)  # pad forward of the pivot so the arm is square to the leg's push (est.)
MC_LEN = 150.0  # compact master cylinder body + pushrod clevis, along its axis (est.)
MC_R = 25.0  # master cylinder body + reservoir boss radius (est.)
# The MCs lie forward on top of the base plate, driven from a stub of the pedal arm above the pivot:
# below the pivot the pushrods would sit at rail height, inside the base plate.
POSITIONS_STEP = 25.0  # mm between pedal box bolt positions


def ball_x(stature):
    h = hip(stature)
    rise = PAD_Z - h[1]
    leg = LEG_K * stature
    return h[0] - math.sqrt(leg**2 - rise**2), math.degrees(math.asin(rise / leg))


def pedal_geometry(pad_x):
    pivot_z = PLATE_Z + PIVOT_ABOVE_PLATE
    arm = (pivot_z - PAD_Z) / math.cos(PEDAL_LEAN)
    pivot_x = pad_x + arm * math.sin(PEDAL_LEAN)
    return pivot_x, pivot_z, arm


# --- brakes (ND hardware, est.) -----------------------------------------------------------------
M_KG = 717.0
CG_Z = 342.0  # with driver, single_layouts.py B-V (est.)
WB = FRAME["wheelbase"]
FRONT_STATIC = 0.41
DECEL_G = 1.2  # design stop on 200-treadwear track tyres (lap_energy.py MU = 1.10, plus margin)
TYRE_R = 309.0
PAD_MU = 0.42  # (est.)
ND = {"front": dict(piston_mm=51.1, rotor_mm=258.0), "rear": dict(piston_mm=34.9, rotor_mm=280.0)}  # ND base calipers (est., not checked against a Mazda source)
PEDAL_RATIO = 6.25  # hanging pedal (est.; ~5:1 to 7:1 is the usual range, recalled)
MC_BORES_IN = (0.625, 0.700, 0.750, 0.813, 0.875)
PEDAL_KGF_TARGET = (35.0, 60.0)  # comfortable hard-stop pedal force band (est.)


def brakes():
    w = M_KG * 9.81
    transfer = DECEL_G * CG_Z / WB
    out = {}
    for axle, frac in (("front", FRONT_STATIC + transfer), ("rear", 1 - FRONT_STATIC - transfer)):
        fx = DECEL_G * w * frac  # axle braking force at the limit
        torque = fx / 2 * TYRE_R / 1000  # N m per wheel
        r_eff = (ND[axle]["rotor_mm"] / 2 - 20.0) / 1000
        clamp = torque / (2 * PAD_MU * r_eff)
        area = math.pi * ND[axle]["piston_mm"] ** 2 / 4
        out[axle] = dict(share=round(frac, 3), torque_Nm=round(torque), line_MPa=round(clamp / area, 2))
    combos = []
    for bf in MC_BORES_IN:
        for br in MC_BORES_IN:
            af, ar = (math.pi * (b * 25.4) ** 2 / 4 for b in (bf, br))
            f_out = out["front"]["line_MPa"] * af + out["rear"]["line_MPa"] * ar
            kgf = f_out / PEDAL_RATIO / 9.81
            bias = out["front"]["line_MPa"] * af / f_out  # balance bar split toward the front MC
            combos.append(dict(front_in=bf, rear_in=br, pedal_kgf=round(kgf, 1), bar_front=round(bias, 2)))
    ok = [c for c in combos if PEDAL_KGF_TARGET[0] <= c["pedal_kgf"] <= PEDAL_KGF_TARGET[1] and 0.4 <= c["bar_front"] <= 0.6]
    pick = min(ok, key=lambda c: abs(c["bar_front"] - 0.5) + abs(c["pedal_kgf"] - 45) / 100) if ok else None
    return out, pick, ok


# --- steering ------------------------------------------------------------------------------------
WHEEL_D = 270.0  # quick-release wheel (est.)
PINION = np.array([-120.0, 190.0, 200.0])  # ND rack pinion: placeholder until nd-front-measurements.md items 5-7 are measured
RIM_THIGH_GAP = 40.0  # rim to thigh top, minimum (est.)
FH_X, FH_TOP_Z = N["fh_top_L"][0], N["fh_top_L"][2]


def wheel_centre():
    """Lowest, most forward wheel centre on the car centreline that every driver reaches in band and
    whose rim clears every thigh and stays under the front hoop top."""
    best = None
    for x in np.arange(450.0, 900.0, 5.0):
        for z in np.arange(450.0, FH_TOP_Z - WHEEL_D / 2 + 0.1, 5.0):
            ok = True
            for s in DRIVERS.values():
                reach = np.linalg.norm(np.array([x, z]) - shoulder(s)) / s
                h = hip(s)
                _, deg = ball_x(s)
                thigh_top = h[1] + (h[0] - x) * math.tan(math.radians(deg)) + THIGH_HALF
                if not (REACH_BAND[0] <= reach <= REACH_BAND[1]) or z - WHEEL_D / 2 < thigh_top + RIM_THIGH_GAP:
                    ok = False
                    break
            if ok and (best is None or (z, x) < (best[1], best[0])):
                best = (x, z)
    return best


# --- harness (FSAE limits recalled, check the rulebook) -------------------------------------------
SH_BAR = np.array([N["mh_sh_L"][0], N["mh_sh_L"][2]])  # shoulder harness bar on the main hoop
SHOULDER_BELT_DEG = (-10.0, 20.0)  # belt angle from horizontal at the shoulder, below/above (recalled)
LAP_DEG = (45.0, 65.0)  # lap belt angle from horizontal in side view, upright driver (recalled)
LAP_ANCHOR_BACK = 60.0  # lap anchor behind the hip point (est.: on the seat-back tube line)


def harness():
    rows = {}
    for name, s in DRIVERS.items():
        sh = shoulder(s)
        d = SH_BAR - sh
        ang = math.degrees(math.atan2(d[1], d[0]))  # + = bar above the shoulder (belt rises rearward)
        rows[name] = dict(shoulder_xz=[round(v) for v in sh], belt_deg=round(ang, 1),
                          ok=SHOULDER_BELT_DEG[0] <= ang <= SHOULDER_BELT_DEG[1])
    # lap anchor height that gives ~55 deg for the tall driver, then check both
    h = TALL_HIP
    ax = h[0] + LAP_ANCHOR_BACK
    az = h[1] - LAP_ANCHOR_BACK * math.tan(math.radians(55))
    lap = {}
    for name, s in DRIVERS.items():
        hp = hip(s)
        a = math.degrees(math.atan2(hp[1] - az, ax - hp[0]))
        lap[name] = dict(deg=round(a, 1), ok=LAP_DEG[0] <= a <= LAP_DEG[1])
    return rows, dict(anchor_xz=[round(ax), round(az)], **lap)


def box(name, group, x, y, z, kg, color):
    return dict(name=name, group=group, x=[round(float(x[0]), 1), round(float(x[1]), 1)], y=list(y),
                z=[round(float(z[0]), 1), round(float(z[1]), 1)], kg=kg, color=color, lift=None)


def main():
    out = {}
    feet = {n: ball_x(s) for n, s in DRIVERS.items()}
    xs = [v[0] for v in feet.values()]
    fwd, aft = min(xs), max(xs)
    n_pos = int(math.ceil((aft - fwd) / POSITIONS_STEP)) + 1 + 1  # + one spare position rearward
    slide = (n_pos - 1) * POSITIONS_STEP
    bulk_face = N["bh_lo_L"][0] + 50.8 / 2
    print("drivers on the fixed seat (5'7\" on a foam insert):")
    for n, s in DRIVERS.items():
        print(f"  {n}: hip x {hip(s)[0]:.0f} z {hip(s)[1]:.0f}; ball of foot x {feet[n][0]:.0f} (legs up {feet[n][1]:.1f} deg); "
              f"shoulder x {shoulder(s)[0]:.0f} z {shoulder(s)[1]:.0f}")
    print(f"pedal box: pad height z {PAD_Z:.0f}, slides {aft - fwd:.0f} mm between the two drivers -> "
          f"{n_pos} bolt positions every {POSITIONS_STEP:.0f} mm ({slide:.0f} mm range, one spare)")
    clash = {}
    for label, pad_x in (("6'2\" (forward)", fwd), ("5'7\" (rearward)", aft)):
        px, pz, arm = pedal_geometry(pad_x)
        mc_front = px - MC_LEN - 30.0  # MCs lie forward along the box, clevis ~30 mm ahead of the pivot line
        clash[label] = round(bulk_face - mc_front)
        print(f"  {label}: pivot x {px:.0f} z {pz:.0f} (arm {arm:.0f} mm, pushrods {arm / PEDAL_RATIO:.0f} mm above the pivot); "
              f"MCs reach x {mc_front:.0f}, bulkhead inner face x {bulk_face:.0f} -> "
              f"{'CLASH ' + str(round(bulk_face - mc_front)) + ' mm' if mc_front < bulk_face else 'clear'}")
    # the frame's pedal load case must match this geometry (single_frame.py PEDAL_* constants)
    pc = FRAME["pedal_case"]
    rear_pad = aft + POSITIONS_STEP  # the spare rearmost setting
    if abs(pc["pad_z"] - PAD_Z) > 10 or abs(pc["pad_x"] - rear_pad) > 10 or abs(pc["leg_deg"] - LAYOUT_LEG_DEG) > 1:
        print(f"  WARNING: single_frame.py pedal case (pad x {pc['pad_x']} z {pc['pad_z']}, {pc['leg_deg']} deg) is stale: "
              f"expected pad x {rear_pad:.0f} z {PAD_Z:.0f}, {LAYOUT_LEG_DEG} deg")
    px_r, _, _ = pedal_geometry(rear_pad)
    print(f"  box at its rearmost setting: front bolts ~x {px_r - MC_LEN - 70:.0f}, rear bolts ~x {px_r + 40:.0f} "
          f"(frame load case uses {pc['bolts_x']})")
    px0, pz0, arm0 = pedal_geometry(fwd)
    box_top = pz0 + arm0 / PEDAL_RATIO + MC_R
    print(f"  box top (MCs) z {box_top:.0f}: the nose bodywork has to clear it over x {px0 - MC_LEN - 40:.0f} to "
          f"{pedal_geometry(aft + POSITIONS_STEP)[0] + 40:.0f}")
    out["pedal"] = dict(kind="hanging", pad_z=round(PAD_Z), ball_x={k: round(v[0]) for k, v in feet.items()}, positions=n_pos,
                        range_mm=slide, plate_z=round(PLATE_Z), pivot_z=round(pz0), arm_mm=round(arm0), box_top_z=round(box_top),
                        forward_mc_overlap_mm=clash)

    axles, pick, ok = brakes()
    print(f"brakes at {DECEL_G} g: front {axles['front']['share']:.0%} of the braking, {axles['front']['line_MPa']} MPa line; "
          f"rear {axles['rear']['line_MPa']} MPa (ND calipers, est.)")
    if pick:
        print(f"  master cylinders: {pick['front_in']}\" front / {pick['rear_in']}\" rear -> {pick['pedal_kgf']} kgf pedal at "
              f"{PEDAL_RATIO}:1, balance bar {pick['bar_front']:.0%} front ({len(ok)} bore pairs in band)")
    out["brakes"] = dict(axles=axles, pick=pick, decel_g=DECEL_G, pedal_ratio=PEDAL_RATIO)

    wc = wheel_centre()
    if wc is None:
        print("steering wheel: no position satisfies reach, thigh clearance and the hoop-top limit")
        out["steering"] = None
    else:
        wx, wz = wc
        w3 = np.array([wx, 0.0, wz])
        reach = {n: round(float(np.linalg.norm(np.array([wx, wz]) - shoulder(s)) / s), 3) for n, s in DRIVERS.items()}
        ahead_of_hoop = FH_X - wx
        col = PINION - w3
        print(f"steering wheel centre x {wx:.0f} z {wz:.0f} (rim top {wz + WHEEL_D / 2:.0f} vs front hoop top {FH_TOP_Z:.0f}; "
              f"{ahead_of_hoop:.0f} mm ahead of the hoop); reach/stature {reach}")
        print(f"  column to the ND pinion (placeholder x {PINION[0]:.0f}, y {PINION[1]:.0f}, z {PINION[2]:.0f}): "
              f"{np.linalg.norm(col):.0f} mm, needs two U-joints to jog {PINION[1]:.0f} mm left and pass outboard of the left foot")
        out["steering"] = dict(wheel_xz=[round(wx), round(wz)], reach=reach, rim_top=round(wz + WHEEL_D / 2),
                               ahead_of_hoop=round(ahead_of_hoop), pinion=PINION.tolist(), pinion_is_placeholder=True)

    sh, lap = harness()
    print("harness (FSAE limits recalled):")
    for n, r in sh.items():
        print(f"  {n}: shoulder belt {r['belt_deg']:+.1f} deg to the bar at z {SH_BAR[1]:.0f} "
              f"({'ok' if r['ok'] else 'OUT of ' + str(SHOULDER_BELT_DEG)})")
    print(f"  lap anchors x {lap['anchor_xz'][0]} z {lap['anchor_xz'][1]}: " +
          ", ".join(f"{n} {lap[n]['deg']} deg ({'ok' if lap[n]['ok'] else 'out'})" for n in DRIVERS))
    out["harness"] = dict(shoulder=sh, lap=lap, bar_z=round(SH_BAR[1]))

    # parts for the viewer: the 5'7" driver outline, pedal box over its slide range, wheel
    s = DRIVERS["5'7\""]
    h, b, shd = hip(s), np.array([aft, PAD_Z]), shoulder(s)
    parts = [
        box("hanging pedal box + MCs, slide range (cockpit.py, est.)", "cockpit", (px0 - MC_LEN - 40, pedal_geometry(aft + POSITIONS_STEP)[0] + 40),
            (-100, 100), (PAD_Z - 40, box_top), 6.0, "#2e86c1"),
        box("5'7\" driver legs (cockpit.py)", "driver", (b[0], h[0]), (-150, 150), (h[1] - THIGH_HALF, PAD_Z + 80), 0.0, "#58d68d"),
        box("5'7\" driver torso (cockpit.py)", "driver", (h[0] - 100, shd[0] + 40), (-210, 210), (h[1] - 50, shd[1] + 60), 0.0, "#58d68d"),
    ]
    if out["steering"]:
        wx, wz = out["steering"]["wheel_xz"]
        parts.append(box("steering wheel 270 mm, quick release (cockpit.py)", "cockpit", (wx - 20, wx + 20),
                         (-WHEEL_D / 2, WHEEL_D / 2), (wz - WHEEL_D / 2, wz + WHEEL_D / 2), 1.5, "#2e86c1"))
    out["parts"] = parts
    (HERE / "out" / "cockpit.json").write_text(json.dumps(out, indent=1))
    print("wrote out/cockpit.json")


if __name__ == "__main__":
    main()
